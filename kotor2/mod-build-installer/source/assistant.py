"""Logique de l'assistant (sans interface) : verification du jeu, analyse des telechargements,
etat de chaque mod et options proposees au joueur. Testable sans fenetre."""
from __future__ import annotations

import fnmatch
import re
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import jeu_k2 as J
import langue as L
from langue import T, champ, pour_langue


def dossier_base() -> Path:
    """Dossier de l'installateur (a cote de l'.exe une fois compile)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).parent


def chemin_donnees(nom: str) -> Path:
    for d in (dossier_base() / "donnees", dossier_base()):
        if (d / nom).exists():
            return d / nom
    return dossier_base() / "donnees" / nom


def charger_manifeste() -> dict:
    return json.loads(chemin_donnees("manifeste_k2.json").read_text(encoding="utf-8"))


def _cle_version(p: Path):
    # tri par numero de version (v0.9.1 apres v0.9, v1.1.10 apres v1.1.9), pas par ordre alphabetique
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", J.nom_normal(p.stem))]


def patch_traduction(motif: str = "TradFR_KOTOR2_v*.zip", *dossiers: Path) -> Path | None:
    """Pack de traduction des mods (le motif vient du pack de langue du manifeste).
    Comme pour K1 depuis la v1.4, le pack se telecharge sur sa page Deadly Stream, comme les autres
    mods : on le cherche d'abord dans le dossier des telechargements du joueur (« dossiers »), puis a
    cote de l'installateur. La version la plus recente trouvee l'emporte."""
    trouves = []
    for d in (*dossiers, dossier_base() / "donnees", dossier_base()):
        try:
            if d and d.is_dir():
                # v1.0.7 : Nexus remplace les tirets bas par des espaces (« TradDE KOTOR2 V0.9….zip »)
                trouves += [p for p in d.iterdir() if fnmatch.fnmatchcase(J.nom_normal(p.name), J.nom_normal(motif))
                            and p.is_file()]
        except OSError:
            pass
    return max(trouves, key=_cle_version) if trouves else None


def version_perimee(nom: str, derniere: str | None) -> tuple[str, str] | None:
    """(version trouvee, derniere version connue) si l'archive est plus ancienne. « derniere » vient du manifeste
    (« derniere_version ») : l'installateur ne va pas sur Internet, il connait les versions sorties avant lui."""
    if not derniere:
        return None
    v = J.famille_version(nom)[1]
    return (J.version_texte(nom), derniere) if v and v < J.famille_version("x_v" + derniere)[1] else None


# ----------------------------------------------------------------- jeu

def chemins_jeu_probables() -> list[Path]:
    import jeu_k2
    return jeu_k2.chemins_jeu_probables()
    cands = []
    for lecteur in "CDEFG":
        for sous in (r"Program Files (x86)\Steam\steamapps\common\swkotor",
                     r"Program Files\Steam\steamapps\common\swkotor",
                     r"SteamLibrary\steamapps\common\swkotor",
                     r"Steam\steamapps\common\swkotor",
                     r"GOG Games\Star Wars - KotOR",
                     r"Program Files (x86)\GOG Galaxy\Games\Star Wars - KotOR"):
            cands.append(Path(f"{lecteur}:\\") / sous)
    return [c for c in cands if (c / "chitin.key").is_file()]


def dossier_lisible(p: Path) -> bool:
    """Le dossier existe et son lecteur repond (lecteur illisible : WinError 87 au lieu de « non »)."""
    try:
        return bool(p) and p.is_dir()
    except OSError:
        return False


def version_ancienne(exe: Path) -> str | None:
    """Message si swkotor2.exe est l'ancienne version (branche Steam « legacypc » : 4 848 Ko, 3C-FD et
    les mods ne conviennent pas), sinon None. Version d'Aspyr : signature connue, ou 6 434 Ko."""
    try:
        if J.version_exe(exe) or exe.stat().st_size >= 6_000_000:
            return None
    except OSError:
        return None
    return T('Cette version de KOTOR 2 est ancienne : les mods de la build ont besoin de la version mise à jour par Aspyr.\n\n'
             'Sur Steam : clic droit sur le jeu > Propriétés > Versions et bêtas du jeu, choisissez « Version publique par défaut » à la place de « legacypc », puis attendez la fin de la mise à jour.\n\n'
             'Sur GOG : installez la dernière version du jeu.\n\n'
             "Relancez ensuite l'analyse. Rien n'a été modifié dans votre jeu.",
             'This is an old version of KOTOR 2: the mods of the build need the version updated by Aspyr.\n\n'
             'On Steam: right-click the game > Properties > Game Versions & Betas, choose "Default Public Version" instead of "legacypc", then wait for the update to finish.\n\n'
             'On GOG: install the latest version of the game.\n\n'
             'Then run the analysis again. Nothing has been changed in your game.')


