"""Installateur KOTOR 1 - build Neocities traduite (prototype).

Lit manifeste_k1.json et installe chaque mod dans l'ordre :
  1. copie de travail du mod (la source n'est jamais modifiee)
  2. suppressions_avant  (fichiers retires de la copie de travail)
  3. installation : patcher (PyKotor / HoloPatcher) et/ou copie dans Override
  4. retouches_apres     (dans Override)
Chaque etape nomme le mod et son auteur ; un journal et Credits.txt sont ecrits.

Credits : HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0), TSLPatcher (stoffe, Fair Strides),
guide Neocities (KOTOR Community Portal), et l'auteur de chaque mod (voir Credits.txt).
"""
from __future__ import annotations

import fnmatch
import json
import shutil
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import langue as L
from langue import T, champ, pour_langue


# ----------------------------------------------------------------- utilitaires

def _lower_index(dossier: Path) -> dict[str, Path]:
    return {p.name.lower(): p for p in dossier.iterdir()} if dossier.is_dir() else {}


def copier_dans(src: Path, dossier: Path, ecraser: bool = True) -> str:
    """Copie un fichier dans un dossier en ignorant la casse (comme Windows).
    Renvoie 'nouveau', 'ecrase' ou 'garde'."""
    dossier.mkdir(parents=True, exist_ok=True)
    existant = next((p for p in dossier.iterdir() if p.name.lower() == src.name.lower()), None)
    if existant is not None:
        if not ecraser:
            return "garde"
        existant.unlink()
        shutil.copy2(src, dossier / src.name)
        return "ecrase"
    shutil.copy2(src, dossier / src.name)
    return "nouveau"


def trouver_insensible(dossier: Path, nom: str) -> Path | None:
    return next((p for p in dossier.iterdir() if p.name.lower() == nom.lower()), None) if dossier.is_dir() else None


def chemin_rel(p: Path, base: Path) -> str:
    return p.relative_to(base).as_posix()


@dataclass
class EspaceNom:
    namespace_id: str
    ini_filename: str
    data_folderpath: str
    name: str


def lire_texte_ini(p: Path) -> str:
    """Les ini de TSLPatcher sont souvent en Windows-1252 (accents des traductions)."""
    b = p.read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            continue
    return b.decode("latin-1")


def lire_namespaces(p: Path) -> list[EspaceNom]:
    """Lecture de namespaces.ini, tolerante a l'encodage et a la casse."""
    return lire_namespaces_texte(lire_texte_ini(p))


def decoder_ini(b: bytes) -> str:
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            continue
    return b.decode("latin-1")


def lire_namespaces_texte(texte: str) -> list[EspaceNom]:
    import configparser
    cp = configparser.ConfigParser(delimiters=("=",), allow_no_value=True, strict=False,
                                   interpolation=None, inline_comment_prefixes=(";", "#"))
    cp.optionxform = str.lower
    cp.read_string(texte)
    sections = {s.lower(): s for s in cp.sections()}
    ids = cp[sections["namespaces"]]
    res = []
    for _, nid in ids.items():
        sec = cp[sections[nid.strip().lower()]]
        res.append(EspaceNom(sections[nid.strip().lower()], sec.get("ininame", "changes.ini").strip(),
                             sec.get("datapath", "").strip(), sec.get("name", "").strip()))
    return res


def corriger_pykotor():
    """PyKotor 2.3.x : reader.py appelle ModificationsNSS(file, replace) alors que 'replace'
    est un argument nomme -> TypeError sur tout mod qui compile des scripts ([CompileList])."""
    from pykotor.tslpatcher.mods import nss
    init = nss.ModificationsNSS.__init__
    if getattr(init, "_k1", False):
        return
    def __init__(self, filename, replace=None, modifiers=None, **kw):
        kw.setdefault("replace", replace)
        kw.setdefault("modifiers", modifiers)
        init(self, filename, **kw)
    __init__._k1 = True
    nss.ModificationsNSS.__init__ = __init__
    # 2DA binaires dont l'en-tete annonce une taille de donnees nulle (ex. correctif du mod 1,
    # feat.2da / featgain.2da) : le lecteur Kaitai de PyKotor lit alors des cases VIDES sans
    # erreur -> onglet Dons qui plante en jeu. Le lecteur classique (comme le jeu) ignore ce champ.
    from pykotor.resource.formats.twoda import io_twoda
    from pykotor.common.stream import BinaryReader
    io_twoda._load_twoda_from_kaitai = lambda data: io_twoda._load_twoda_legacy(BinaryReader.from_bytes(data, 0))
    # Capsule.add (PyKotor 2.3.x) ecrit d'abord la ressource modifiee PUIS recopie toutes les
    # ressources existantes par-dessus : toute modification d'un fichier DEJA present dans un
    # .mod/.rim etait perdue en silence (ex. mod 110 Ixgil le Bith, et la plupart des correctifs
    # de modules). Ordre corrige : l'existant d'abord, la nouvelle version ensuite.
    from pykotor.extract import capsule as _cap
    from pykotor.resource.formats.erf import ERF, ERFType, write_erf
    from pykotor.resource.formats.rim import RIM, write_rim
    from pykotor.tools.misc import is_rim_file, is_any_erf_type_file
    def _add(self, resname, restype, resdata):
        if is_rim_file(self._filepath.name):
            c = RIM()
        elif is_any_erf_type_file(self._filepath.name):
            c = ERF(ERFType.from_extension(self._filepath))
        else:
            raise NotImplementedError(f"File '{self._filepath}' is not a ERF/MOD/SAV/RIM capsule.")
        for r in self.resources():
            c.set_data(r.resname(), r.restype(), r.data())
        c.set_data(resname, restype, resdata)
        (write_rim if isinstance(c, RIM) else write_erf)(c, self._filepath)
    _cap.Capsule.add = _add


# ----------------------------------------------------------------- journal

