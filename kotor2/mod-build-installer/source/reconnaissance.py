"""Reconnaissance des mods telecharges par le joueur, d'apres leur contenu.

Le joueur indique un dossier (ses telechargements). On y trouve :
  - des archives .zip / .7z / .rar (noms quelconques : Nexus ajoute des numeros, etc.)
  - des dossiers deja decompresses
  - des fichiers isoles (quelques mods sont un simple .tga)
Chaque mod du manifeste a une ou plusieurs « empreintes » (une par paquet = une archive
d'origine). Une empreinte est une liste de chemins relatifs caracteristiques. Un conteneur
correspond a un paquet si la plupart de ces chemins s'y retrouvent, sous une meme racine.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import zipfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

EXT_ARCHIVES = {".zip", ".7z", ".rar"}


# ----------------------------------------------------------------- conteneurs

@dataclass
class Conteneur:
    chemin: Path
    genre: str                      # zip, 7z, rar, dossier, fichier
    entrees: list[str] = field(default_factory=list)   # chemins posix, casse d'origine
    erreur: str = ""
    tailles: dict[str, int] = field(default_factory=dict)  # chemin en minuscules -> taille
    crc: set = field(default_factory=set)      # empreintes des fichiers (zip : lues dans l'index, sans decompresser)
    remplacee: bool = False     # une version plus recente du meme mod est dans le dossier

    @property
    def entrees_min(self) -> list[str]:
        if not hasattr(self, "_min"):
            self._min = [e.lower() for e in self.entrees]
        return self._min


_7Z_CACHE: list = []


def _candidats_7z() -> list:
    """Emplacements possibles de 7z.exe, du plus probable au moins probable."""
    c = [shutil.which("7z"), shutil.which("7z.exe")]
    if os.name == "nt":
        # 1) chemin enregistre par l'installateur de 7-Zip (HKLM/HKCU, 64 et 32 bits)
        try:
            import winreg
            for racine in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
                for vue in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
                    for cle, valeurs in ((r"SOFTWARE\7-Zip", ("Path64", "Path")),
                                         (r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\7zFM.exe", ("Path", ""))):
                        try:
                            with winreg.OpenKey(racine, cle, 0, winreg.KEY_READ | vue) as k:
                                for v in valeurs:
                                    try:
                                        d = winreg.QueryValueEx(k, v)[0]
                                    except OSError:
                                        continue
                                    if d:
                                        d = Path(str(d).strip('"'))
                                        c.append(str(d if d.suffix.lower() == ".exe" and d.name.lower() == "7z.exe"
                                                     else (d.parent if d.suffix else d) / "7z.exe"))
                        except OSError:
                            pass
        except ImportError:
            pass
        # 2) dossiers Program Files (variables d'environnement), puis sur tous les lecteurs
        for var in ("ProgramW6432", "ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            if os.environ.get(var):
                c.append(os.path.join(os.environ[var], "7-Zip", "7z.exe"))
                c.append(os.path.join(os.environ[var], "Programs", "7-Zip", "7z.exe"))
        for lettre in "CDEFGHIJKLMNOPQRSTUVWXYZ":
            for sous in (r"Program Files\7-Zip", r"Program Files (x86)\7-Zip", "7-Zip",
                         r"Programmes\7-Zip", r"PortableApps\7-ZipPortable\App\7-Zip64",
                         r"PortableApps\7-ZipPortable\App\7-Zip"):
                c.append(rf"{lettre}:\{sous}\7z.exe")
    return c


def trouver_7z() -> str | None:
    """7-Zip installe chez le joueur (pour les .rar, et en secours pour les .7z), ou qu'il soit installe."""
    if _7Z_CACHE:   # resultat memorise (vide a chaque analyse : 7-Zip installe entre-temps est vu)
        return _7Z_CACHE[0]
    trouve = None
    for c in _candidats_7z():
        try:
            if c and Path(c).is_file():
                trouve = c
                break
        except OSError:
            continue
    _7Z_CACHE.append(trouve)
    return trouve