def verifier_jeu(p: Path) -> str | None:
    """None si le dossier est bien KOTOR 2, sinon le probleme en clair."""
    if not dossier_lisible(p):
        return T("Ce dossier n'existe pas.", "This folder does not exist.")
    if not (p / "chitin.key").is_file():
        return T("Ce n'est pas le dossier de KOTOR : chitin.key est introuvable.",
                 "This is not the KOTOR folder: chitin.key was not found.")
    if (p / "swkotor2.exe").is_file():
        return version_ancienne(p / "swkotor2.exe")
    if (p / "swkotor.exe").is_file():
        return T("C'est le dossier de KOTOR 1, pas de KOTOR 2.", "This is the KOTOR 1 folder, not KOTOR 2.")
    return T("swkotor2.exe est introuvable dans ce dossier.", "swkotor2.exe was not found in this folder.")
    return None


def override_non_vide(p: Path) -> int:
    o = p / "Override"
    return sum(1 for _ in o.iterdir()) if o.is_dir() else 0


# ----------------------------------------------------------------- analyse

@dataclass
class EtatMod:
    ordre: float
    nom: str
    auteur: str
    etat: str                 # trouve, partiel, manquant, saute, manuel, attente
    sources: list[str] = field(default_factory=list)
    detail: str = ""
    liens: list[str] = field(default_factory=list)
    # (version trouvee, version disponible) : une version plus recente existe sur la page du mod
    perimee: tuple[str, str] | None = None


@dataclass
class Analyse:
    mode_build: bool
    etats: list[EtatMod]
    inconnus: list[str]
    reconnus: dict | None
    espaces: dict = field(default_factory=dict)   # ordre -> [EspaceNom] (patchers a options)
    illisibles: list = field(default_factory=list)   # [(nom d'archive, raison)] : archives que 7-Zip n'a pas pu lire
    # mode public : variantes reellement telechargees pour un choix exclusif {(ordre, id du choix): {ids}}
    variantes: dict = field(default_factory=dict)
    # mods dont seule une version dans une autre langue que celle du jeu a ete telechargee (ex. crawl
    # d'ouverture) : {ordre: [(code de langue, Correspondance)]} ; le joueur confirme avant les choix
    autre_langue: dict = field(default_factory=dict)
    langues_acceptees: dict = field(default_factory=dict)   # {ordre: code de langue} confirme par le joueur
    anciennes: list = field(default_factory=list)   # versions depassees par une autre archive du dossier

    def accepter_langue(self, ordre, code: str, corr) -> None:
        """Le joueur garde la version d'une autre langue : le mod devient « trouve »."""
        self.langues_acceptees[ordre] = code
        self.reconnus[ordre] = [corr]
        self.autre_langue.pop(ordre, None)
        for e in self.etats:
            if e.ordre == ordre:
                e.etat, e.detail, e.sources = "trouve", "", [corr.conteneur.chemin.name]

    def compte(self, etat: str) -> int:
        return sum(1 for e in self.etats if e.etat == etat)