@dataclass
class Journal:
    fichier: Path
    lignes: list[str] = field(default_factory=list)
    erreurs: int = 0
    avertissements: int = 0
    rappel: object = None          # fonction(niveau, message) : affichage dans la fenetre

    def _w(self, niveau: str, msg: str):
        msg = L.traduire_journal(msg)        # interface anglaise : journal en anglais
        nv = L.NIVEAUX_EN.get(niveau, niveau) if L.LANGUE != "fr" else niveau
        ligne = f"{datetime.now():%H:%M:%S} {nv:<6} {msg}"
        self.lignes.append(ligne)
        if self.rappel:
            self.rappel(niveau, msg)
        else:
            print(ligne, flush=True)

    def info(self, msg):  self._w("INFO", msg)
    def ok(self, msg):    self._w("OK", msg)
    def warn(self, msg):  self.avertissements += 1; self._w("ATTENTION", msg)
    def err(self, msg):   self.erreurs += 1; self._w("ERREUR", msg)

    def enregistrer(self):
        # utf-8 avec BOM : accents bien lus par le Bloc-notes, Discord et les editeurs
        self.fichier.write_text("\n".join(self.lignes) + "\n", encoding="utf-8-sig")


# ----------------------------------------------------------------- installateur

class Installateur:
    def __init__(self, manifeste: Path, jeu: Path, sources: Path, choix_joueur: dict | None = None,
                 ordres: list | None = None, traduction: Path | None = None):
        self.m = json.loads(manifeste.read_text(encoding="utf-8"))
        self.jeu = jeu
        self.override = jeu / "Override"
        self.override.mkdir(exist_ok=True)
        self.sources = sources
        self.choix_joueur = choix_joueur or {}
        self.ordres = ordres
        self.exclusions = [m.lower() for m in self.m.get("exclusions_copie", {}).get("motifs", [])]
        self.log = Journal(jeu / "installateur_k1.log")
        self.installes: list[dict] = []
        self.traduction = traduction            # patch TradFR : dossier « mods » ou archive .zip (None : sources deja traduites)
        self._trad_tmp = None
        self.ignores: set = set()               # mods facultatifs decoches par le joueur
        self.options_joueur: dict = {}          # {ordre: [options]} : remplace « options » du manifeste
        self.progression = None                 # fonction(index, total, mod)
        self.arreter = False
        self.reconnus: dict | None = None       # mode telechargements : {ordre: [Correspondance]}
        # langue du jeu (en-tete de dialog.tlk) : decide des etapes propres a une langue (pack « fr »...)
        self.langue_jeu = L.langue_jeu(jeu)
        self.pack = self.m.get("pack_langue", {}).get(self.langue_jeu or "", {})
        if not self.pack.get("traduction"):
            self.traduction = None              # pas de patch de traduction pour cette langue

    # -- sources -------------------------------------------------------------
    def mode_build(self) -> bool:
        """Sources organisees comme la build de reference (dossiers numerotes, deja traduits)."""
        return any((self.sources / m["dossier_fr"]).is_dir() for m in self.m["mods"][:20])

    def analyser_telechargements(self):
        from reconnaissance import inventorier, reconnaitre
        self.log.info(f"Analyse des telechargements : {self.sources}")
        conteneurs = inventorier(self.sources)
        for c in conteneurs:
            if c.erreur:
                self.log.warn(f"   illisible : {c.chemin.name} ({c.erreur})")
        self.reconnus, inconnus = reconnaitre(self.m, conteneurs, langue=self.langue_jeu)
        for mod in sorted(self.m["mods"], key=lambda x: x.get("rang", x["ordre"])):
            corr = self.reconnus.get(mod["ordre"], [])
            for x in corr:
                note = "" if x.score >= 0.9 else f"  (version differente ? {x.trouves}/{x.attendus} fichiers)"
                if x.seulement:
                    note += f"  (dossier fourre-tout : {len(x.seulement)} fichier(s) du mod, le reste est ignore)"
                self.log.info(f"   [{mod['ordre']}] {mod['nom'].replace('**', '')} <- {x.conteneur.chemin.name}{note}")
        for c in inconnus:
            self.log.info(f"   non reconnu (ignore) : {c.chemin.name}")

    def dossier_traduction(self, mod) -> Path:
        num = str(mod["ordre"]).replace(".0", "")
        if self.traduction.suffix.lower() != ".zip":
            return self.traduction / num
        import zipfile
        if self._trad_tmp is None:
            self._trad_tmp = Path(tempfile.mkdtemp(prefix="k1trad_"))
            with zipfile.ZipFile(self.traduction) as z:
                z.extractall(self._trad_tmp)
        return self._trad_tmp / "mods" / num

    def preparer_travail(self, mod, travail: Path) -> bool:
        if self.reconnus is None:      # mode build
            src = self.sources / mod.get("dossier_build", mod["dossier_fr"])
            if not src.is_dir():
                return False
            shutil.copytree(src, travail)
            return True
        from reconnaissance import extraire, appliquer_traduction
        paquets = [p for p in mod.get("paquets", []) if pour_langue(p, self.langue_jeu)]
        noms_ok = {p["nom"] for p in paquets}
        corr = [x for x in self.reconnus.get(mod["ordre"], []) if x.paquet in noms_ok]
        manquants = [p["nom"] or "(fichier)" for p in paquets if p["nom"] not in {x.paquet for x in corr}]
        if not corr:
            return False
        if manquants:
            self.log.warn(f"   paquet(s) non trouve(s) : {', '.join(manquants)}")
        travail.mkdir(parents=True)
        for x in corr:
            extraire(x, travail)
        if self.traduction:
            n, absents = appliquer_traduction(self.dossier_traduction(mod), travail)
            if n:
                self.log.info(f"   traduction ({self.langue_jeu}) : {n} fichier(s)")
            for a in absents:
                self.log.warn(f"   fichier traduit sans equivalent dans le mod : {a}")
        return True

    # -- exclusions ----------------------------------------------------------
    def exclu(self, rel: str) -> bool:
        rel_l, nom = rel.lower(), rel.rsplit("/", 1)[-1].lower()
        for motif in self.exclusions:
            if motif.endswith("/**"):
                if f"/{motif[:-3]}/" in f"/{rel_l}":
                    return True
            elif fnmatch.fnmatch(nom, motif):
                return True
        return False

    # -- etape 2 : suppressions avant ---------------------------------------
    def suppressions_avant(self, mod, travail: Path):
        for s in mod.get("suppressions_avant", []):
            motif = s["motif"].replace("\\", "/").lower()
            touches = [p for p in travail.rglob("*") if p.is_file() and (
                chemin_rel(p, travail).lower().endswith("/" + motif) or chemin_rel(p, travail).lower() == motif
                if "/" in motif else p.name.lower() == motif)]
            for p in touches:
                p.unlink()
                self.log.info(f"   retire du mod : {chemin_rel(p, travail)}")
            if not touches:
                self.log.info(f"   (deja absent : {s['motif']})")

    # -- choix ---------------------------------------------------------------
    def variante_choisie(self, mod, choix) -> dict:
        cle = f"{mod['ordre']}.{choix['id']}"
        vid = self.choix_joueur.get(cle, choix["defaut"])
        if choix.get("suit_options") is not None:   # ex. icones du mod 187 = style de robes choisi au mod 49
            maitre = next((m for m in self.m["mods"] if m["ordre"] == choix["suit_options"]), None)
            opts = self.options_joueur.get(choix["suit_options"], maitre.get("options", []) if maitre else [])
            for o in opts:
                base = o[:-3] if o.endswith("_ng") else o
                if any(v["id"] == base for v in choix["variantes"]):
                    vid = base
                    break
        return next(v for v in choix["variantes"] if v["id"] == vid)

    def dossiers_choisis(self, mod) -> list[tuple[str, bool]]:
        vus: dict[str, str] = {}
        res = []
        for c in mod.get("choix", []):
            v = self.variante_choisie(mod, c)
            vus[c["id"]] = next(x for x in c["variantes"] if x["id"] == v["id"])
            for d in v.get("dossiers", []):
                if "{" in d:  # reference a un autre choix du meme mod (ex. {peau}/Sith Eyes)
                    for cid, var in vus.items():
                        d = d.replace("{" + cid + "}", var["dossiers"][0] if var["dossiers"] else "")
                res.append((d, v.get("recursif", False)))
            self.log.info(f"   choix « {champ(c, 'question')} » : {champ(v, 'label')}")
        return res

    def trouver_dossier(self, travail: Path, suffixe: str) -> Path | None:
        suf = suffixe.strip("/").lower()
        cand = [p for p in [travail, *travail.rglob("*")] if p.is_dir() and
                (chemin_rel(p, travail).lower() == suf or chemin_rel(p, travail).lower().endswith("/" + suf))]
        return min(cand, key=lambda p: len(p.parts)) if cand else None

    # -- etape 3a : copie ----------------------------------------------------
    def copier(self, mod, travail: Path, dossiers: list[tuple[str, bool]] | None):
        ecraser = mod.get("mode_copie") != "sans_ecraser"
        fichiers: list[Path] = []
        if dossiers:
            for d, rec in dossiers:
                base = self.trouver_dossier(travail, d)
                if base is None:
                    self.log.err(f"   dossier introuvable dans le mod : {d}")
                    continue
                it = base.rglob("*") if rec else base.iterdir()
                fichiers += sorted(p for p in it if p.is_file())
        else:
            fichiers = sorted(p for p in travail.rglob("*") if p.is_file())
            noms = {}
            for p in fichiers:
                if not self.exclu(chemin_rel(p, travail)):
                    noms.setdefault(p.name.lower(), []).append(p)
            doublons = {n: v for n, v in noms.items() if len(v) > 1}
            if doublons:
                self.log.warn(f"   {len(doublons)} fichier(s) en plusieurs versions dans le mod "
                              f"(ex. {next(iter(doublons))}) : un choix manque dans le manifeste.")
        seulement = {n.lower() for n in mod.get("seulement", [])}   # « Move only X » du guide
        stats = {"nouveau": 0, "ecrase": 0, "garde": 0}
        # « dossier_jeu » : copie ailleurs que dans Override (ex. « Movies » pour des cinematiques)
        cible = self.override
        if mod.get("dossier_jeu"):
            cible = trouver_insensible(self.jeu, mod["dossier_jeu"]) or self.jeu / mod["dossier_jeu"]
        for p in fichiers:
            if self.exclu(chemin_rel(p, travail)):
                continue
            if seulement and p.name.lower() not in seulement:
                continue
            stats[copier_dans(p, cible, ecraser)] += 1
        self.log.ok(f"   copie : {stats['nouveau']} nouveaux, {stats['ecrase']} remplaces"
                    + (f", {stats['garde']} gardes (sans ecraser)" if stats["garde"] else ""))

    # -- etape 3b : patcher --------------------------------------------------
    def patcher(self, mod, travail: Path, options: list | None = None):
        from pykotor.tslpatcher.patcher import ModInstaller
        from pykotor.tslpatcher.logger import PatchLogger
        corriger_pykotor()

        tpd = [p for p in travail.rglob("*") if p.is_dir() and p.name.lower() == "tslpatchdata"
               and "_extraction_tmp" not in p.parts
               and any(f.suffix.lower() == ".ini" for f in p.rglob("*") if f.is_file())]
        if not tpd:
            self.log.err("   aucun dossier tslpatchdata")
            return
        from reconnaissance import cle_tslpatchdata
        tpd = min(tpd, key=lambda p: cle_tslpatchdata(p.relative_to(travail).parts))
        ns_ini = trouver_insensible(tpd, "namespaces.ini")
        a_lancer: list[tuple[str, Path]] = []
        if ns_ini:
            espaces = lire_namespaces(ns_ini)
            if options is None:
                options = self.options_joueur.get(mod["ordre"], mod.get("options", []))
            voulues = [o for o in options if not o.startswith("(")]
            import assistant as _A
            interdits, _ = _A.options_interdites(mod, self.mod_installe)
            if interdits and any(o.lower() in interdits for o in voulues):
                refusees = [o for o in voulues if o.lower() in interdits]
                voulues = [o for o in voulues if o.lower() not in interdits] or \
                          [o for o in mod.get("options", []) if not o.startswith("(") and o.lower() not in interdits]
                self.log.info(f"   option(s) incompatible(s) ecartee(s) : {', '.join(refusees)} -> {', '.join(voulues)}")
            if not voulues:
                self.log.err("   options manquantes dans le manifeste")
                return
            for o in voulues:
                ns = next((n for n in espaces if o.lower() in (n.namespace_id.lower(),
                           Path(n.ini_filename).stem.lower(), n.name.lower())), None)
                if ns is None:
                    self.log.err(f"   option « {o} » introuvable dans namespaces.ini "
                                 f"(disponibles : {', '.join(n.namespace_id for n in espaces)})")
                    return
                a_lancer.append((f"{ns.namespace_id} - {ns.name}", tpd / ns.data_folderpath / ns.ini_filename))
        else:
            ini = trouver_insensible(tpd, "changes.ini")
            if ini is None:
                self.log.err("   changes.ini introuvable")
                return
            a_lancer.append(("installation unique", ini))

        self.corriger_nss(tpd)
        for libelle, ini in a_lancer:
            self.log.info(f"   patcher : {libelle}")
            self.corriger_ini(ini)
            self.retirer_installations(ini, mod)
            plog = PatchLogger()
            inst = ModInstaller(ini.parent, self.jeu, ini, plog)
            # comme HoloPatcher : la racine tslpatchdata sert de repli (nwnnsscomp.exe, scripts communs)
            import pykotor.tslpatcher.patcher as _pt
            inst.tslpatchdata_path = _pt.CaseAwarePath(tpd)
            inst.install()
            erreurs = [l.message for l in plog.errors]
            attendues = [a.lower() for a in mod.get("erreurs_attendues", [])]
            for e in erreurs:
                if any(a in e.lower() for a in attendues):
                    self.log.info(f"     erreur attendue (consigne du guide) : {e.splitlines()[0][:110]}")
                else:
                    self.log.err(f"     {e}")
            self.log.ok(f"   patcher termine ({len(plog.warnings)} avertissements du patcher)")

    def corriger_nss(self, tpd: Path):
        """Scripts .nss en Windows-1252 (ex. l'apostrophe 0x92 de nwscript.nss) : PyKotor les lit
        en UTF-8 strict. Copie de travail convertie en UTF-8 ; contenu identique."""
        n = 0
        for f in tpd.rglob("*.nss"):
            b = f.read_bytes()
            try:
                b.decode("utf-8")
            except UnicodeDecodeError:
                f.write_bytes(b.decode("cp1252", errors="replace").encode("utf-8"))
                n += 1
        if n:
            self.log.info(f"     ({n} script(s) .nss converti(s) en UTF-8 dans la copie de travail)")

    def retirer_installations(self, ini: Path, mod):
        """Champ « ne_pas_installer » du manifeste : fichiers que le patcher ne doit pas copier
        (ex. K1CP : voix anglaises remplacant les voix francaises d'origine). On retire leurs
        lignes File/Replace des sections [install_folderN] de la copie de travail de l'ini."""
        import re
        noms = {n.lower() for n in mod.get("ne_pas_installer", [])}
        if mod.get("ne_pas_installer_langue") not in (None, self.langue_jeu):
            return          # ex. K1CP : garder les voix francaises n'a de sens que sur un jeu francais
        if not noms:
            return
        txt = ini.read_bytes().decode("latin-1")
        lignes, section, garde, retires = txt.split("\n"), "", [], 0
        for l in lignes:
            m = re.match(r"\s*\[([^\]]+)\]", l)
            if m:
                section = m.group(1).strip().lower()
            else:
                m = re.match(r"\s*(?:File|Replace)\d+\s*=\s*(.+?)\s*$", l, re.I)
                if m and section.startswith("install_folder") and m.group(1).lower() in noms:
                    retires += 1
                    continue
            garde.append(l)
        if retires:
            ini.write_bytes("\n".join(garde).encode("latin-1"))
            self.log.info(f"     {retires} fichier(s) non installe(s) (voir « ne_pas_installer »)")
            note = (mod.get("modification_build") or {}).get("resume")
            if note:
                self.log.info(f"     {note}")

    def corriger_ini(self, ini: Path):
        """Tolerance TSLPatcher : 'Required=' sans 'RequiredMsg=' est accepte par TSLPatcher
        mais refuse par PyKotor. On complete la copie de travail (jamais la source)."""
        import re
        txt = ini.read_bytes().decode("latin-1")
        if re.search(r"^\s*Required\s*=", txt, re.M | re.I) and not re.search(r"^\s*RequiredMsg\s*=", txt, re.M | re.I):
            txt = re.sub(r"^(\s*Required\s*=[^\r\n]*)", r"\1\r\nRequiredMsg=Un fichier requis par ce mod est absent.", txt, count=1, flags=re.M | re.I)
            ini.write_bytes(txt.encode("latin-1"))
            self.log.info("     (RequiredMsg ajoute a la copie de travail de l'ini)")
        elif re.search(r"^\s*RequiredMsg\s*=", txt, re.M | re.I) and not re.search(r"^\s*Required\s*=", txt, re.M | re.I):
            txt = re.sub(r"^\s*RequiredMsg\s*=[^\r\n]*\r?\n?", "", txt, flags=re.M | re.I)
            ini.write_bytes(txt.encode("latin-1"))
            self.log.info("     (RequiredMsg orphelin retire de la copie de travail de l'ini)")
        # Cle en double dans une liste (ex. mod 112 : deux 'File5=' dans [GFFList]) : TSLPatcher
        # garde la premiere, PyKotor la derniere -> une modification perdue dans les deux cas.
        # On renumerote le doublon pour appliquer les deux, comme l'auteur l'a prevu.
        txt = ini.read_bytes().decode("latin-1")
        lignes = txt.split("\n")
        section, vues, change = "", set(), False
        for i, l in enumerate(lignes):
            m = re.match(r"\s*\[([^\]]+)\]", l)
            if m:
                section, vues = m.group(1).strip().lower(), set(); continue
            if section not in ("gfflist", "2dalist", "compilelist", "ssflist"):
                continue
            m = re.match(r"(\s*)(File|Replace)(\d+)(\s*=.*)", l, re.I)
            if not m:
                continue
            cle = (m.group(2) + m.group(3)).lower()
            if cle in vues:
                n = 0
                while f"{m.group(2).lower()}{n}" in vues or re.search(rf"^\s*{m.group(2)}{n}\s*=", txt, re.M | re.I):
                    n += 1
                lignes[i] = f"{m.group(1)}{m.group(2)}{n}{m.group(4)}"
                cle = f"{m.group(2).lower()}{n}"; change = True
                self.log.info(f"     (cle en double dans [{section}] renumerotee : {m.group(2)}{m.group(3)} -> {m.group(2)}{n})")
            vues.add(cle)
        if change:
            ini.write_bytes("\n".join(lignes).encode("latin-1"))

    # -- etape 4 : retouches -------------------------------------------------
    def retouches(self, mod):
        for r in mod.get("retouches_apres", []):
            if not pour_langue(r, self.langue_jeu):
                continue
            op = r["op"]
            if op == "supprimer":
                for f in r["fichiers"]:
                    p = trouver_insensible(self.override, f)
                    if p:
                        p.unlink(); self.log.info(f"   supprime d'Override : {f}")
                    else:
                        self.log.info(f"   (absent d'Override : {f})")
            elif op == "renommer":
                p = trouver_insensible(self.override, r["de"])
                if p is None:
                    self.log.err(f"   a renommer mais absent : {r['de']}"); continue
                cible = trouver_insensible(self.override, r["vers"])
                if cible and cible != p:
                    cible.unlink()
                p.rename(self.override / r["vers"]); self.log.info(f"   renomme {r['de']} -> {r['vers']}")
            elif op == "copier":
                p = trouver_insensible(self.override, r["de"])
                if p is None:
                    self.log.err(f"   a copier mais absent : {r['de']}"); continue
                cible = trouver_insensible(self.override, r["vers"])
                if cible:
                    cible.unlink()
                shutil.copy2(p, self.override / r["vers"]); self.log.info(f"   copie {r['de']} -> {r['vers']}")
            elif op == "copier_jeu":
                # copie d'un fichier du jeu vers un autre nom (chemins relatifs au dossier du jeu,
                # ex. remettre une voix francaise d'origine sous le nom qu'utilise un mod)
                def resoudre(rel):
                    d = self.jeu
                    for seg in rel.replace("\\", "/").split("/"):
                        q = trouver_insensible(d, seg)
                        if q is None:
                            return None, d / seg
                        d = q
                    return d, d
                src, _ = resoudre(r["de"])
                if src is None or not src.is_file():
                    self.log.err(f"   a copier mais absent du jeu : {r['de']}"); continue
                dst, chemin = resoudre(r["vers"])
                if dst is None:
                    parent, _ = resoudre(str(Path(r["vers"].replace("\\", "/")).parent))
                    chemin = (parent or self.jeu / Path(r["vers"].replace("\\", "/")).parent) / Path(r["vers"].replace("\\", "/")).name
                    chemin.parent.mkdir(parents=True, exist_ok=True)
                else:
                    dst.unlink()
                shutil.copy2(src, chemin); self.log.info(f"   copie (jeu) {r['de']} -> {r['vers']}")
            elif op == "supprimer_tpc_doublons":
                noms = {p.stem.lower() for p in self.override.iterdir() if p.suffix.lower() in (".tga", ".dds")}
                n = 0
                for p in list(self.override.iterdir()):
                    if p.suffix.lower() == ".tpc" and p.stem.lower() in noms:
                        p.unlink(); n += 1
                self.log.info(f"   {n} fichier(s) .tpc en double supprime(s)")
            elif op == "copier_complement":
                self.log.warn(f"   complement a telecharger : {r['lien']} ({r.get('note', '')})")
            else:
                self.log.err(f"   operation inconnue : {op}")

    # -- un mod --------------------------------------------------------------
    def mod_installe(self, ordre) -> bool:
        """Le mod « ordre » a-t-il ete installe ? Hors installation partielle (« ordres ») :
        un mod qui n'en fait pas partie est suppose deja installe."""
        if ordre in self.ignores:
            return False
        if self.ordres is not None and ordre not in self.ordres:
            return True
        return any(x["ordre"] == ordre for x in self.installes)

    def installer_mod(self, mod):
        titre = f"[{mod['ordre']}] {champ(mod, 'nom').replace('**', '')} - par {L.auteur(mod, self.langue_jeu)}"
        if mod["action"] != "installer":
            self.log.info(f"{titre} : saute ({champ(mod, 'raison_saut') or mod['action']})")
            return
        if not pour_langue(mod, self.langue_jeu):
            raison = champ(mod, "raison_autre_langue") or T('version {v0} uniquement', '{v0} version only', v0=L.nom_langue(mod['langue']))
            self.log.info(f"{titre} : autre langue ({raison})")
            return
        if mod["ordre"] in self.ignores:
            self.log.info(f"{titre} : ecarte par le joueur (mod facultatif)")
            return
        # « maitres » : mods dont celui-ci depend (« Masters » du guide, ex. 119 Grenades and Mines HD -> 27)
        absent = next((o for o in mod.get("maitres", []) if not self.mod_installe(o)), None)
        if absent is not None:
            self.log.info(f"{titre} : saute (depend du mod {absent}, non installe)")
            return
        # « exclut » : alternative a un autre mod (ex. cinematiques de Pops / cinematiques francaises)
        deja = [o for o in mod.get("exclut", []) if any(x["ordre"] == o for x in self.installes)]
        if deja:
            self.log.info(f"{titre} : remplace par le mod {deja[0]} deja installe")
            return
        self.log.info(titre)
        if mod["type"] == "script":      # ex. 176 : remplace par une operation interne, rien a extraire
            self.retouches(mod)
            self.installes.append(mod)
            return
        with tempfile.TemporaryDirectory(prefix="k1mod_") as tmp:
            travail = Path(tmp) / "mod"
            if not self.preparer_travail(mod, travail):
                if self.reconnus is not None or mod.get("facultatif"):
                    # telechargements : le joueur a accepte de s'en passer ; mod facultatif absent de la bibliotheque
                    self.log.info("   non telecharge : ignore")
                    return
                self.log.err("   mod introuvable dans les sources : a telecharger (voir liens ci-dessus)")
                for lien in mod.get("liens", []):
                    self.log.info(f"     {lien}")
                return
            self.suppressions_avant(mod, travail)
            dossiers = self.dossiers_choisis(mod) if mod.get("choix") else None
            if mod.get("etapes"):
                self.executer_etapes(mod, travail)
                if dossiers:
                    self.copier(mod, travail, dossiers)
            elif mod["type"] == "patcher":
                self.patcher(mod, travail)
                if dossiers:
                    self.copier(mod, travail, dossiers)
            elif mod["type"] == "copie":
                self.copier(mod, travail, dossiers)
            else:
                self.log.warn(f"   type « {mod['type']} » : etape manuelle")
        self.retouches(mod)
        self.installes.append(mod)

    def executer_etapes(self, mod, travail: Path):
        """Mods en plusieurs paquets (« et Patch », correctifs de compatibilite...) :
        chaque etape vise un paquet, dans l'ordre du guide."""
        for e in mod["etapes"]:
            if not pour_langue(e, self.langue_jeu):
                continue
            if e.get("si_mod") is not None and not self.mod_installe(e["si_mod"]):
                # correctif de compatibilite pour un mod facultatif que le joueur n'a pas installe
                self.log.info(f"   etape sautee (mod {e['si_mod']} non installe) : {champ(e, 'libelle') or e.get('paquet', '')}")
                continue
            base = travail / e["paquet"] if e.get("paquet") else travail
            base = base if base.is_dir() else next((p for p in travail.iterdir() if p.is_dir()
                                                     and p.name.lower() == e.get("paquet", "").lower()), None)
            if base is None and e["action"] == "fusionner" and self.reconnus is None:
                continue        # mode build : deja fusionne dans le dossier du mod
            if base is None:
                self.log.warn(f"   paquet absent : {e['paquet']}" + (f" - a telecharger : {e['lien']}" if e.get("lien") else ""))
                continue
            self.log.info(f"   etape : {champ(e, 'libelle') or e['paquet']}")
            if e["action"] == "fusionner":
                # fichiers a deposer dans un autre paquet avant son installation (ex. patch francais du K1CP)
                cible = travail / e["cible"]
                n = 0
                for f in sorted(base.rglob("*")):
                    if f.is_file():
                        dest = cible / f.relative_to(base)
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(f, dest)
                        n += 1
                self.log.info(f"   {n} fichier(s) ajoute(s) dans {e['cible']}")
            elif e["action"] == "patcher":
                self.patcher(mod, base, e.get("options"))
            else:
                dossiers = [(d, e.get("recursif", True)) for d in e.get("dossiers", [])] or None
                if dossiers:
                    dossiers = [(chemin_rel(base, travail) + "/" + d if d else chemin_rel(base, travail), r) for d, r in dossiers]
                self.copier(mod, base if not dossiers else travail, dossiers)

    # -- tout ----------------------------------------------------------------
    def lancer(self):
        self.log.info(f"Installateur KOTOR 1 - guide Neocities du {champ(self.m, 'version_guide')}")
        self.log.info(f"Langue du jeu : {L.nom_langue(self.langue_jeu)}")
        from reconnaissance import trouver_7z
        self.log.info(f"7-Zip : {trouver_7z() or 'introuvable (les archives .rar ne peuvent pas etre lues)'}")
        if self.pack.get("traduction") and self.reconnus is not None:
            if self.traduction:
                self.log.info(f"Patch de traduction : {Path(self.traduction).name}")
            else:
                self.log.warn("Patch de traduction introuvable : les mods resteront en anglais.")
        if not self.mode_build() and self.reconnus is None:
            self.analyser_telechargements()
        mods = sorted(self.m["mods"], key=lambda x: x.get("rang", x["ordre"]))   # « rang » : position d'installation quand le guide a deplace un mod
        if self.ordres is not None:
            mods = [x for x in mods if x["ordre"] in self.ordres]
        a_faire = [x for x in mods if x["action"] == "installer"]
        for mod in mods:
            if self.arreter:
                self.log.warn("Installation interrompue par le joueur.")
                break
            if self.progression and mod in a_faire:
                self.progression(a_faire.index(mod), len(a_faire), mod)
            try:
                self.installer_mod(mod)
            except Exception as e:  # un mod en echec n'arrete pas les suivants
                import traceback
                self.log.err(f"   echec : {type(e).__name__}: {e}")
                for ligne in traceback.format_exc().strip().splitlines()[-8:]:
                    self.log.info(f"     | {ligne}")
        if not self.arreter and self.ordres is None:
            # etapes propres a la langue du jeu (pack « fr » : textes de la VF d'origine)
            if self.pack.get("apostrophes_tlk"):
                self.apostrophes_tlk()   # d'abord : les corrections sont ecrites avec l'apostrophe droite
            if self.pack.get("coquilles_tlk"):
                self.coquilles_tlk()
            if self.pack.get("retouches_dlg"):
                self.retouches_dlg()
        self.ecrire_credits()
        self.log.info(f"Termine : {len(self.installes)} mod(s), {self.log.erreurs} erreur(s), "
                      f"{self.log.avertissements} avertissement(s).")
        self.log.enregistrer()

    def coquilles_tlk(self):
        """Etape finale : coquilles du dialog.tlk francais d'origine (manifeste, « coquilles_tlk »).
        Chaque correction ne s'applique que si l'entree contient bien le texte fautif attendu.
        Sauvegarde dialog.tlk.avant_coquilles."""
        import struct
        corrections = self.m.get("coquilles_tlk") or []
        tlk = self.jeu / "dialog.tlk"
        if not corrections or not tlk.is_file():
            return
        d = tlk.read_bytes()
        if d[:8] != b"TLK V3.0":
            self.log.warn("dialog.tlk : format inattendu, coquilles non corrigees")
            return
        n_ent, debut = struct.unpack("<II", d[12:20])
        textes = []
        for i in range(n_ent):
            o, l = struct.unpack_from("<II", d, 20 + i * 40 + 28)
            textes.append(d[debut + o:debut + o + l])
        import re
        def motif(s):  # le texte fautif doit etre un mot entier (« des course » ne touche pas « des courses »)
            return re.compile(("(?<!\\w)" if s[0].isalnum() else "") + re.escape(s) + ("(?!\\w)" if s[-1].isalnum() else ""))
        faites = deja = 0
        for c in corrections:
            i = c["strref"]
            t = textes[i].decode("cp1252") if i < n_ent else ""
            nouveau, n = motif(c["avant"]).subn(lambda _m: c["apres"], t)
            if n:
                textes[i] = nouveau.encode("cp1252")
                faites += 1
            elif motif(c["apres"]).search(t):
                deja += 1
            else:
                self.log.info(f"   coquille {i} ({c['avant']}) absente : texte different de celui attendu")
        if deja:
            self.log.info(f"   {deja} coquille(s) deja corrigee(s)")
        if not faites:
            return
        sauvegarde = self.jeu / "dialog.tlk.avant_coquilles"
        if not sauvegarde.exists():
            shutil.copy2(tlk, sauvegarde)
        table = bytearray(d[:debut])
        donnees, pos = bytearray(), 0
        for i, t in enumerate(textes):
            struct.pack_into("<II", table, 20 + i * 40 + 28, pos if t else 0, len(t))
            donnees += t
            pos += len(t)
        tlk.write_bytes(bytes(table) + bytes(donnees))
        self.log.ok(f"Etape finale : {faites} coquille(s) du jeu d'origine corrigee(s) dans dialog.tlk")

    def retouches_dlg(self):
        """Etape finale : bugs de dialogues du jeu d'origine (manifeste, « retouches_dlg »).
        Change la ligne de texte (strref) d'une replique : 4 octets remplaces en place, dans le module
        et/ou dans Override, sans toucher au reste du fichier (modifs du K1CP et des autres mods conservees).
        Ne s'applique que si la replique pointe bien sur la ligne attendue."""
        import struct
        for r in self.m.get("retouches_dlg") or []:
            if not pour_langue(r, self.langue_jeu):
                continue
            cibles = []
            p = trouver_insensible(self.override, r["dlg"] + ".dlg")
            if p:
                cibles.append((p, None))
            dmod = trouver_insensible(self.jeu, "modules")
            m = trouver_insensible(dmod, r["module"]) if dmod and r.get("module") else None
            if m:
                cibles.append((m, r["dlg"]))
            if not cibles:
                self.log.info(f"   dialogue {r['dlg']} introuvable : retouche ignoree"); continue
            for fichier, resref in cibles:
                b = bytearray(fichier.read_bytes())
                base = 0
                if resref:      # ressource dans un module ERF/MOD
                    ec, ok, orr = (struct.unpack_from("<I", b, k)[0] for k in (16, 24, 28))
                    base = None
                    for i in range(ec):
                        nom = bytes(b[ok + i * 24:ok + i * 24 + 16]).rstrip(b"\0").decode("latin1").lower()
                        if nom == resref.lower() and struct.unpack_from("<H", b, ok + i * 24 + 20)[0] == 2029:
                            base = struct.unpack_from("<I", b, orr + i * 8)[0]; break
                    if base is None:
                        self.log.info(f"   {r['dlg']} absent de {fichier.name}"); continue
                so, sc, fo, fc, lo, lc, fdo, fds, fio, fis, lio, lis = struct.unpack_from("<12I", b, base + 8)
                lab = lambda j: bytes(b[base + lo + j * 16:base + lo + j * 16 + 16]).rstrip(b"\0").decode("latin1")
                def champs(s):
                    t, d, c = struct.unpack_from("<III", b, base + so + s * 12)
                    idx = [d] if c == 1 else list(struct.unpack_from(f"<{c}I", b, base + fio + d))
                    return {lab(struct.unpack_from("<III", b, base + fo + j * 12)[1]): struct.unpack_from("<III", b, base + fo + j * 12)
                            for j in idx}
                liste = champs(0).get("EntryList")
                n = struct.unpack_from("<I", b, base + lio + liste[2])[0]
                s = struct.unpack_from(f"<{n}I", b, base + lio + liste[2] + 4)[r["entree"]]
                t, _, d = champs(s)["Text"]
                pos = base + fdo + d + 4
                actuel = struct.unpack_from("<i", b, pos)[0]
                if t != 12 or actuel not in (r["avant"], r["apres"]):
                    self.log.info(f"   {r['dlg']} ({fichier.name}) : replique {r['entree']} differente de celle attendue, non retouchee")
                elif actuel == r["apres"]:
                    self.log.info(f"   {r['dlg']} ({fichier.name}) : deja corrige")
                else:
                    struct.pack_into("<i", b, pos, r["apres"])
                    fichier.write_bytes(bytes(b))
                    self.log.ok(f"Etape finale : {r['dlg']} ({fichier.name}) - {r['note']}")

    def apostrophes_tlk(self):
        """Etape finale : apostrophes courbes du dialog.tlk (VF) remplacees par l'apostrophe droite,
        que les polices du jeu affichent toujours. Sauvegarde dialog.tlk.avant_apostrophes."""
        import struct
        tlk = self.jeu / "dialog.tlk"
        if not tlk.is_file():
            return
        d = bytearray(tlk.read_bytes())
        if d[:8] != b"TLK V3.0":
            self.log.warn("dialog.tlk : format inattendu, apostrophes non traitees")
            return
        n_ent, debut = struct.unpack("<II", d[12:20])
        zone = d[debut:]
        avant = zone.count(b"\x92") + zone.count(b"\x91")
        if not avant:
            return
        sauvegarde = self.jeu / "dialog.tlk.avant_apostrophes"
        if not sauvegarde.exists():
            shutil.copy2(tlk, sauvegarde)
        d[debut:] = zone.replace(b"\x92", b"'").replace(b"\x91", b"'")   # meme longueur : table inchangee
        tlk.write_bytes(bytes(d))
        self.log.ok(f"Etape finale : {avant} apostrophe(s) courbe(s) remplacee(s) dans dialog.tlk")

    def ecrire_credits(self):
        l = [T("Credits - build KOTOR 1 (guide Neocities, traduction francaise)",
               "Credits - KOTOR 1 build (Neocities guide)"), "",
             T("Mods installes, dans l'ordre :", "Installed mods, in order:"), ""]
        for x in self.installes:
            l.append(f"  {x['ordre']:>5}  {champ(x, 'nom').replace('**', '')} - {L.auteur(x, self.langue_jeu)}")
            for lien in x.get("liens", []):
                l.append(f"         {lien}")
        l += ["", T("Outils : HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0) ; TSLPatcher (stoffe, Fair Strides) ;",
                    "Tools: HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0); TSLPatcher (stoffe, Fair Strides);"),
              T("KMRP (RaymanGT, GPL-3.0) ; guide Neocities (KOTOR Community Portal).",
                "KMRP (RaymanGT, GPL-3.0); Neocities guide (KOTOR Community Portal)."),
              T("Installateur : Alcias01200, avec l'aide de Claude (IA d'Anthropic).",
                "Installer: Alcias01200, with the help of Claude (Anthropic AI).")]
        # relecteurs benevoles des traductions de l'interface (manifeste : "relecteurs": {"de": "Nom", ...})
        relus = [f"{L.nom_langue(lg)} : {nom}" if L.LANGUE == "fr" else f"{L.nom_langue(lg)}: {nom}"
                 for lg, nom in self.m.get("relecteurs", {}).items() if nom]
        if relus:
            l.append(T("Traductions de l'interface relues par : ", "Interface translations reviewed by: ") + (" ; " if L.LANGUE == "fr" else "; ").join(relus))
        # pack de traduction des mods (autre que le francais, dont les auteurs sont credites mod par mod)
        if self.traduction and champ(self.pack, "credit"):
            l.append(champ(self.pack, "credit"))
        l += [
              "", T("Tout auteur peut demander le retrait de son mod de cet installateur.",
                    "Any author can ask for their mod to be removed from this installer.")]
        (self.jeu / "Credits.txt").write_text("\n".join(l) + "\n", encoding="utf-8-sig")