def lister_archive(p: Path) -> Conteneur:
    ext = p.suffix.lower()
    c = Conteneur(p, ext[1:])
    try:
        if ext == ".zip":
            with zipfile.ZipFile(p) as z:
                for i in z.infolist():
                    if not i.is_dir():
                        n = i.filename.replace("\\", "/")
                        c.entrees.append(n); c.tailles[n.lower()] = i.file_size
                        c.crc.add(f"{i.CRC:08x}")
        elif ext == ".7z":
            try:
                import py7zr
                with py7zr.SevenZipFile(p) as z:
                    for i in z.list():
                        if not i.is_directory:
                            n = i.filename.replace("\\", "/")
                            c.entrees.append(n); c.tailles[n.lower()] = i.uncompressed
            except ImportError:
                c.entrees, c.tailles = _lister_7z_exe(p)
            except Exception:
                # filtre inconnu de py7zr (BCJ2...) : 7-Zip sait le lire
                if not trouver_7z():
                    raise
                c.entrees, c.tailles = _lister_7z_exe(p)
        elif ext == ".rar":
            c.entrees, c.tailles = _lister_7z_exe(p)
    except Exception as e:  # archive abimee ou format inattendu
        c.erreur = f"{type(e).__name__}: {e}"
    return c


def _lister_7z_exe(p: Path) -> tuple[list[str], dict[str, int]]:
    exe = trouver_7z()
    if not exe:
        raise RuntimeError("7-Zip introuvable / 7-Zip not found")
    res, tailles, err = [], {}, ""
    # -ba (sans en-tete) n'existe pas dans les anciennes versions de 7-Zip : second essai sans lui
    for options in (["-ba"], []):
        r = subprocess.run([exe, "l", "-slt", *options, str(p)], capture_output=True, text=True, **_sans_console(),
                           encoding="utf-8", errors="replace")
        res, tailles = _lire_liste_7z(r.stdout, en_tete=not options)
        if res:
            return res, tailles
        err = (r.stderr or r.stdout or "").strip()
    lignes = [l.strip() for l in err.splitlines() if l.strip() and not l.startswith(("7-Zip", "Scanning", "Listing"))]
    raise RuntimeError("7-Zip n'a pas pu lire l'archive (version trop ancienne ?) / 7-Zip could not read the archive "
                       "(old version?)" + (f" : {lignes[-1][:120]}" if lignes else ""))


def _lire_liste_7z(out: str, en_tete: bool) -> tuple[list[str], dict[str, int]]:
    res, tailles, chemin, dossier, taille = [], {}, None, False, None
    lignes = out.splitlines()
    if en_tete:   # sans -ba : la liste des fichiers commence apres la ligne « ---------- »
        i = next((k for k, l in enumerate(lignes) if l.startswith("----------")), None)
        lignes = lignes[i + 1:] if i is not None else []
    for ligne in lignes + [""]:
        if ligne.startswith("Path = "):
            chemin = ligne[7:]
        elif ligne.startswith("Size = "):
            try:
                taille = int(ligne[7:] or 0)
            except ValueError:
                taille = None
        elif ligne.startswith("Attributes = "):
            dossier = ligne[13:].startswith("D")
        elif ligne.startswith("Folder = "):
            dossier = dossier or ligne[9:].strip() == "+"
        elif not ligne.strip() and chemin is not None:
            if not dossier:
                n = chemin.replace("\\", "/")
                res.append(n); tailles[n.lower()] = taille
            chemin, dossier, taille = None, False, None
    return res, tailles


def inventorier(dossier: Path) -> list[Conteneur]:
    """Tout ce qui, dans le dossier du joueur, peut contenir un mod."""
    _7Z_CACHE.clear()
    res: list[Conteneur] = []
    for p in sorted(dossier.iterdir()):
        if p.is_file() and p.suffix.lower() in EXT_ARCHIVES:
            res.append(lister_archive(p))
        elif p.is_dir():
            fs = [f for f in p.rglob("*") if f.is_file()]
            c = Conteneur(p, "dossier", [f.relative_to(p).as_posix() for f in fs])
            c.tailles = {f.relative_to(p).as_posix().lower(): f.stat().st_size for f in fs}
            res.append(c)
        elif p.is_file():
            res.append(Conteneur(p, "fichier", [p.name], tailles={p.name.lower(): p.stat().st_size}))
    return res