def analyser(m: dict, dossier: Path, langue: str | None = "fr") -> Analyse:
    """« langue » : langue du jeu. Les mods et paquets marques pour une autre langue sont ignores."""
    from installateur_k2 import lire_namespaces, lire_namespaces_texte, decoder_ini
    mods = sorted(m["mods"], key=lambda x: x["ordre"])
    build = any(x["dossier_fr"] and (dossier / x["dossier_fr"]).is_dir() for x in mods[:20])
    reconnus, inconnus, espaces, illisibles, ecartes = None, [], {}, [], {}
    anciennes = []
    if not build:
        from reconnaissance import inventorier, reconnaitre, lire_fichier, chercher_namespaces
        conts = inventorier(dossier)
        reconnus, inc = reconnaitre(m, conts, langue=langue, ecartes=ecartes)
        anciennes = sorted(c.chemin.name for c in inc if c.remplacee)
        inc = [c for c in inc if not c.remplacee]
        def _date(c):
            try:
                return c.chemin.stat().st_mtime
            except OSError:
                return 0
        inconnus = [c.chemin.name for c in sorted(inc, key=_date, reverse=True)]   # les plus recents d'abord
        illisibles = [(c.chemin.name, c.erreur) for c in inc if getattr(c, "erreur", None)]
    etats = []
    variantes_dispo: dict = {}
    for x in mods:
        nom = champ(x, "nom").replace("**", "")
        e = EtatMod(x["ordre"], nom, L.auteur(x, langue), "", liens=x.get("liens", []))
        if x["action"] == "sauter":
            e.etat, e.detail = "saute", champ(x, "raison_saut")
        elif x["action"] != "installer":
            e.etat, e.detail = "attente", champ(x, "raison_saut")
        elif not pour_langue(x, langue):
            e.etat = "saute"
            e.detail = champ(x, "raison_autre_langue") or T('version {v0} uniquement', '{v0} version only', v0=L.nom_langue(x['langue']))
        elif x["type"] == "script":
            e.etat, e.detail = "trouve", T("operation automatique", "automatic step")
        elif x["type"] == "executable":
            if not x.get("programme"):     # 4 Go : simple verification, le patch vient de 3C-FD
                e.etat, e.detail = "trouve", T("vérification automatique (patch appliqué par 3C-FD)",
                                               "automatic check (patch applied by 3C-FD)")
            else:
                import jeu_k2 as J
                dossiers = [dossier] + ([dossier / x["dossier_fr"]] if x.get("dossier_fr") else [])
                exe = J.trouver_programme(dossiers, x["programme"])
                e.etat = "trouve" if exe else "manquant"
                e.sources = [exe.name] if exe else []
        elif build:
            src = dossier / x.get("dossier_build", x["dossier_fr"])
            e.etat = "trouve" if src.is_dir() else ("facultatif" if x.get("facultatif") else "manquant")
            e.sources = [src.name] if src.is_dir() else []
        else:
            attendus = [p for p in x.get("paquets", []) if p.get("empreinte") and pour_langue(p, langue)]
            noms_ok = {p["nom"] for p in x.get("paquets", []) if pour_langue(p, langue)}
            corr = [c for c in reconnus.get(x["ordre"], []) if c.paquet in noms_ok]
            vus = {c.paquet for c in corr}
            # choix exclusifs entre variantes (ex. tete de Visas, Station Citadelle 2K/4K) : une seule
            # variante telechargee suffit ; les autres ne manquent pas (le joueur ne les veut pas)
            noms_variantes = set()
            for ch in x.get("choix", []):
                if ch.get("multiple"):
                    continue
                req = {v["id"]: {p["nom"] for p in attendus
                                 if any("{" not in d and (d == p["nom"] or d.startswith(p["nom"] + "/"))
                                        for d in v.get("dossiers", []))}
                       for v in ch["variantes"]}
                if not any(req.values()):
                    continue
                noms_variantes |= set().union(*req.values())
                dispo = {vid for vid, r in req.items() if r and r <= vus}
                if dispo != {vid for vid, r in req.items() if r}:
                    variantes_dispo[(x["ordre"], ch["id"])] = dispo
            manquants = [p for p in attendus if p["nom"] not in vus and p["nom"] not in noms_variantes]
            sans_variante = [k for k, d in variantes_dispo.items() if k[0] == x["ordre"] and not d]
            if not corr:
                e.etat = "facultatif" if x.get("facultatif") else "manquant"
            elif manquants or sans_variante:
                e.etat = "partiel"
                manque = [p["nom"] or "fichier" for p in manquants]
                if sans_variante:      # aucune variante complete : on cite celles qui sont possibles
                    manque.append(" / ".join(sorted(p["nom"] for p in attendus if p["nom"] in noms_variantes)))
                e.detail = T("manque : ", "missing: ") + ", ".join(manque)
            else:
                e.etat = "trouve"
            e.sources = [c.conteneur.chemin.name for c in corr]
            e.perimee = next((p for p in (version_perimee(n, x.get("derniere_version")) for n in e.sources) if p), None)
            for c in corr:       # meme nom d'une version a l'autre : le contenu tranche
                for k, v in x.get("contenu_ancien", {}).items():
                    if k in c.conteneur.crc:
                        e.perimee = (v, x["derniere_version"])
        etats.append(e)
        # options des installateurs (namespaces) lisibles avant installation
        if x["type"] == "patcher" and e.etat in ("trouve", "partiel"):
            try:
                if build:
                    src = dossier / x["dossier_fr"]
                    from reconnaissance import cle_tslpatchdata
                    tpds = [p for p in src.rglob("*") if p.is_dir() and p.name.lower() == "tslpatchdata"]
                    tpd = min(tpds, key=lambda p: cle_tslpatchdata(p.relative_to(src).parts)) if tpds else None
                    ns = [p for p in tpd.iterdir() if p.name.lower() == "namespaces.ini"] if tpd else []
                    lst = lire_namespaces(ns[0]) if ns else []
                else:
                    lst = []
                    for c in reconnus.get(x["ordre"], []):
                        chemin = chercher_namespaces(c.conteneur, c.racine)
                        if chemin:
                            b = lire_fichier(c.conteneur, chemin)
                            if b:
                                lst = lire_namespaces_texte(decoder_ini(b))
                                break
                if isinstance(x.get("options_exclusives"), list):   # seulement les variantes proposees
                    lst = [n for n in lst if option_cochee(n, x["options_exclusives"])]
                if len(lst) > 1:
                    espaces[x["ordre"]] = lst
            except Exception:
                pass
    # mod a versions par langue (choix « fixe » suivant la langue du jeu) : la version du jeu existe, mais
    # le joueur n'en a telecharge qu'une autre. On ne l'ecarte plus en silence, on lui demandera.
    autre_langue = {}
    for x in mods:
        paqs = x.get("paquets", [])
        if (x["ordre"] in ecartes and x["action"] == "installer" and pour_langue(x, langue)
                and any(c.get("fixe") and c.get("defaut_langue") for c in x.get("choix", []))
                and any(p.get("langue") and pour_langue(p, langue) for p in paqs)):
            code = {p["nom"]: p.get("langue") for p in paqs}
            autre_langue[x["ordre"]] = [(code[c.paquet], c) for c in ecartes[x["ordre"]] if code.get(c.paquet)]
    return Analyse(build, etats, inconnus, reconnus, espaces, illisibles, variantes_dispo, autre_langue,
                   anciennes=anciennes)