if __name__ == "__main__":
    import os
    if sys.stdout is None:          # .exe sans console
        sys.stdout = sys.stderr = open(os.devnull, "w", encoding="utf-8")
    try:
        import pykotor  # noqa: F401  (indispensable pour les mods a installateur)
    except ImportError:
        if os.environ.get("K1_TEST_SANS_PYKOTOR"):   # tests de copie uniquement
            pass
        else:
          msg = ("PyKotor est introuvable : lancez Installateur_K1.exe (dossier Installateur_K1), pas ce script.\n"
                 "PyKotor is missing: run Installateur_K1.exe (Installateur_K1 folder), not this script.")
          try:
              import tkinter as _tk
              from tkinter import messagebox as _mb
              _r = _tk.Tk(); _r.withdraw(); _mb.showerror("KOTOR 1", msg)
          except Exception:
              print(msg)
          sys.exit(1)
    if len(sys.argv) == 1:
        import gui_k1
        gui_k1.main()
        sys.exit(0)
    import argparse
    a = argparse.ArgumentParser()
    a.add_argument("manifeste"); a.add_argument("jeu"); a.add_argument("sources")
    a.add_argument("--mods", help="ordres a installer, ex. 4,39,133")
    a.add_argument("--choix", help="fichier JSON des choix du joueur")
    a.add_argument("--traduction", help="dossier « mods » du patch de traduction francaise")
    o = a.parse_args()
    ordres = [float(x) if "." in x else int(x) for x in o.mods.split(",")] if o.mods else None
    choix = json.loads(Path(o.choix).read_text(encoding="utf-8")) if o.choix else None
    trad = Path(o.traduction) if o.traduction else None
    Installateur(Path(o.manifeste), Path(o.jeu), Path(o.sources), choix, ordres, trad).lancer()
    sys.exit(1 if False else 0)