# ----------------------------------------------------------------- correspondance

@dataclass
class Correspondance:
    ordre: float
    paquet: str
    conteneur: Conteneur
    racine: str          # prefixe (posix, minuscules) sous lequel se trouve le paquet dans le conteneur
    score: float
    couv: float
    trouves: int
    attendus: int
    ajout: str = ""      # dossier(s) de tete de la reference absents de l'archive, recrees a l'extraction
    precision: int = 0   # fichiers de l'empreinte verifies a la taille pres (departage les egalites)
    seulement: frozenset | None = None   # dossier fourre-tout : seuls fichiers a extraire


def evaluer_souple(empreinte: list, c: Conteneur) -> tuple[float, str, int, str]:
    """Comme evaluer, mais si l'archive n'a pas le(s) dossier(s) de tete de la reference
    (ex. reference « Mod_v1/tslpatchdata/... », archive « tslpatchdata/... »), on les retire
    de l'empreinte pour comparer ; ils sont renvoyes pour etre recrees a l'extraction."""
    s, racine, n = evaluer(empreinte, c)
    meilleur = (s, racine, n, "")
    chemins = [(i if isinstance(i, str) else i[0]) for i in empreinte]
    tetes = chemins[0].split("/")[:-1] if chemins else []
    for k in range(1, len(tetes) + 1):
        pref = "/".join(tetes[:k]) + "/"
        if not all(ch.lower().startswith(pref.lower()) for ch in chemins):
            break
        reduite = [(i[len(pref):] if isinstance(i, str) else [i[0][len(pref):], i[1]]) for i in empreinte]
        s2, r2, n2 = evaluer(reduite, c)
        if s2 > meilleur[0]:
            meilleur = (s2, r2, n2, pref)
    return meilleur


def evaluer(empreinte: list[str], c: Conteneur) -> tuple[float, str, int]:
    """Meilleure racine commune et part des fichiers de l'empreinte presents dessous."""
    if not empreinte or not c.entrees:
        return 0.0, "", 0
    prefixes: Counter[str] = Counter()
    ent = c.entrees_min
    for item in empreinte:
        f, taille = (item, None) if isinstance(item, str) else (item[0], item[1])
        f = f.lower()
        vus = set()
        for e in ent:
            if e == f or e.endswith("/" + f):
                if taille is not None and c.tailles.get(e) not in (None, taille):
                    continue
                vus.add(e[: len(e) - len(f)])
        prefixes.update(vus)
    if not prefixes:
        return 0.0, "", 0
    racine, n = prefixes.most_common(1)[0]
    return n / len(empreinte), racine, n


def couverture(n: int, c: Conteneur, racine: str) -> float:
    """Part du contenu utile du conteneur (sous la racine) expliquee par l'empreinte :
    departage les petits mods dont les fichiers se retrouvent aussi dans de plus gros."""
    utiles = sum(1 for e in c.entrees_min if e.startswith(racine) and utile_pour_empreinte(e[len(racine):]))
    return min(1.0, n / utiles) if utiles else 0.0