# ------------------------------------------------- recuperer les archives du dossier Telechargements (v1.0.7)

def dossier_telechargements() -> Path | None:
    """Dossier Telechargements de Windows, meme deplace sur un autre disque par le joueur."""
    if sys.platform == "win32":
        try:
            import ctypes
            import uuid
            guid = (ctypes.c_byte * 16).from_buffer_copy(uuid.UUID("374DE290-123F-4565-9164-39C4925E467B").bytes_le)
            p = ctypes.c_wchar_p()
            if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(p)) == 0:
                d = Path(p.value)
                ctypes.windll.ole32.CoTaskMemFree(p)
                if d.is_dir():
                    return d
        except (OSError, AttributeError, ValueError):
            pass
    d = Path.home() / "Downloads"
    return d if d.is_dir() else None


def chercher_telechargements(m: dict, source: Path, langue: str | None, dl: Path) -> list[Path]:
    """Archives de « dl » utiles a la build et absentes (ou plus anciennes) dans le dossier des mods. Seuls les
    fichiers a la racine sont regardes, et rien n'est modifie. Les archives deja presentes sont comparees en meme
    temps : une archive de « dl » n'est retenue que si elle convient mieux qu'elles."""
    from reconnaissance import EXT_ARCHIVES, inventorier, lister_archive, reconnaitre
    fichiers = sorted((p for p in dl.iterdir() if p.is_file()), key=lambda p: p.name.lower())
    # certains mods existent pour les deux jeux avec les memes fichiers : celui de KOTOR 1 reste ou il est
    def pour_k1(p):
        n = J.nom_normal(p.name)
        return (re.search(r"(?<![a-z0-9])(k1|kotor[_-]?1)(?![a-z0-9])", n)
                and not re.search(r"(?<![a-z0-9])(k2|kotor[_-]?2|tsl)(?![a-z0-9])", n))
    conts = [lister_archive(p) for p in fichiers if p.suffix.lower() in EXT_ARCHIVES and not pour_k1(p)]
    conts = [c for c in conts if c.entrees and not c.erreur]
    res, _ = reconnaitre(m, inventorier(source) + conts, langue=langue)      # a egalite, le dossier des mods gagne
    de_dl = {id(c) for c in conts}
    pris = {x.conteneur.chemin for v in res.values() for x in v if id(x.conteneur) in de_dl}
    pack = m.get("pack_langue", {}).get(langue or "", {})
    if isinstance(pack, dict) and pack.get("traduction"):
        mo = J.nom_normal(pack["traduction"])
        ici = [c.chemin for c in conts if fnmatch.fnmatchcase(J.nom_normal(c.chemin.name), mo)]
        la = patch_traduction(pack["traduction"], source)
        if ici:
            neuf = max(ici, key=_cle_version)
            if not la or J.famille_version(neuf.name)[1] > J.famille_version(la.name)[1]:
                pris.add(neuf)
    # programmes : TSLRCM, 3C-FD, KMRP (seulement s'il n'y en a pas deja un)
    motifs = [x["programme"] for x in m["mods"] if x.get("programme") and x.get("action") == "installer"]
    motifs += [[e["exe"]] for e in m.get("etapes_finales", []) if e.get("exe")]
    for mos in motifs:
        if J.trouver_programme([source], mos):
            continue
        ici = [p for p in fichiers if any(fnmatch.fnmatch(p.name.lower(), mo.lower()) for mo in mos)]
        if ici:
            pris.add(max(ici, key=lambda p: p.stat().st_mtime))
    return sorted(pris, key=lambda p: p.name.lower())