def isoler(paq: dict, c: Conteneur, s: float, racine: str, ajout: str):
    """Dossier (ou archive) fourre-tout : vieil Override, collection de mods decompresses... On ne garde
    que ce qui appartient au mod, jamais tout le conteneur (journal de Sith Holocron, 18/12/2026 : trois
    mods de 5 fichiers en avaient copie plus de 5 000 dans Override).
    Renvoie (racine, ajout, couverture, seulement) ou None si le mod ne peut pas etre isole.
    « seulement » : chemins (minuscules) des seuls fichiers a extraire, ou None pour tout."""
    emp, total = paq["empreinte"], paq.get("total", len(paq["empreinte"]))
    attendus = round(s * total)
    cv = couverture(attendus, c, racine)
    if c.genre == "fichier" or cv >= 0.9:
        return racine, ajout, cv, None
    chemins = [(i if isinstance(i, str) else i[0])[len(ajout):] for i in emp]
    # 1) tout le mod est dans un seul dossier, qui a des voisins : on se limite a ce dossier
    tetes = {ch.split("/")[0] for ch in chemins if "/" in ch}
    if (c.genre == "dossier" or cv < 0.5) and len(tetes) == 1 and all("/" in ch for ch in chemins):
        tete = tetes.pop() + "/"
        r2 = racine + tete.lower()
        sous = sum(1 for e in c.entrees_min if e.startswith(r2) and utile_pour_empreinte(e[len(r2):]))
        if sous >= attendus:
            racine, ajout, cv = r2, ajout + tete, min(1.0, attendus / sous)
    if cv >= (0.5 if c.genre == "dossier" else 0.35):
        return racine, ajout, cv, None
    # le dossier ou l'archive porte le nom du paquet : c'est bien lui (reference incomplete)
    if (racine.rstrip("/").split("/")[-1] if racine else c.chemin.stem.lower()) == paq["nom"].lower():
        return racine, ajout, cv, None
    # 2) fichiers en vrac : seulement ceux du mod, si on les connait tous ; sinon, mod non reconnu
    if len(emp) != total:
        return None
    n = len(paq["empreinte"][0] if isinstance(emp[0], str) else emp[0][0]) - len(chemins[0])
    base = racine
    return base, ajout, cv, frozenset(base + (i if isinstance(i, str) else i[0])[n:].lower() for i in emp)


def paquets_a_patcher(mod: dict) -> set[str]:
    """Paquets qui passent par un installateur TSLPatcher/HoloPatcher."""
    if mod.get("etapes"):
        return {e["paquet"] for e in mod["etapes"] if e.get("action") == "patcher" and e.get("paquet")}
    paqs = [p["nom"] for p in mod.get("paquets", []) if p.get("empreinte")]
    return set(paqs) if mod.get("type") == "patcher" and len(paqs) == 1 else set()


def reconnaitre(manifeste: dict, conteneurs: list[Conteneur], seuil: float = 0.6,
                langue: str | None = None, ecartes: dict | None = None) -> tuple[dict, list]:
    """Renvoie {ordre: [Correspondance par paquet]} et la liste des conteneurs non reconnus.
    « langue » (langue du jeu) : chaque archive est d'abord attribuee au paquet qu'elle explique le
    mieux, toutes langues confondues, puis les paquets d'une autre langue sont ecartes. Ainsi une
    archive anglaise, presque identique a la francaise, n'est jamais prise pour le paquet francais.
    « ecartes » (dict fourni par l'appelant) recoit {ordre: [Correspondance]} des mods dont seules des
    archives d'une autre langue ont ete trouvees."""
    from langue import pour_langue
    # packs de traduction des mods (TradFR_KOTOR2_v….zip...) : telecharges a cote des mods (comme K1 v1.4),
    # ils contiennent les fichiers traduits de nombreux mods et ne doivent jamais etre pris pour l'un d'eux
    import fnmatch
    from jeu_k2 import nom_normal
    motifs = [nom_normal(p["traduction"]) for p in manifeste.get("pack_langue", {}).values()
              if isinstance(p, dict) and p.get("traduction")]
    motifs += [mo[:-4] + "*" for mo in motifs if mo.endswith(".zip")]   # pack decompresse dans un dossier
    conteneurs = [c for c in conteneurs
                  if not any(fnmatch.fnmatchcase(nom_normal(c.chemin.name), mo) for mo in motifs)]
    candidats: list[Correspondance] = []
    for mod in manifeste["mods"]:
        a_patcher = paquets_a_patcher(mod)
        for paq in mod.get("paquets", []):
            if not paq.get("empreinte"):
                continue
            for c in conteneurs:
                s, racine, n, ajout = evaluer_souple(paq["empreinte"], c)
                if paq["nom"] == "" and racine != "":   # fichier isole : jamais pris dans le sous-dossier d'une archive
                    continue
                # paquet a installateur : l'archive doit contenir son tslpatchdata (sinon c'est un autre mod
                # qui embarque les memes textures, sans l'installateur)
                if paq["nom"] in a_patcher and not any(
                        e.startswith(racine) and "tslpatchdata/" in e and e.endswith(".ini") for e in c.entrees_min):
                    continue
                # « refus » : ces fichiers, a la taille pres, designent l'archive d'un autre mod
                if paq.get("refus") and all(any(c.tailles.get(e) == t and (e == f.lower() or e.endswith("/" + f.lower()))
                                                for e in c.entrees_min) for f, t in paq["refus"]):
                    continue
                if s >= seuil:
                    iso = isoler(paq, c, s, racine, ajout)
                    if iso is None:      # mod noye dans un dossier fourre-tout
                        continue
                    racine, ajout, cv, seulement = iso
                    # petite empreinte (fichiers souvent partages : 2da de base...) : le conteneur doit
                    # etre majoritairement explique par elle, sinon c'est un autre mod qui les embarque
                    exacte = (s == 1.0 and len(paq["empreinte"]) >= 3
                              and all(not isinstance(i, str) and i[1] is not None for i in paq["empreinte"]))
                    if len(paq["empreinte"]) < 5 and cv < 0.5 and not exacte:
                        continue
                    prec = sum(1 for i in paq["empreinte"] if not isinstance(i, str) and i[1] is not None)
                    candidats.append(Correspondance(mod["ordre"], paq["nom"], c, racine, s, cv,
                                                    n, len(paq["empreinte"]), ajout, prec, seulement))
    # v1.0.7 : plusieurs versions d'un meme mod dans le dossier (memes nom et contenu, numero different) :
    # seule la plus recente est gardee. Avant, l'ordre alphabetique decidait (« v1.1 » passait avant « v1.2 »).
    from jeu_k2 import famille_version
    fam = {id(c): famille_version(c.chemin.name) for c in conteneurs}
    recente: dict = {}
    for x in candidats:
        f, v = fam[id(x.conteneur)]
        if v:
            cle = (x.ordre, x.paquet, f)
            recente[cle] = max(recente.get(cle, ()), v)
    avant = {id(x.conteneur) for x in candidats}
    candidats = [x for x in candidats if not fam[id(x.conteneur)][1]
                 or fam[id(x.conteneur)][1] == recente[(x.ordre, x.paquet, fam[id(x.conteneur)][0])]]
    # deux versions de meme nom et de meme taille (texte defilant v1.0 et v1.1) : reconnues par leur contenu
    vieux = {m["ordre"]: set(m["contenu_ancien"]) for m in manifeste["mods"] if m.get("contenu_ancien")}
    perime = lambda x: bool(vieux.get(x.ordre, set()) & x.conteneur.crc)
    a_jour = {(x.ordre, x.paquet) for x in candidats if not perime(x)}
    candidats = [x for x in candidats if not perime(x) or (x.ordre, x.paquet) not in a_jour]
    restants = {id(x.conteneur) for x in candidats}
    for c in conteneurs:
        c.remplacee = id(c) in avant and id(c) not in restants
    # attribution gloutonne : meilleurs scores, puis conteneur le mieux explique, puis empreinte verifiee
    # a la taille pres (ex. memes noms de videos : les tailles exactes designent la bonne version), puis
    # empreintes longues
    candidats.sort(key=lambda x: (round(x.score, 2), round(x.couv, 2), x.precision, -x.racine.count("/"),
                                  x.conteneur.chemin.stem.lower() == x.paquet.lower(), x.attendus),
                   reverse=True)
    pris_paquet, pris_cont = set(), {}
    multilingues = {mod["ordre"] for mod in manifeste["mods"]
                    if any(p.get("langue") for p in mod.get("paquets", []))}
    res: dict[float, list[Correspondance]] = {}
    for x in candidats:
        cle = (x.ordre, x.paquet)
        if cle in pris_paquet:
            continue
        # un meme conteneur peut porter plusieurs paquets (archives groupees), mais pas deux fois la meme racine
        # (sauf dans un dossier fourre-tout, ou chaque mod ne prend que ses propres fichiers)
        cr = (str(x.conteneur.chemin), x.racine + (f"|{x.ordre}" if x.seulement and x.conteneur.genre == "dossier" else ""))
        if cr in pris_cont:
            continue
        # versions d'un meme mod en plusieurs langues : une archive ne sert qu'a une seule
        # (sinon la version anglaise serait prise aussi pour la francaise, a la racine « English/ »)
        if x.ordre in multilingues and any(
                ch == cr[0] and o == x.ordre and (r.startswith(x.racine) or x.racine.startswith(r))
                for (ch, r), (o, _) in pris_cont.items()):
            continue
        pris_paquet.add(cle)
        pris_cont[cr] = cle
        res.setdefault(x.ordre, []).append(x)
    if langue is not None:
        paq_de = {(mod["ordre"], p["nom"]): p for mod in manifeste["mods"] for p in mod.get("paquets", [])}
        for ordre in list(res):
            toutes = res[ordre]
            res[ordre] = [x for x in toutes if pour_langue(paq_de[(ordre, x.paquet)], langue)]
            if not res[ordre]:
                if ecartes is not None:
                    ecartes[ordre] = toutes
                del res[ordre]
    utilises = {k[0] for k in pris_cont}
    inconnus = [c for c in conteneurs if str(c.chemin) not in utilises]
    return res, inconnus