def recuperer(fichiers: list[Path], dest: Path) -> tuple[list[str], list[tuple[str, str]]]:
    """Deplace les archives dans le dossier des mods, sans jamais ecraser un fichier. D'un disque a l'autre,
    l'original n'est efface qu'une fois la copie complete. Renvoie (noms deplaces, [(nom, probleme)])."""
    import os
    import shutil
    ok, echecs = [], []
    for p in fichiers:
        cible, n = dest / p.name, 1
        while cible.exists():
            cible, n = dest / f"{p.stem} ({n}){p.suffix}", n + 1
        tmp = cible.with_name(cible.name + ".part")
        try:
            if disque(p) == disque(dest):
                os.rename(p, cible)
            else:
                taille = p.stat().st_size
                libre = place_libre(dest)
                if libre is not None and libre < taille:
                    raise OSError(T("place insuffisante sur le disque {v0}", "not enough space on drive {v0}", v0=disque(dest)))
                shutil.copy2(p, tmp)
                if tmp.stat().st_size != taille:
                    raise OSError(T("copie incomplète", "incomplete copy"))
                os.rename(tmp, cible)
                try:
                    p.unlink()
                except OSError:      # copie reussie, original retenu : sans consequence
                    pass
            ok.append(cible.name)
        except OSError as e:
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
            echecs.append((p.name, e.strerror or str(e)))
    return ok, echecs


# --------------------------------------------------------------------------- place sur les disques (v1.0.3)
GO = 2 ** 30                # comme l'Explorateur de Windows
MARGE_TEMP, MARGE_JEU = 1 * GO, 2 * GO      # TSLRCM, sauvegardes, fichiers crees par les patchers
# fichiers qui finissent dans le jeu (pas les notices, captures ni installateurs livres avec les mods)
EXT_JEU = {".tpc", ".tga", ".txi", ".mdl", ".mdx", ".bik", ".wav", ".mp3", ".mod", ".rim", ".erf", ".2da", ".dlg",
           ".gui", ".lip", ".ncs", ".uti", ".utc", ".utp", ".are", ".git", ".ifo", ".jrl", ".lyt", ".vis", ".wok",
           ".dwk", ".pwk", ".ssf"}