# ----------------------------------------------------------------- extraction

def extraire(x: Correspondance, dest: Path):
    """Extrait le paquet reconnu dans dest/<nom du paquet>/ en reproduisant
    l'arborescence de reference (celle de la build traduite)."""
    cible = dest / x.paquet / x.ajout if x.ajout else dest / x.paquet
    cible.mkdir(parents=True, exist_ok=True)
    c, rac = x.conteneur, x.racine
    garder = [(e, e[len(rac):]) for e in c.entrees if e.lower().startswith(rac)
              and (x.seulement is None or e.lower() in x.seulement)]
    if c.genre == "fichier":
        shutil.copy2(c.chemin, dest / c.chemin.name)
        return
    if c.genre == "dossier":
        for e, rel in garder:
            d = cible / rel
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(c.chemin / e, d)
        return
    if c.genre == "zip":
        try:
            with zipfile.ZipFile(c.chemin) as z:
                for e, rel in garder:
                    d = cible / rel
                    d.parent.mkdir(parents=True, exist_ok=True)
                    with z.open(e) as fs, open(d, "wb") as fd:
                        shutil.copyfileobj(fs, fd)
            return
        except Exception:
            # zip non conforme (ex. chemins en « \\ » dans l'index) : 7-Zip est plus tolerant
            if not trouver_7z():
                raise
            shutil.rmtree(cible, ignore_errors=True)    # repartir d'un dossier propre
            cible.mkdir(parents=True, exist_ok=True)
    # 7z / rar (et zip en secours) : extraction complete en temporaire puis deplacement
    # dossier temporaire HORS du dossier de travail : sous Windows, un antivirus peut retenir un .exe
    # extrait (HoloPatcher.exe...) et empecher l'effacement ; un reste de tslpatchdata vide dans le
    # dossier de travail etait alors pris pour le vrai (« changes.ini introuvable »)
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="k2x_"))
    try:
        if trouver_7z():
            # 7-Zip d'abord : il gere tous les filtres (BCJ2...) que py7zr ne connait pas
            _extraire_7z_exe(c.chemin, tmp)
        elif c.genre == "7z":
            import py7zr
            with py7zr.SevenZipFile(c.chemin) as z:
                z.extractall(tmp)
        else:
            raise RuntimeError("7-Zip est necessaire pour ouvrir cette archive")
        for e, rel in garder:
            s = tmp / e.replace("\\", "/")
            d = cible / rel.replace("\\", "/")
            d.parent.mkdir(parents=True, exist_ok=True)
            try:
                shutil.move(str(s), d)
            except OSError:            # source retenue (antivirus) : une copie suffit
                shutil.copy2(s, d)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _sans_console() -> dict:
    """Programme sans console (.exe --windowed) : 7-Zip ne doit ni ouvrir de fenetre ni attendre le clavier."""
    if sys.platform == "win32":
        return {"creationflags": 0x08000000, "stdin": subprocess.DEVNULL}   # CREATE_NO_WINDOW
    return {"stdin": subprocess.DEVNULL}