def disque(p: Path) -> str:
    """Disque d'un dossier, tel que le joueur le connait (« C: »)."""
    import os
    return Path(os.path.abspath(p)).anchor.rstrip("\\/") or "/"


def place_libre(p: Path) -> int | None:
    """Octets libres sur le disque de ce dossier (None si on ne peut pas le savoir)."""
    import os
    import shutil
    try:
        return shutil.disk_usage(Path(os.path.abspath(p)).anchor).free
    except OSError:
        return None


def place_necessaire(a: Analyse, m: dict, ignores=()) -> tuple[int, int]:
    """(place temporaire, place dans le jeu), en octets, pour les mods retenus. Chaque mod est decompresse
    en entier dans le dossier temporaire puis efface : seul le plus gros compte. Dans le jeu, un fichier
    de meme nom remplace le precedent. Controle sur de vraies installations : 35,6 Go calcules pour 33,3."""
    if not a.reconnus:
        return 0, 0
    noms, temp = {}, 0
    for x in sorted(m["mods"], key=lambda y: y["ordre"]):
        if x["action"] != "installer" or x["ordre"] in ignores:
            continue
        mod = 0
        for c in a.reconnus.get(x["ordre"], []):
            cont = c.conteneur
            for e in cont.entrees:
                cle = e.lower()
                taille = cont.tailles.get(cle) or 0
                if cle.startswith(c.racine):
                    nom = cle.rsplit("/", 1)[-1]
                    if Path(nom).suffix in EXT_JEU:
                        noms[nom] = taille
                    mod += taille
                elif cont.genre in ("7z", "rar"):      # 7-Zip extrait toute l'archive
                    mod += taille
        temp = max(temp, mod)
    return temp + MARGE_TEMP, sum(noms.values()) + MARGE_JEU


def disques_trop_pleins(a: Analyse, m: dict, jeu: Path, ignores=()) -> list[tuple[str, int, int]]:
    """[(disque, Go necessaires, Go libres)] des disques ou la place risque de manquer."""
    import math
    import tempfile
    if not a.reconnus:
        return []
    temp, dans_jeu = place_necessaire(a, m, ignores)
    besoins: dict[str, list] = {}
    for dossier, n in ((Path(tempfile.gettempdir()), temp), (jeu, dans_jeu)):
        b = besoins.setdefault(disque(dossier).upper(), [dossier, 0])
        b[1] += n
    res = []
    for d, (dossier, n) in besoins.items():
        libre = place_libre(dossier)
        if libre is not None and libre < n:
            res.append((d, math.ceil(n / GO), int(libre / GO)))
    return res


def options_defaut(m: dict, ordre, langue: str | None = None, ecran: str | None = None) -> list[str]:
    """Options cochees d'office : celles du guide (ou celles de son format d'ecran), plus celles de la langue du jeu."""
    x = next(y for y in m["mods"] if y["ordre"] == ordre)
    base = (x.get("selon_ecran", {}).get(ecran) if ecran else None) or x.get("options", [])
    return [o for o in base if not o.startswith("(")] + list(x.get("options_langue", {}).get(langue or "", []))


def options_auto(m: dict, ordre, langue: str | None = None, ecran: str | None = None) -> dict[str, str]:
    """Options cochees automatiquement, avec la raison a afficher : « langue » ou « ecran »."""
    x = next(y for y in m["mods"] if y["ordre"] == ordre)
    res = {o.lower(): "langue" for o in x.get("options_langue", {}).get(langue or "", [])}
    if ecran and x.get("selon_ecran", {}).get(ecran):
        res.update({o.lower(): "ecran" for o in x["selon_ecran"][ecran] if o not in x.get("options", [])})
    return res


def option_cochee(espace, defauts: list[str]) -> bool:
    cles = {espace.namespace_id.lower(), Path(espace.ini_filename).stem.lower(), espace.name.lower()}
    return any(d.lower() in cles for d in defauts)


def langue_systeme() -> str:
    """Langue de Windows (« fr », « en »...), pour l'interface quand le jeu n'est pas encore choisi."""
    import locale
    try:
        import ctypes
        lcid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        nom = locale.windows_locale.get(lcid, "")
    except Exception:
        nom = (locale.getlocale()[0] or "")
    return nom[:2].lower() or "en"