def _extraire_7z_exe(p: Path, dest: Path):
    exe = trouver_7z()
    if not exe:
        raise RuntimeError("7-Zip est necessaire pour ouvrir cette archive")
    for essai in (1, 2):      # une seconde tentative si 7-Zip a ete interrompu
        r = subprocess.run([exe, "x", "-y", f"-o{dest}", str(p)], capture_output=True, **_sans_console())
        if r.returncode == 0:
            return
        if essai == 1:
            shutil.rmtree(dest, ignore_errors=True)
            dest.mkdir(parents=True, exist_ok=True)
    msg = (r.stderr or r.stdout or b"").decode("utf-8", "replace").strip().splitlines()
    raise RuntimeError(f"7-Zip n'a pas pu extraire {p.name} (code {r.returncode})"
                       + (f" : {msg[-1]}" if msg else "") + ". Archive peut-etre incomplete : retelechargez-la.")


# ----------------------------------------------------------------- traduction

def appliquer_traduction(trad_mod: Path, travail: Path) -> tuple[int, list[str]]:
    """Recopie les fichiers francais (patch TradFR, dossier mods/<ordre>/) sur le mod extrait.
    Meme arborescence que la build de reference : paquet/chemin relatif."""
    n, absents = 0, []
    if not trad_mod.is_dir():
        return 0, []
    for f in trad_mod.rglob("*"):
        if not f.is_file():
            continue
        rel = f.relative_to(trad_mod)
        d = _chemin_insensible(travail, rel)
        if d is None:   # fichier isole (mod sans paquet) : on le cherche par son nom
            trouves = [p for p in travail.rglob("*") if p.is_file() and p.name.lower() == f.name.lower()]
            if len(trouves) == 1:
                d = trouves[0]
            elif rel.parent != Path(".") and _chemin_insensible(travail, rel.parent) is not None:
                d = _chemin_insensible(travail, rel.parent) / f.name   # fichier ajoute (LisezMoi FR...)
            else:
                absents.append(rel.as_posix())
                continue
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, d)
        n += 1
    return n, absents


def _chemin_insensible(base: Path, rel: Path) -> Path | None:
    cur = base
    for part in rel.parts:
        if not cur.is_dir():
            return None
        nxt = next((c for c in cur.iterdir() if c.name.lower() == part.lower()), None)
        if nxt is None:
            return None
        cur = nxt
    return cur


# ----------------------------------------------------------------- empreintes (outil de preparation)

IGNORES_DOSSIERS = {"backup", "uninstall", "__macosx", "source scripts", "source"}
IGNORES_EXT = {".txt", ".rtf", ".pdf", ".md", ".doc", ".docx", ".jpg", ".jpeg", ".png", ".gif", ".bmp",
               ".url", ".html", ".htm", ".log", ".exe", ".dll", ".nss", ".bat", ".ps1", ".sh"}


def utile_pour_empreinte(rel: str) -> bool:
    p = PurePosixPath(rel.lower())
    if any(part in IGNORES_DOSSIERS for part in p.parts[:-1]):
        return False
    nom = p.name
    if nom.startswith("installlog") or nom in (".ds_store", "thumbs.db", "dialog.tlk") or "_fr." in nom:
        return False
    if p.suffix in IGNORES_EXT:
        return False
    return True


def construire_empreintes(inventaire: dict[str, list[tuple[str, int]]], traduits: dict[str, set[str]] | None = None,
                          maxi: int = 40) -> dict[str, list[dict]]:
    """inventaire : {dossier_fr: [(chemin relatif au dossier du mod, taille)]} -> {dossier_fr: [paquets]}.
    Un paquet = un sous-dossier de premier niveau (une archive d'origine), ou les fichiers isoles.
    La taille sert a distinguer les fichiers homonymes (changes.ini, baseitems.2da...), sauf pour
    les fichiers modifies par la traduction (traduits[dossier] = chemins en minuscules)."""
    traduits = traduits or {}
    freq: Counter[str] = Counter()
    par_mod: dict[str, dict[str, list[tuple[str, int | None]]]] = {}
    for dossier, fichiers in inventaire.items():
        tr = traduits.get(dossier, set())
        paq: dict[str, list] = {}
        for rel, taille in fichiers:
            t_ = None if rel.lower() in tr else taille
            parts = rel.split("/")
            if len(parts) == 1:
                if utile_pour_empreinte(rel):
                    paq.setdefault("", []).append((rel, t_))
                continue
            if utile_pour_empreinte("/".join(parts[1:])):
                paq.setdefault(parts[0], []).append(("/".join(parts[1:]), t_))
        par_mod[dossier] = paq
        for fs in paq.values():
            freq.update({PurePosixPath(f).name.lower() for f, _ in fs})
    res: dict[str, list[dict]] = {}
    for dossier, paq in par_mod.items():
        lst = []
        for nom, fs in paq.items():
            fs = sorted(set(fs), key=lambda x: (freq[PurePosixPath(x[0]).name.lower()], x[1] is None, x[0].lower()))
            lst.append({"nom": nom, "empreinte": [list(x) for x in fs[:maxi]], "total": len(fs)})
        res[dossier] = lst
    return res


# ----------------------------------------------------------------- lecture ponctuelle (fenetre)

def lire_fichier(c: Conteneur, chemin: str) -> bytes | None:
    """Lit un seul fichier d'un conteneur (chemin tel que liste dans c.entrees)."""
    try:
        if c.genre == "dossier":
            return (c.chemin / chemin).read_bytes()
        if c.genre == "fichier":
            return c.chemin.read_bytes()
        if c.genre == "zip":
            with zipfile.ZipFile(c.chemin) as z:
                return z.read(chemin)
        if c.genre == "7z":
            return _lire_7z(c.chemin, chemin)
        if c.genre == "rar":
            exe = trouver_7z()
            if exe:
                return subprocess.run([exe, "e", "-so", str(c.chemin), chemin], capture_output=True, **_sans_console()).stdout
    except Exception:
        return None
    return None


def _lire_7z(archive: Path, chemin: str) -> bytes | None:
    """Un fichier d'un .7z. py7zr 1.0 a supprime SevenZipFile.read() : on extrait le seul fichier voulu
    dans un dossier temporaire, puis 7-Zip en secours."""
    import tempfile
    try:
        import py7zr
        with py7zr.SevenZipFile(archive) as z:
            if hasattr(z, "read"):                     # py7zr < 1.0
                res = z.read([chemin])
                if res:
                    return next(iter(res.values())).read()
        with tempfile.TemporaryDirectory() as t:
            with py7zr.SevenZipFile(archive) as z:
                z.extract(path=t, targets=[chemin])
            p = Path(t) / chemin
            if p.is_file():
                return p.read_bytes()
    except Exception:
        pass
    exe = trouver_7z()
    if exe:
        b = subprocess.run([exe, "e", "-so", str(archive), chemin], capture_output=True, **_sans_console()).stdout
        return b or None
    return None


def cle_tslpatchdata(parties) -> tuple:
    """Ordre de preference entre plusieurs dossiers tslpatchdata d'un meme mod : le moins profond,
    puis celui qui n'est pas un correctif/option (« Patch - K2 Force Powers », « Compatibility »...).
    Partage par l'analyse (fenetre) et l'installation, pour qu'elles choisissent le meme."""
    p = [x.lower() for x in parties]
    dossiers = p[:-1] if p and p[-1] == "tslpatchdata" else p
    secondaire = any(m in d for d in dossiers for m in ("patch", "compat", "optional", "option -", "addon"))
    return (len(p), secondaire, "/".join(p))


def chercher_namespaces(c: Conteneur, racine: str) -> str | None:
    """Chemin (casse d'origine) du namespaces.ini du dossier tslpatchdata principal du paquet."""
    cands = [e for e in c.entrees if e.lower().startswith(racine) and e.lower().endswith("tslpatchdata/namespaces.ini")]
    return min(cands, key=lambda e: cle_tslpatchdata(e[len(racine):].split("/")[:-1])) if cands else None
