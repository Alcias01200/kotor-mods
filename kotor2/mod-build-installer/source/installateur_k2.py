"""Installateur KOTOR 2 - build Neocities multilingue (adapte de l'installateur KOTOR 1 v1.3).

Lit manifeste_k2.json et installe chaque mod dans l'ordre :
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
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import jeu_k2 as J
import langue as L
from langue import T, champ, pour_langue


# ----------------------------------------------------------------- utilitaires

def _lower_index(dossier: Path) -> dict[str, Path]:
    return {p.name.lower(): p for p in dossier.iterdir()} if dossier.is_dir() else {}


def copier_dans(src: Path, dossier: Path, ecraser: bool = True, index: dict | None = None) -> str:
    """Copie un fichier dans un dossier en ignorant la casse (comme Windows).
    « index » : {nom en minuscules: chemin} du dossier, tenu a jour ici (evite de relire le
    dossier a chaque fichier). Renvoie 'nouveau', 'ecrase' ou 'garde'."""
    dossier.mkdir(parents=True, exist_ok=True)
    cle = src.name.lower()
    if index is None:
        existant = next((p for p in dossier.iterdir() if p.name.lower() == cle), None)
    else:
        existant = index.get(cle)
    if existant is not None:
        if not ecraser:
            return "garde"
        existant.unlink()
        shutil.copy2(src, dossier / src.name)
        if index is not None:
            index[cle] = dossier / src.name
        return "ecrase"
    shutil.copy2(src, dossier / src.name)
    if index is not None:
        index[cle] = dossier / src.name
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
    from pykotor.resource.formats.ncs import compilers as _comp
    _orig = _comp.ExternalNCSCompiler.compile_script
    if not getattr(_orig, "_k2", False):
        def compile_script(self, source_file, output_file, game, timeout=5, *, debug=False):
            derniere = None
            for _essai in range(3):
                try:
                    return _orig(self, source_file, output_file, game, max(timeout, 60), debug=debug)
                except RuntimeError as e:
                    derniere = e
            raise derniere
        compile_script._k2 = True
        _comp.ExternalNCSCompiler.compile_script = compile_script
    # v1.0.4 : un mod sans nwnnsscomp.exe (119 For Mandalore) est compile par le compilateur integre de
    # PyKotor 2.3.x, qui empile les arguments des fonctions du moteur dans l'ordre d'ecriture. Le jeu les
    # attend dans l'ordre inverse (le premier au sommet) : le script ne faisait rien (comlink de Mandalore
    # jamais donne, constate le 18/12). On compile donc les arguments du dernier au premier.
    from pykotor.common.script import DataType
    from pykotor.resource.formats.ncs.compiler import classes as _ncsc
    from pykotor.resource.formats.ncs.ncs_data import NCSInstruction, NCSInstructionType
    _appel = _ncsc.EngineCallExpression
    if not getattr(_appel.compile, "_k2", False):
        def compile_appel(self, ncs, root, block):
            params, args = self._function.params, list(self._args)
            if len(args) > len(params):
                raise _ncsc.CompileError(f"Trop d'arguments pour {self._function.name}")
            for p in params[len(args):]:                      # arguments facultatifs non ecrits
                if p.default is None:
                    raise _ncsc.CompileError(f"Argument manquant pour {self._function.name} : {p.name}")
                cst = next((c for c in root.constants if c.name == p.default), None)
                val = p.default if cst is None else cst.value
                if p.datatype == DataType.INT:
                    args.append(_ncsc.IntExpression(int(val)))
                elif p.datatype == DataType.FLOAT:
                    args.append(_ncsc.FloatExpression(float(val)))
                elif p.datatype == DataType.STRING:
                    args.append(_ncsc.StringExpression(str(val)))
                elif p.datatype == DataType.OBJECT:
                    args.append(_ncsc.ObjectExpression(int(val)))
                elif p.datatype == DataType.VECTOR:
                    args.append(_ncsc.VectorExpression(*(_ncsc.FloatExpression(v) for v in (val.x, val.y, val.z))))
                else:
                    raise _ncsc.CompileError(f"Argument facultatif non gere : {self._function.name}.{p.name}")
            pile = 0
            for p, arg in reversed(list(zip(params, args))):
                if p.datatype == DataType.ACTION:
                    suite = NCSInstruction()
                    ncs.add(NCSInstructionType.STORE_STATE, args=[-root.scope_size(), block.full_scope_size(root)])
                    ncs.add(NCSInstructionType.JMP, jump=suite)
                    arg.compile(ncs, root, block)
                    ncs.add(NCSInstructionType.RETN)
                    ncs.instructions.append(suite)
                    continue
                avant = block.temp_stack
                ajout = arg.compile(ncs, root, block)
                if block.temp_stack == avant:
                    block.temp_stack += ajout.size(root)
                pile += ajout.size(root)
                if ajout != _ncsc.DynamicDataType(p.datatype):
                    raise _ncsc.CompileError(f"Type inattendu pour {self._function.name}.{p.name}")
            ncs.instructions.append(NCSInstruction(NCSInstructionType.ACTION, [self._routine_id, len(args)]))
            block.temp_stack -= pile
            retour = _ncsc.DynamicDataType(self._function.returntype)
            if retour != _ncsc.DynamicDataType.VOID:
                block.temp_stack += retour.size(root)
            return retour
        compile_appel._k2 = True
        _appel.compile = compile_appel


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
        self.log = Journal(jeu / J.PROFIL["journal"])
        self.installes: list[dict] = []
        self.traduction = traduction            # patch TradFR : dossier « mods » ou archive .zip (None : sources deja traduites)
        self._trad_tmp = None
        self.ignores: set = set()               # mods facultatifs decoches par le joueur
        self.options_joueur: dict = {}          # {ordre: [options]} : remplace « options » du manifeste
        self.progression = None                 # fonction(index, total, mod)
        self.arreter = False
        self.demander = None                    # fenetre : fonction(question) -> True/False
        self.lanceur = None                     # fenetre : fonction(mod, exe, parametres, consigne) -> probleme ou None
        self.format_ecran = J.format_ecran()    # « 4:3 » ou « 16:9 » : options « selon_ecran » (Expanded Ending)
        self.reconnus: dict | None = None       # mode telechargements : {ordre: [Correspondance]}
        # langue du jeu (en-tete de dialog.tlk) : decide des etapes propres a une langue (pack « fr »...)
        self.langue_jeu = L.langue_jeu(jeu)
        self.langues_mod: dict = {}             # {ordre: code} : version d'une autre langue confirmee par le joueur
        self.pack = self.m.get("pack_langue", {}).get(self.langue_jeu or "", {})
        if not self.pack.get("traduction"):
            self.traduction = None              # pas de patch de traduction pour cette langue

    # -- sources -------------------------------------------------------------
    def mode_build(self) -> bool:
        """Sources organisees comme la build de reference (dossiers numerotes, deja traduits)."""
        return any(m["dossier_fr"] and (self.sources / m["dossier_fr"]).is_dir() for m in self.m["mods"][:20])

    def analyser_telechargements(self):
        from reconnaissance import inventorier, reconnaitre
        self.log.info(f"Analyse des telechargements : {self.sources}")
        conteneurs = inventorier(self.sources)
        for c in conteneurs:
            if c.erreur:
                self.log.warn(f"   illisible : {c.chemin.name} ({c.erreur})")
        self.reconnus, inconnus = reconnaitre(self.m, conteneurs, langue=self.langue_jeu)
        for mod in sorted(self.m["mods"], key=lambda x: x["ordre"]):
            corr = self.reconnus.get(mod["ordre"], [])
            for x in corr:
                note = "" if x.score >= 0.9 else f"  (version differente ? {x.trouves}/{x.attendus} fichiers)"
                if x.seulement:
                    note += f"  (dossier fourre-tout : {len(x.seulement)} fichier(s) du mod, le reste est ignore)"
                self.log.info(f"   [{mod['ordre']}] {mod['nom'].replace('**', '')} <- {x.conteneur.chemin.name}{note}")
        for c in inconnus:
            self.log.info(f"   non reconnu (ignore) : {c.chemin.name}")

    def dossier_traduction(self, mod) -> Path:
        """Dossier du patch pour ce mod : mods/<numero du dossier de la build>, retrouve par le nom
        du dossier (Correspondance_dossiers.txt du patch), a defaut par le numero en tete de ce nom."""
        if self.traduction.suffix.lower() != ".zip":
            mods = self.traduction
        else:
            import zipfile
            if self._trad_tmp is None:
                self._trad_tmp = Path(tempfile.mkdtemp(prefix="k2trad_"))
                with zipfile.ZipFile(self.traduction) as z:
                    z.extractall(self._trad_tmp)
            mods = self._trad_tmp / "mods"
        if getattr(self, "_corr_trad", None) is None:
            self._corr_trad = {}
            f = mods.parent / "Correspondance_dossiers.txt"
            if f.is_file():
                for ligne in f.read_text(encoding="cp1252", errors="replace").splitlines():
                    m = re.match(r"^(\S+)\s+(\S.*)$", ligne)
                    if m and not ligne.startswith(" "):
                        self._corr_trad[m.group(2).strip().lower()] = m.group(1)
        d = (mod.get("dossier_fr") or "").strip()
        num = self._corr_trad.get(d.lower())
        if num is None and not self._corr_trad:
            m = re.match(r"[\d.]+", d)
            num = m.group(0).rstrip(".") if m else None
        return mods / num if num else mods / "__aucun__"

    def a_traduction(self, mod) -> bool:
        return bool(self.traduction) and (self.dossier_traduction(mod).is_dir() or bool(self.trad_zips(mod)))

    def trad_zips(self, mod) -> list:
        """Archives traduites rangees a la racine du patch (mod 13 : RTI_TSLRCM_Patch_FR.zip) :
        [{"zip": nom dans le patch, "dans": sous-dossier du mod ou les extraire}] pour la langue du jeu."""
        return (mod.get("trad_zips") or {}).get(self.langue_jeu or "", [])

    def langue_du_mod(self, mod) -> str | None:
        """Langue de la version a installer : celle du jeu, sauf si le joueur en a confirme une autre (crawl)."""
        return self.langues_mod.get(mod["ordre"], self.langue_jeu)

    def preparer_travail(self, mod, travail: Path) -> bool:
        if self.reconnus is None:      # mode build
            src = self.sources / mod.get("dossier_build", mod["dossier_fr"])
            if not src.is_dir():
                return False
            shutil.copytree(src, travail)
            if self.a_traduction(mod):
                self.appliquer_trad(mod, travail)
            return True
        from reconnaissance import extraire, appliquer_traduction
        paquets = [p for p in mod.get("paquets", []) if pour_langue(p, self.langue_du_mod(mod))]
        noms_ok = {p["nom"] for p in paquets}
        corr = [x for x in self.reconnus.get(mod["ordre"], []) if x.paquet in noms_ok]
        # paquets des variantes non choisies (ex. tete de Visas standard quand « Hi poly » est choisie) :
        # le joueur n'a pas a les telecharger, on ne les signale pas
        hors_choix = set()
        for c in mod.get("choix", []):
            if c.get("multiple"):
                continue
            pris = self.variante_choisie(mod, c)
            for v in c["variantes"]:
                if v["id"] == pris["id"]:
                    continue
                for p in paquets:
                    if any("{" not in d and (d == p["nom"] or d.startswith(p["nom"] + "/")) for d in v.get("dossiers", [])) \
                            and not any(d == p["nom"] or d.startswith(p["nom"] + "/") for d in pris.get("dossiers", [])):
                        hors_choix.add(p["nom"])
        manquants = [p["nom"] or "(fichier)" for p in paquets
                     if p["nom"] not in {x.paquet for x in corr} and p["nom"] not in hors_choix]
        if not corr:
            return False
        if manquants:
            self.log.warn(f"   paquet(s) non trouve(s) : {', '.join(manquants)}")
        travail.mkdir(parents=True)
        for x in corr:
            extraire(x, travail)
        if self.traduction:
            self.appliquer_trad(mod, travail)
        return True

    def appliquer_trad(self, mod, travail: Path):
        from reconnaissance import appliquer_traduction
        n, absents = 0, []
        if self.dossier_traduction(mod).is_dir():
            n, absents = appliquer_traduction(self.dossier_traduction(mod), travail)
        racine = self.dossier_traduction(mod).parent.parent      # dossier du patch (au-dessus de « mods »)
        for tz in self.trad_zips(mod):
            import zipfile
            arch = racine / tz["zip"]
            if not arch.is_file():
                self.log.warn(f"   archive traduite absente du patch : {tz['zip']}")
                continue
            cible = travail / tz.get("dans", "")
            with zipfile.ZipFile(arch) as z:
                for e in z.namelist():
                    if e.endswith("/"):
                        continue
                    d = cible / e
                    d.parent.mkdir(parents=True, exist_ok=True)
                    d.write_bytes(z.read(e))
                    n += 1
        if n:
            self.log.info(f"   traduction ({self.langue_jeu}) : {n} fichier(s)")
        for a in absents:
            self.log.warn(f"   fichier traduit sans equivalent dans le mod : {a}")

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
                if "/" in motif else fnmatch.fnmatch(p.name.lower(), motif))]
            for p in touches:
                p.unlink()
                self.log.info(f"   retire du mod : {chemin_rel(p, travail)}")
            if not touches:
                self.log.info(f"   (deja absent : {s['motif']})")

    # -- choix ---------------------------------------------------------------
    def variante_choisie(self, mod, choix) -> dict:
        cle = f"{mod['ordre']}.{choix['id']}"
        vid = self.choix_joueur.get(cle, choix.get("defaut_langue", {}).get(self.langue_du_mod(mod) or "", choix["defaut"]))
        if choix.get("suit_choix"):
            s = choix["suit_choix"]
            maitre = next((m for m in self.m["mods"] if m["ordre"] == s["ordre"]), None)
            cm = next((c for c in (maitre or {}).get("choix", []) if c["id"] == s["choix"]), None)
            if cm:
                vid = self.choix_joueur.get(f"{s['ordre']}.{s['choix']}", cm["defaut"])
        if choix.get("suit_options") is not None:   # ex. icones du mod 187 = style de robes choisi au mod 49
            maitre = next((m for m in self.m["mods"] if m["ordre"] == choix["suit_options"]), None)
            opts = self.options_joueur.get(choix["suit_options"], maitre.get("options", []) if maitre else [])
            for o in opts:
                base = o[:-3] if o.endswith("_ng") else o
                if any(v["id"] == base for v in choix["variantes"]):
                    vid = base
                    break
        v = next(v for v in choix["variantes"] if v["id"] == vid)
        # mode public : si la variante voulue n'a pas ete telechargee mais une autre l'a ete,
        # on prend celle qui est la (sinon « dossier introuvable » a l'installation)
        if self.reconnus is not None and not choix.get("multiple"):
            vus = {x.paquet for x in self.reconnus.get(mod["ordre"], [])}
            noms = [p["nom"] for p in mod.get("paquets", []) if p.get("empreinte")]

            def requis(var):
                return {n for n in noms if any("{" not in d and (d == n or d.startswith(n + "/"))
                                                for d in var.get("dossiers", []))}
            if requis(v) and not requis(v) <= vus:
                autre = next((w for w in choix["variantes"] if requis(w) and requis(w) <= vus), None)
                if autre is not None:
                    v = autre
        return v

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
            self.log.info(f"   choix « {L.champ_journal(c, 'question')} » : {L.champ_journal(v, 'label')}")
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
            import hashlib
            doublons = {n: v for n, v in noms.items()
                        if len({hashlib.sha256(p.read_bytes()).digest() for p in v}) > 1}
            if doublons:
                self.log.warn(f"   {len(doublons)} fichier(s) en plusieurs versions dans le mod "
                              f"(ex. {next(iter(doublons))}) : un choix manque dans le manifeste.")
        seulement = {n.lower() for n in mod.get("seulement", [])}   # « Move only X » du guide
        stats = {"nouveau": 0, "ecrase": 0, "garde": 0}
        # « dossier_jeu » : copie ailleurs que dans Override (ex. « Movies » pour des cinematiques)
        cible = self.override
        if mod.get("dossier_jeu"):
            cible = trouver_insensible(self.jeu, mod["dossier_jeu"]) or self.jeu / mod["dossier_jeu"]
        cible.mkdir(parents=True, exist_ok=True)
        index = {q.name.lower(): q for q in cible.iterdir() if q.is_file()}
        # « si_deja_la » : videos d'un autre mod, posees seulement si ce mod a mis les siennes
        si_deja_la = {n.lower() for n in mod.get("si_deja_la", [])}
        laisses = []
        for p in fichiers:
            if self.exclu(chemin_rel(p, travail)):
                continue
            if p.name.lower() in si_deja_la and p.name.lower() not in index:
                laisses.append(p.name)
                continue
            if seulement and p.name.lower() not in seulement:
                continue
            if mod.get("seulement_ext") and p.suffix.lower() not in mod["seulement_ext"]:
                continue
            stats[copier_dans(p, cible, ecraser, index)] += 1
        self.log.ok(f"   copie : {stats['nouveau']} nouveaux, {stats['ecrase']} remplaces"
                    + (f", {stats['garde']} gardes (sans ecraser)" if stats["garde"] else ""))
        if laisses:
            self.log.info(f"   non copie, mod d'origine absent : {', '.join(laisses)}")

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
        voulus = [n.lower() for c in mod.get("choix", [])
                  for n in self.variante_choisie(mod, c).get("patcher_dans", [])]
        if voulus:
            tpd_v = [p for p in tpd if any(x.lower() in voulus for x in p.relative_to(travail).parts)]
            if tpd_v:
                tpd = tpd_v
            else:
                self.log.warn(f"   installateur choisi introuvable ({', '.join(voulus)}) : choix par defaut")
        tpd = min(tpd, key=lambda p: cle_tslpatchdata(p.relative_to(travail).parts))
        ns_ini = trouver_insensible(tpd, "namespaces.ini")
        a_lancer: list[tuple[str, Path]] = []
        if ns_ini:
            espaces = lire_namespaces(ns_ini)
            if options is None:
                if mod["ordre"] in self.options_joueur:     # cases cochees par le joueur : on s'y tient
                    options = list(self.options_joueur[mod["ordre"]])
                else:
                    options = (mod.get("selon_ecran", {}).get(self.format_ecran) or mod.get("options", []))
                    # options propres a la langue du jeu (ex. patch audio francais de Kreia's Fall)
                    options = list(options) + mod.get("options_langue", {}).get(self.langue_jeu or "", [])
            voulues = [o for o in options if not o.startswith("(")]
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
            # texte de chaque avertissement du patcher (HoloPatcher/PyKotor) : sans lui, on ne sait pas
            # de quoi il s'agit (fichier deja present dans Override, ressource masquee...) - ajout du 07/12
            for w in plog.warnings:
                txt = " ".join(str(getattr(w, "message", w)).split())
                self.log.info(f"     avertissement du patcher : {txt[:300]}")
                # avertissement deja examine (manifeste, « avertissements_connus ») : on dit pourquoi
                for c in mod.get("avertissements_connus", []):
                    if c.get("motif", "").lower() in txt.lower():
                        self.log.info(f"       connu : {L.champ_journal(c, 'note')}")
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
        brut = ini.read_bytes()
        if brut.startswith(b"\xef\xbb\xbf"):
            ini.write_bytes(brut[3:])
            self.log.info("     (marque UTF-8 en tete de l'ini retiree de la copie de travail)")
        # Encodage : PyKotor devine l'encodage d'un ini qui n'est pas en UTF-8 et prend souvent le
        # Windows-1252 de TSLPatcher pour du Windows-1250 (« à » lu « ŕ », puis efface a l'ecriture
        # dans le jeu : accents perdus des textes traduits, constate le 06/12). La copie de travail
        # est donc convertie en UTF-8, que PyKotor lit sans ambiguite. Contenu identique.
        brut = ini.read_bytes()
        try:
            brut.decode("utf-8")
        except UnicodeDecodeError:
            ini.write_bytes(brut.decode("cp1252", errors="replace").encode("utf-8"))
            self.log.info("     (ini Windows-1252 converti en UTF-8 dans la copie de travail)")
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

    def _resoudre_jeu(self, rel: str) -> Path | None:
        """Chemin relatif au dossier du jeu, casse ignoree (None si absent)."""
        d = self.jeu
        for seg in rel.replace("\\", "/").split("/"):
            d = trouver_insensible(d, seg)
            if d is None:
                return None
        return d

    def sauvegarder_avant(self, mod):
        """« sauvegarder_avant » : fichiers du jeu a garder avant qu'un mod les remplace (ex. le logo
        Obsidian d'origine, dont le son sera greffe dans la video de Pops). Copie unique dans
        sauvegarde_installateur\\origine (jamais ecrasee : c'est la version d'origine du jeu)."""
        for rel in mod.get("sauvegarder_avant", []):
            p = self._resoudre_jeu(rel)
            if p is None or not p.is_file():
                continue
            dest = self.jeu / "sauvegarde_installateur" / "origine" / Path(rel.replace("\\", "/"))
            if not dest.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dest)
                self.log.info(f"   original garde : {rel}")

    def greffe_son_bik(self, r):
        """Video Bink sans piste audio (ex. ObsidianEnt.bik de Pops) : greffe, image par image, des
        paquets audio de la video d'origine du joueur. Rien n'est reencode ni redistribue : flux
        video du mod et flux audio d'origine identiques (verifie le 30/11, valide en jeu par Alcias01200).
        Ne fait rien si la video a deja du son (le moddeur aurait corrige)."""
        import struct

        def lire(b):
            h = list(struct.unpack("<4sIIIIIIIIII", b[:44]))
            nf, na, p = h[2], h[10], 44
            infos = (b[p:p + 4 * na], b[p + 4 * na:p + 8 * na], b[p + 8 * na:p + 12 * na])
            p += 12 * na
            offs = struct.unpack(f"<{nf + 1}I", b[p:p + 4 * (nf + 1)])
            images = []
            for i in range(nf):
                s, e, cle = offs[i] & ~1, offs[i + 1] & ~1, offs[i] & 1
                fr, q, auds = b[s:e], 0, []
                for _ in range(na):
                    n = struct.unpack("<I", fr[q:q + 4])[0]
                    auds.append(fr[q + 4:q + 4 + n])
                    q += 4 + n
                images.append((cle, auds, fr[q:]))
            return h, infos, images

        video = self._resoudre_jeu(r["fichier"])
        origine = self.jeu / "sauvegarde_installateur" / "origine" / Path(r["fichier"].replace("\\", "/"))
        if video is None or not origine.is_file():
            self.log.info(f"   son a greffer : {r['fichier']} ou son original absent, rien a faire")
            return
        bv, bo = video.read_bytes(), origine.read_bytes()
        if bv[:3] != b"BIK" or bo[:3] != b"BIK":
            self.log.warn(f"   {r['fichier']} : format Bink inattendu, son non greffe")
            return
        hv, _, iv = lire(bv)
        if hv[10] > 0:
            self.log.info(f"   {r['fichier']} a deja une piste audio : rien a greffer")
            return
        ho, infos, io_ = lire(bo)
        na, nf = ho[10], hv[2]
        tete = 44 + 12 * na + 4 * (nf + 1)
        corps, offs, plus_grande = bytearray(), [], 0
        for i, (cle, _, vid) in enumerate(iv):
            auds = io_[i][1] if i < len(io_) else [b""] * na
            fr = b"".join(struct.pack("<I", len(a)) + a for a in auds) + vid
            offs.append((tete + len(corps)) | cle)
            corps += fr
            plus_grande = max(plus_grande, len(fr))
        offs.append(tete + len(corps))
        h = hv[:]
        h[1], h[3], h[10] = tete + len(corps) - 8, plus_grande, na
        donnees = (struct.pack("<4sIIIIIIIIII", *h) + infos[0] + infos[1] + infos[2]
                   + struct.pack(f"<{nf + 1}I", *offs) + bytes(corps))
        video.write_bytes(donnees)
        self.log.ok(f"   son d'origine greffe dans {r['fichier']} ({nf} images, {na} piste(s) audio)")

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
                if r.get("si_present") and (src is None or not src.is_file()):
                    self.log.info(f"   (absent d'Override : {Path(r['de']).name})"); continue
                if src is None or not src.is_file():
                    self.log.err(f"   a copier mais absent du jeu : {r['de']}"); continue
                dst, chemin = resoudre(r["vers"])
                if dst is None:
                    parent, _ = resoudre(str(Path(r["vers"].replace("\\", "/")).parent))
                    chemin = (parent or self.jeu / Path(r["vers"].replace("\\", "/")).parent) / Path(r["vers"].replace("\\", "/")).name
                    chemin.parent.mkdir(parents=True, exist_ok=True)
                else:
                    dst.unlink()
                shutil.copy2(src, chemin)
                if r.get("deplacer"):
                    src.unlink()
                self.log.info(f"   {'deplace' if r.get('deplacer') else 'copie'} (jeu) {r['de']} -> {r['vers']}")
            elif op == "supprimer_tpc_doublons":
                noms = {p.stem.lower() for p in self.override.iterdir() if p.suffix.lower() in (".tga", ".dds")}
                n = 0
                for p in list(self.override.iterdir()):
                    if p.suffix.lower() == ".tpc" and p.stem.lower() in noms:
                        p.unlink(); n += 1
                self.log.info(f"   {n} fichier(s) .tpc en double supprime(s)")
            elif op == "dedoublonner_tpc":
                deplaces = J.dedoublonner_tpc(self.jeu)
                self.log.info(f"   {len(deplaces)} fichier(s) .tpc en double retire(s) d'Override "
                              f"(sauvegardes dans sauvegarde_installateur\\tpc_doublons)")
                for d in deplaces:
                    self.log.info(f"     {d}")
            elif op == "greffe_son_bik":
                self.greffe_son_bik(r)
            elif op == "copier_complement":
                self.log.warn(f"   complement a telecharger : {r['lien']} ({r.get('note', '')})")
            else:
                self.log.err(f"   operation inconnue : {op}")

    # -- un mod --------------------------------------------------------------
    def installer_mod(self, mod):
        titre = f"[{mod['ordre']}] {L.champ_journal(mod, 'nom').replace('**', '')} - par {L.auteur(mod, self.langue_jeu)}"
        if mod["action"] != "installer":
            self.log.info(f"{titre} : saute ({L.champ_journal(mod, 'raison_saut') or mod['action']})")
            return
        if not pour_langue(mod, self.langue_jeu):
            raison = L.champ_journal(mod, "raison_autre_langue") or L.Tj('version {v0} uniquement', '{v0} version only', v0=mod['langue'].upper())
            self.log.info(f"{titre} : autre langue ({raison})")
            return
        if mod["ordre"] in self.ignores:
            self.log.info(f"{titre} : ecarte par le joueur (mod facultatif)")
            return
        # « exclut » : alternative a un autre mod (ex. cinematiques de Pops / cinematiques francaises)
        deja = [o for o in mod.get("exclut", []) if any(x["ordre"] == o for x in self.installes)]
        if deja:
            self.log.info(f"{titre} : remplace par le mod {deja[0]} deja installe")
            return
        self.log.info(titre)
        if mod["type"] == "executable":   # programme lance par le joueur : pas d'archive, on controle son effet
            self.controle_executable(mod)
            self.installes.append(mod)
            return
        if mod["type"] == "script":      # ex. 176 : remplace par une operation interne, rien a extraire
            self.retouches(mod)
            self.installes.append(mod)
            return
        self.sauvegarder_avant(mod)
        if (self.reconnus is None and mod["type"] == "copie" and not mod.get("suppressions_avant")
                and not mod.get("nettoyeur") and not mod.get("etapes") and not self.a_traduction(mod)):
            src = self.sources / mod.get("dossier_build", mod["dossier_fr"])
            if src.is_dir():
                self.copier(mod, src, self.dossiers_choisis(mod) if mod.get("choix") else None)
                self.retouches(mod)
                self.installes.append(mod)
                return
        with tempfile.TemporaryDirectory(prefix="k2mod_") as tmp:
            travail = Path(tmp) / "mod"
            if not self.preparer_travail(mod, travail):
                if self.reconnus is not None:      # telechargements : le joueur a accepte de s'en passer
                    self.log.info("   non telecharge : ignore")
                    return
                self.log.err("   mod introuvable dans les sources : a telecharger (voir liens ci-dessus)")
                for lien in mod.get("liens", []):
                    self.log.info(f"     {lien}")
                return
            self.suppressions_avant(mod, travail)
            if mod.get("nettoyeur") == "redrob":
                self.nettoyer_redrob(mod, travail)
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
            elif mod["type"] == "executable":
                self.controle_executable(mod)
            else:
                self.log.warn(f"   type « {mod['type']} » : etape manuelle")
        self.retouches(mod)
        self.installes.append(mod)

    # -- propre a KOTOR 2 -----------------------------------------------------
    def controles_k2(self):
        """En tete du journal : version de l'exe, etat de 3C-FD, abonnements Workshop."""
        exe = self.jeu / J.PROFIL["exe"]
        if exe.is_file():
            e = J.etat_3cfd(exe)
            self.log.info(f"Executable : {e.version or 'version non reconnue'}")
            etat = ", ".join(f"{k} {'oui' if v else 'non' if v is False else '?'}" for k, v in e.patchs.items())
            if e.complet:
                self.log.ok(f"3C-FD (J) : patchs en place ({etat})")
            elif e.vierge:
                self.log.info("3C-FD (J) : executable d'origine, pas encore patche")
            else:
                self.log.warn(f"3C-FD (J) : patchs incomplets ({etat})")
        w = J.contenu_workshop(self.jeu)
        if w:
            self.log.warn(f"Workshop : {len(w)} element(s) encore present(s) pour KOTOR 2 ({', '.join(w[:5])}) - "
                          "desabonnez-vous dans Steam avant d'installer la build")

    def controle_executable(self, mod):
        """Mods livres en .exe : l'installateur ne les lance pas lui-meme, il verifie leur effet."""
        c = mod.get("controle")
        if c == "3cfd" and self.lanceur and not J.etat_3cfd(self.jeu / J.PROFIL["exe"]).complet:
            exe = self.programme(mod)
            if exe:
                # comme le demande J : 3C-FD se lance depuis le dossier du jeu
                copie = self.jeu / exe.name
                if copie.resolve() != exe.resolve():
                    shutil.copy2(exe, copie)
                for _essai in range(3):
                    self.log.info(f"   lancement de {exe.name} (J)")
                    pb = self.lanceur(mod, copie, "", T(
                        "3C-FD va s'ouvrir.\n\n1. Onglet « Patches » : cliquez sur « Load exe » (l'outil trouve swkotor2.exe tout seul).\n"
                        "2. Cochez tous les patchs SAUF « Borderless Window ».\n"
                        "3. Cliquez sur « Apply » (pas sur « Save INI », qui n'enregistre que les réglages).\n"
                        "4. Fermez 3C-FD : l'installation reprendra toute seule.",
                        "3C-FD will open.\n\n1. « Patches » tab: click « Load exe » (the tool finds swkotor2.exe on its own).\n"
                        "2. Tick every patch EXCEPT « Borderless Window ».\n"
                        "3. Click « Apply » (not « Save INI », which only saves the settings).\n"
                        "4. Close 3C-FD: the installation will resume on its own."))
                    if pb:
                        self.log.err(f"   {exe.name} : {pb}")
                        break
                    e = J.etat_3cfd(self.jeu / J.PROFIL["exe"])
                    if e.complet or not getattr(self, "demander", None):
                        break
                    manque = ", ".join(k for k, v in e.patchs.items() if v is False)
                    self.log.info(f"   3C-FD incomplet (manque : {manque}) : relance proposee au joueur")
                    if not self.demander(T(
                            "swkotor2.exe n'est pas (complètement) patché par 3C-FD (manque : {v0}).\n\n"
                            "Avez-vous bien cliqué sur « Apply » ? « Save INI » n'enregistre que les réglages.\n\n"
                            "Relancer 3C-FD ?",
                            "swkotor2.exe is not (fully) patched by 3C-FD (missing: {v0}).\n\n"
                            "Did you click « Apply »? « Save INI » only saves the settings.\n\n"
                            "Run 3C-FD again?", v0=manque)):
                        break
        if c == "3cfd":
            e = J.etat_3cfd(self.jeu / J.PROFIL["exe"])
            if e.complet:
                self.log.ok("   3C-FD applique (4 Go, brouillard et reflets, musique, couleurs ; sans fenetre sans bordure)")
            else:
                self.log.err("   3C-FD n'est pas (completement) applique : " +
                             ", ".join(f"{k} {'oui' if v else 'non' if v is False else '?'}" for k, v in e.patchs.items()))
        elif c == "tslrcm":
            liste = Path(__file__).parent / "donnees" / "tslrcm_k2.json"
            if not liste.is_file():
                liste = Path(sys.executable).parent / "donnees" / "tslrcm_k2.json"
            lg, details = J.langue_tslrcm(self.jeu, liste)
            if self.lanceur and lg != self.langue_jeu:
                exe = self.programme(mod)
                if exe:
                    import json as _json
                    ref = _json.loads(liste.read_text(encoding="utf-8"))
                    lgj = self.langue_jeu or "en"
                    type_ = ref["types"].get(lgj, "english")
                    params = (f'/DIR="{self.jeu}" /LANG={J.LANGUES_INNO.get(lgj, "english")} '
                              f'/COMPONENTS="{ref["composants_internes"].get(lgj, "main")}" '
                              f'/LOG="{self.jeu / "tslrcm_installation.log"}"')
                    self.log.info(f"   lancement de {exe.name} : {params}")
                    pb = self.lanceur(mod, exe, params, T(
                        "TSLRCM va s'ouvrir. Choisissez le type d'installation « {v0} » (la langue de votre jeu), "
                        "gardez le dossier proposé :\n{v1}\npuis cliquez sur Installer. "
                        "L'installation reprendra quand TSLRCM sera fermé.",
                        "TSLRCM will open. Choose the « {v0} » installation type (your game's language), "
                        "keep the suggested folder:\n{v1}\nthen click Install. "
                        "The installation will resume once TSLRCM is closed.",
                        v0=type_, v1=self.jeu))
                    if pb:
                        self.log.err(f"   {exe.name} : {pb}")
                    lg, details = J.langue_tslrcm(self.jeu, liste)
            if lg is None:
                self.log.err("   TSLRCM ne semble pas installe (" + " ; ".join(details) + ")")
            elif self.langue_jeu and lg != self.langue_jeu:
                self.log.err(f"   TSLRCM installe en {L.nom_langue(lg)} sur un jeu en {L.nom_langue(self.langue_jeu)} : "
                             "relancez TSLRCM et choisissez la langue du jeu")
            else:
                self.log.ok(f"   TSLRCM installe en {L.nom_langue(lg)}")
        elif c == "laa":
            e = J.etat_3cfd(self.jeu / J.PROFIL["exe"])
            if e.patchs.get("4 Go"):
                self.log.ok("   l'executable utilise deja 4 Go de memoire (3C-FD) : rien a faire")
            else:
                self.log.warn("   l'executable n'a pas le patch 4 Go")
        else:
            self.log.warn(f"   programme a lancer soi-meme : {L.champ_journal(mod, 'fichier_a_prendre') or L.champ_journal(mod, 'nom')}")

    def programme(self, mod) -> Path | None:
        """L'executable d'un mod livre en .exe (motifs du manifeste), dans les telechargements ou la bibliotheque."""
        dossiers = [self.sources] + ([self.sources / mod["dossier_fr"]] if mod.get("dossier_fr") else [])
        exe = J.trouver_programme(dossiers, mod.get("programme", []))
        if exe is None:
            self.log.err(f"   {', '.join(mod.get('programme', []))} introuvable dans {self.sources}")
            for lien in mod.get("liens", [])[:1]:
                self.log.info(f"     {lien}")
        return exe

    def nettoyer_redrob(self, mod, travail: Path):
        """Equivalent de cleaner.bat (guide) : retire de la copie de travail les fichiers en conflit
        avec les mods deja installes."""
        cible = next((p for p in travail.rglob("*") if p.is_dir()
                      and p.name.lower() == "copy contents to tsl's override folder"), None)
        if cible is None:
            self.log.err("   dossier « Copy contents to TSL's Override folder » introuvable : nettoyage impossible")
            return
        installes = {int(x["ordre"]) for x in self.installes if float(x["ordre"]).is_integer()}
        liste = Path(__file__).parent / "donnees" / "cleanlist_k2.txt"
        if not liste.is_file():
            liste = Path(sys.executable).parent / "donnees" / "cleanlist_k2.txt"
        retires, inconnues = J.nettoyer_redrob(cible, installes, liste, travail.parent / "retires_redrob")
        self.log.info(f"   nettoyage (cleanlist_k2) : {len(retires)} fichier(s) en conflit retire(s)")
        for r in retires:
            self.log.info(f"     {r}")
        for i in inconnues:
            self.log.warn(f"   ligne de cleanlist_k2.txt sans correspondance : {i}")

    def executer_etapes(self, mod, travail: Path):
        """Mods en plusieurs paquets (« et Patch », correctifs de compatibilite...) :
        chaque etape vise un paquet, dans l'ordre du guide."""
        for e in mod["etapes"]:
            if not pour_langue(e, self.langue_jeu):
                continue
            base = travail / e["paquet"] if e.get("paquet") else travail
            base = base if base.is_dir() else next((p for p in travail.iterdir() if p.is_dir()
                                                     and p.name.lower() == e.get("paquet", "").lower()), None)
            if base is None and e["action"] == "fusionner" and self.reconnus is None:
                continue        # mode build : deja fusionne dans le dossier du mod
            if base is None:
                self.log.warn(f"   paquet absent : {e['paquet']}" + (f" - a telecharger : {e['lien']}" if e.get("lien") else ""))
                continue
            if e.get("si_mod") is not None:
                # etape liee a un autre mod (ex. patch de compatibilite Kreia's Fall de PartySwap)
                autre = next((x for x in self.m["mods"] if x["ordre"] == e["si_mod"]), None)
                if (autre is None or autre["action"] != "installer" or e["si_mod"] in self.ignores
                        or not pour_langue(autre, self.langue_jeu)):
                    self.log.info(f"   etape ignoree : {L.champ_journal(e, 'libelle') or e['paquet']} (mod {e['si_mod']} non installe)")
                    continue
            if e.get("dans"):
                # installateur range dans un sous-dossier du paquet (ex. « Compatibility Patches »)
                sous = [p for p in base.rglob("*") if p.is_dir() and p.name.lower() == e["dans"].lower()]
                if not sous:
                    self.log.warn(f"   dossier absent : {e['dans']} (dans {e['paquet']})")
                    continue
                base = min(sous, key=lambda p: len(p.parts))
            self.log.info(f"   etape : {L.champ_journal(e, 'libelle') or e['paquet']}")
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
                opts = e.get("options")
                if (opts is not None and mod["ordre"] in self.options_joueur
                        and list(opts) == list(mod.get("options", []))):
                    opts = None          # etape principale : cases du joueur (sinon reglage du guide)
                self.patcher(mod, base, opts)
            else:
                dossiers = [(d, e.get("recursif", True)) for d in e.get("dossiers", [])] or None
                if dossiers:
                    dossiers = [(chemin_rel(base, travail) + "/" + d if d else chemin_rel(base, travail), r) for d, r in dossiers]
                # une etape peut viser un autre dossier du jeu (ex. Movies, puis Override pour l'ecran Legal)
                propre = {k: e[k] for k in ("dossier_jeu", "seulement_ext", "si_deja_la") if k in e}
                self.copier({**mod, **propre}, base if not dossiers else travail, dossiers)

    # -- tout ----------------------------------------------------------------
    def lancer(self):
        self.log.info(f"Installateur KOTOR 2 - guide Neocities du {L.champ_journal(self.m, 'version_guide')}")
        self.log.info(f"Langue du jeu : {L.nom_langue(self.langue_jeu)}")
        self.controles_k2()
        from reconnaissance import trouver_7z
        self.log.info(f"7-Zip : {trouver_7z() or 'introuvable (les archives .rar ne peuvent pas etre lues)'}")
        if self.pack.get("traduction") and self.reconnus is not None:
            if self.traduction:
                self.log.info(f"Patch de traduction : {Path(self.traduction).name}")
            else:
                self.log.warn("Patch de traduction introuvable : les mods resteront en anglais.")
        if not self.mode_build() and self.reconnus is None:
            self.analyser_telechargements()
        mods = sorted(self.m["mods"], key=lambda x: x["ordre"])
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
            self.recopies_tlk()
            if self.pack.get("retouches_dlg"):
                self.retouches_dlg()
            if self.pack.get("textes_dlg"):
                self.textes_dlg()
        if not self.arreter and self.ordres is None:
            self.voix_du_jeu()       # avant retouches_gff : une replique peut pointer sur la voix creee
            self.voix_coupees()      # avant retouches_gff, comme dans le jeu de Alcias01200 (kredisc3 : voix retiree ensuite)
            self.retouches_gff()     # corrections de mods valables dans toutes les langues
            self.remplacements_fichiers()
            self.objets_empilables()
            self.descriptions_tlk()
            self.dialogf_tlk()       # toujours en dernier : copie du dialog.tlk termine
        self.ecrire_credits()
        # dossier « saves » : la version Steam (sauvegardes dans le cloud) ne le cree pas, et KSE
        # (KotOR Savegame Editor) ne trouve alors aucune sauvegarde (constate par Alcias01200 le 29/11)
        try:
            (self.jeu / "saves").mkdir(exist_ok=True)
        except OSError:
            pass
        self.log.info(f"Termine : {len(self.installes)} mod(s), {self.log.erreurs} erreur(s), "
                      f"{self.log.avertissements} avertissement(s).")
        self.log.enregistrer()

    def coquilles_tlk(self):
        """Etape finale : coquilles du dialog.tlk francais d'origine (manifeste, « coquilles_tlk »).
        Chaque correction ne s'applique que si l'entree contient bien le texte fautif attendu.
        Sauvegarde dialog.tlk.avant_coquilles."""
        import struct
        # une correction sans « langue » vaut pour le francais ; les autres pour la langue indiquee
        # (ex. repliques du jeu italien ou allemand restees en anglais)
        corrections = [c for c in self.m.get("coquilles_tlk") or []
                       if (c.get("langue") or "fr") == self.langue_jeu]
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
        if self.langue_jeu == "fr":
            self.log.ok(f"Etape finale : {faites} coquille(s) du jeu d'origine corrigee(s) dans dialog.tlk")
        else:
            self.log.ok(f"Etape finale : {faites} replique(s) du jeu d'origine restee(s) en anglais "
                        f"traduite(s) dans dialog.tlk")

    # -- v1.0.3 (17/12) : lecture et ecriture du dialog.tlk, textes en octets ------------------
    def _lire_tlk(self):
        """(octets du fichier, debut des textes, [texte, ...]) ou None."""
        import struct
        tlk = self.jeu / "dialog.tlk"
        d = tlk.read_bytes() if tlk.is_file() else b""
        if d[:8] != b"TLK V3.0":
            return None
        n_ent, debut = struct.unpack("<II", d[12:20])
        textes = []
        for i in range(n_ent):
            o, l = struct.unpack_from("<II", d, 20 + i * 40 + 28)
            textes.append(d[debut + o:debut + o + l])
        return d, debut, textes

    def _ecrire_tlk(self, d: bytes, textes: list[bytes], nom: str = "dialog.tlk"):
        """Reecrit dialog.tlk ; les textes au-dela du nombre d'origine sont des entrees ajoutees."""
        import struct
        n_ent = struct.unpack("<I", d[12:16])[0]
        table = bytearray(d[:20 + n_ent * 40])
        for _ in textes[n_ent:]:
            table += struct.pack("<I16sIIIIf", 1, b"", 0, 0, 0, 0, 0.0)
        donnees, pos = bytearray(), 0
        for i, t in enumerate(textes):
            struct.pack_into("<II", table, 20 + i * 40 + 28, pos if t else 0, len(t))
            donnees += t
            pos += len(t)
        struct.pack_into("<II", table, 12, len(textes), len(table))
        (self.jeu / nom).write_bytes(bytes(table) + bytes(donnees))

    def dialogf_tlk(self):
        """Derniere etape (manifeste « dialogf_tlk ») : dialogf.tlk, lu par le jeu a la place de dialog.tlk
        quand le personnage est une femme. Copie complete du dialog.tlk termine (memes numeros, entrees
        des mods comprises) avec les textes accordes au feminin. Un texte n'est change que s'il est
        exactement celui attendu. dialog.tlk n'est pas modifie. Toute etape qui change dialog.tlk
        apres celle-ci impose de la relancer."""
        r = self.m.get("dialogf_tlk")
        if not r or self.langue_jeu is None or not pour_langue(r, self.langue_jeu):
            return
        lu = self._lire_tlk()
        if not lu:
            return
        d, _, textes = lu
        faites = 0
        for x in r["textes"]:
            i = x["strref"]
            if i < len(textes) and textes[i] == x["avant"].encode("cp1252"):
                textes[i] = x["apres"].encode("cp1252")
                faites += 1
            else:
                self.log.info(f"   dialogf.tlk : texte {i} different de celui attendu, laisse tel quel")
        if not faites:
            return
        ancien = self.jeu / "dialogf.tlk"
        garde = self.jeu / "dialogf.tlk.avant_installateur"
        if ancien.is_file() and not garde.exists():
            shutil.copy2(ancien, garde)
        self._ecrire_tlk(d, textes, "dialogf.tlk")
        self.log.ok(f"Etape finale : dialogf.tlk cree, {faites} texte(s) au feminin pour une Exilee")

    def recopies_tlk(self):
        """Etape finale : textes refaits en anglais par un mod alors que le jeu a deja la traduction
        officielle sous un autre numero (manifeste « recopies_tlk »). L'entree est cherchee par son
        texte anglais exact : son numero depend des mods installes. Ex. 5 entrees du journal."""
        regles = [r for r in self.m.get("recopies_tlk") or [] if pour_langue(r, self.langue_jeu)]
        lu = self._lire_tlk() if regles and self.langue_jeu not in (None, "", "en") else None
        if not lu:
            return
        d, _, textes = lu
        faites = 0
        for r in regles:
            anglais = r["anglais"].encode("cp1252")
            officiel = textes[r["source"]] if r["source"] < len(textes) else b""
            if not officiel or officiel == anglais:
                continue
            for i, t in enumerate(textes):
                if t == anglais:
                    textes[i] = officiel
                    faites += 1
        if faites:
            self._ecrire_tlk(d, textes)
            self.log.ok(f"Etape finale : {faites} texte(s) reste(s) en anglais remplace(s) par la "
                        "traduction officielle du jeu")

    def voix_du_jeu(self):
        """Etape finale : voix fabriquee a partir d'un son du jeu du joueur (manifeste « voix_du_jeu ») ;
        rien n'est redistribue. Les sons de StreamSounds ont 470 octets d'en-tete factice avant le WAV.
        Le jeu veut du MP3 dans StreamVoice (WAV simple : ni son ni sous-titre, essai de Alcias01200 du 17/12)."""
        for r in self.m.get("voix_du_jeu") or []:
            if not pour_langue(r, self.langue_jeu):
                continue
            source, cible = self.jeu / Path(r["source"]), self.jeu / Path(r["cible"])
            if cible.is_file():
                continue
            b = source.read_bytes() if source.is_file() else b""
            if b[:4] != b"RIFF":
                b = b[470:]
            if b[:4] != b"RIFF" or b[8:12] != b"WAVE":
                self.log.info(f"   {source.name} introuvable ou illisible : voix non creee ({r['note']})")
                continue
            import voix_mp3
            voix = voix_mp3.voix_dialogue(b)
            if not voix:                     # pas d'encodeur MP3 dans ce Windows : la replique reste telle quelle
                self.log.info(f"   {source.name} introuvable ou illisible : voix non creee ({r['note']})")
                continue
            cible.parent.mkdir(parents=True, exist_ok=True)
            cible.write_bytes(voix)
            self.log.ok(f"Etape finale : {cible.name} - {L.champ_journal(r, 'note')}")

    def voix_coupees(self):
        """Etape finale (manifeste « voix_coupees » : toutes les langues sauf l'anglais) : une replique dont la
        duree imposee est plus courte que sa voix est coupee ; elle suit desormais la voix."""
        r = self.m.get("voix_coupees")
        if not r or self.langue_jeu is None or not pour_langue(r, self.langue_jeu):
            return
        import delais_voix
        faites = delais_voix.corriger(self.jeu)
        for f, dlg, rep, delai, duree, vo in faites:
            self.log.info(f"   {dlg}.dlg {rep} ({f}) : {delai} s -> {duree} s ({vo})")
        if faites:
            self.log.ok(f"Etape finale : {len(faites)} voix coupee(s) corrigee(s) dans "
                        f"{len({f for f, *_ in faites})} fichier(s) (duree imposee trop courte)")

    def descriptions_tlk(self):
        """Etape finale : description d'un objet range dans un module, ecrite dans l'objet, deplacee
        dans dialog.tlk (manifeste « descriptions_tlk »). Le panneau DisplayDatapad reste vide sinon.
        Ex. datapadhkcore.uti, fabrique des HK de Telos (valide en jeu par Alcias01200 le 17/12)."""
        import gff_brut as gb
        code = {"fr": 1, "de": 2, "it": 3, "es": 4}.get(self.langue_jeu or "")
        for r in self.m.get("descriptions_tlk") or []:
            if code is None or not pour_langue(r, self.langue_jeu):
                continue
            dmod = trouver_insensible(self.jeu, "modules")
            f = trouver_insensible(dmod, r["module"]) if dmod else None
            lu = self._lire_tlk()
            if not f or not lu:
                continue
            d, (dt, _, textes) = f.read_bytes(), lu
            res, n_ent = gb.erf_ressources(d), len(textes)
            nom, ext = r["ressource"].lower().rsplit(".", 1)
            k = next((i for i, (n, t, _) in enumerate(res) if n.lower() == nom and gb.EXT_GFF.get(t) == ext), None)
            if k is None or not gb.est_gff(res[k][2]):
                continue
            modifs = {}
            for i, lab, ref, subs in gb.Gff(res[k][2]).locstrings():
                m = dict((s, t) for s, t in subs)
                t = m.get(code * 2) or m.get(code * 2 + 1)
                if lab not in r["champs"] or ref != 0xFFFFFFFF or not t:
                    continue
                if t not in textes:
                    textes.append(t)
                modifs[i] = gb.locstring_brut(textes.index(t), [])
            if not modifs:
                continue
            if len(textes) > n_ent:          # d'abord le texte, puis l'objet qui pointe dessus
                self._ecrire_tlk(dt, textes)
            donnees = [x for _, _, x in res]
            donnees[k] = gb.reecrire(res[k][2], modifs)
            f.write_bytes(gb.erf_reecrire(d, donnees))
            self.log.ok(f"Etape finale : {r['ressource']} ({f.name}) - {L.champ_journal(r, 'note')}")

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
                    self.log.ok(f"Etape finale : {r['dlg']} ({fichier.name}) - {L.champ_journal(r, 'note')}")

    def _fichiers_gff(self):
        """Fichiers du jeu installe qui peuvent contenir des GFF : modules (.mod) et Override."""
        dmod = trouver_insensible(self.jeu, "modules")
        if dmod:
            yield from sorted(p for p in dmod.iterdir() if p.is_file() and p.suffix.lower() == ".mod")
        if self.override.is_dir():
            yield from sorted(p for p in self.override.iterdir() if p.is_file()
                              and p.suffix.lower() in (".dlg", ".jrl", ".uti", ".utp", ".utc", ".utd"))

    def textes_dlg(self):
        """Etape finale (langue du jeu) : textes ecrits en dur dans les fichiers (strref -1) qui ont
        perdu leurs apostrophes ou contiennent des fautes (ex. version francaise de TSLRCM, lecon de
        Kreia sur le boma). Manifeste « textes_dlg » : texte complet attendu -> texte corrige, dans
        les cases de la langue (masculin / feminin). Retouche a l'octet : rien d'autre ne change."""
        import gff_brut as gb
        regles = [r for r in self.m.get("textes_dlg") or [] if pour_langue(r, self.langue_jeu)]
        if not regles:
            return
        code = {"fr": 1, "de": 2, "it": 3, "es": 4}.get(self.langue_jeu or "")
        if code is None:
            return
        cases = (code * 2, code * 2 + 1)
        table = {r["avant"].encode("cp1252"): r for r in regles}
        total = fichiers = 0

        def retoucher(d: bytes):
            if not gb.est_gff(d) or not any(a in d for a in table):
                return None, 0
            g, nouveaux, n = gb.Gff(d), {}, 0
            for i, _, ref, subs in g.locstrings():
                ch = False
                for s in subs:
                    r = table.get(s[1]) if s[0] in cases else None
                    if r:
                        txt = r.get("apres_feminin", r["apres"]) if s[0] == cases[1] else r["apres"]
                        s[1] = txt.encode("cp1252")
                        ch = True
                        n += 1
                # v1.0.3 : réplique sans aucune case dans la langue du jeu (sous-titre vide), dont la case
                # anglaise 0 est exactement le texte « avant » d'une règle marquée « ajouter_cases » :
                # on ajoute les deux cases de la langue (masculin, féminin). Rien d'autre ne change.
                if not ch and not any(s[0] in cases for s in subs):
                    r = next((table.get(s[1]) for s in subs if s[0] == 0), None)
                    if r and r.get("ajouter_cases"):
                        subs.append([cases[0], r["apres"].encode("cp1252")])
                        subs.append([cases[1], r.get("apres_feminin", r["apres"]).encode("cp1252")])
                        ch = True
                        n += 2
                if ch:
                    nouveaux[i] = gb.locstring_brut(ref, subs)
            return (gb.reecrire(d, nouveaux), n) if nouveaux else (None, 0)

        for f in self._fichiers_gff():
            d = f.read_bytes()
            if f.suffix.lower() == ".mod":
                if d[:4] not in (b"MOD ", b"ERF ") or not any(a in d for a in table):
                    continue
                res = gb.erf_ressources(d)
                donnees, n_f = [b for _, _, b in res], 0
                for k, (_, typ, b) in enumerate(res):
                    if typ in gb.EXT_GFF:
                        nb, n = retoucher(b)
                        if nb:
                            donnees[k], n_f = nb, n_f + n
                if n_f:
                    f.write_bytes(gb.erf_reecrire(d, donnees))
                    total, fichiers = total + n_f, fichiers + 1
            else:
                nb, n = retoucher(d)
                if nb:
                    f.write_bytes(nb)
                    total, fichiers = total + n, fichiers + 1
        if total:
            self.log.ok(f"Etape finale : {total} texte(s) corrige(s) dans {fichiers} fichier(s) "
                        "(apostrophes perdues, fautes des textes ecrits en dur)")

    def remplacements_fichiers(self):
        """Etape finale (toutes langues) : fichiers entiers a remplacer (manifeste « remplacements_fichiers »).
        Le fichier du jeu n'est remplace que s'il est exactement l'un de ceux attendus (« si_sha256 ») ;
        l'original est garde dans sauvegarde_installateur\\remplaces. Ex. attond.dlg (arrivee sur Dxun)."""
        import base64, hashlib, zlib
        for r in self.m.get("remplacements_fichiers") or []:
            if not pour_langue(r, self.langue_jeu):
                continue
            rel = r["fichier"].replace("\\", "/")
            cible = self.jeu / Path(rel)
            if not cible.is_file():
                continue
            actuel = hashlib.sha256(cible.read_bytes()).hexdigest()
            if actuel == r["par_sha256"]:
                continue                                    # deja remplace (installation relancee)
            if actuel not in r.get("si_sha256", []):
                self.log.info(f"Etape finale : {cible.name} laisse tel quel (version non reconnue)")
                continue
            nouveau = zlib.decompress(base64.b64decode(r["contenu_zlib_b64"]))
            if hashlib.sha256(nouveau).hexdigest() != r["par_sha256"]:
                self.log.err(f"Etape finale : {cible.name} - correctif illisible, fichier laisse tel quel")
                continue
            garde = self.jeu / "sauvegarde_installateur" / "remplaces" / Path(rel)
            if not garde.exists():
                garde.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(cible, garde)
            tmp = cible.with_name(cible.name + ".tmp")
            tmp.write_bytes(nouveau)
            tmp.replace(cible)
            self.log.ok(f"Etape finale : {cible.name} - {L.champ_journal(r, 'note')}")

    def retouches_gff(self):
        """Etape finale (toutes langues) : corrections ponctuelles de mods, a l'octet (manifeste
        « retouches_gff »). Chaque modification ne s'applique que si la valeur actuelle est celle
        attendue ; la ressource est cherchee dans Override (prioritaire en jeu) et dans le module.
        Ex. TSLRCM Tweak Pack : question sur le voleur restee chez Dopak ; nom du bras de Bith."""
        import gff_brut as gb
        for r in self.m.get("retouches_gff") or []:
            if not pour_langue(r, self.langue_jeu):
                continue
            if r.get("si_fichier") and not (self.jeu / Path(r["si_fichier"])).is_file():
                self.log.info(f"   {r['ressource']} : {r['si_fichier']} absent, retouche ignoree ({r['note']})")
                continue
            nom = r["ressource"]
            typ_voulu = {v: k for k, v in gb.EXT_GFF.items()}.get(nom.rsplit(".", 1)[-1].lower())
            cibles = []
            p = trouver_insensible(self.override, nom)
            if p:
                cibles.append((p, None))
            dmod = trouver_insensible(self.jeu, "modules")
            m = trouver_insensible(dmod, r["module"]) if dmod and r.get("module") else None
            if m:
                cibles.append((m, nom.rsplit(".", 1)[0].lower()))
            if not cibles:
                self.log.info(f"   {nom} introuvable : retouche ignoree ({r['note']})")
                continue
            for fichier, resref in cibles:
                d = fichier.read_bytes()
                if resref:
                    res = gb.erf_ressources(d)
                    k = next((i for i, (n, t, _) in enumerate(res) if n.lower() == resref and t == typ_voulu), None)
                    if k is None:
                        continue
                    b = res[k][2]
                else:
                    b = d
                if not gb.est_gff(b):
                    continue
                g, nouveaux, simples, deja, ecart = gb.Gff(b), {}, {}, 0, 0
                for mo in r["modifs"]:
                    i = g.chemin(mo["chemin"])
                    if i is None:
                        ecart += 1
                        continue
                    if mo["type"] == "resref":
                        actuel = g.resref(i).lower()
                        if actuel == mo["apres"].lower():
                            deja += 1
                        elif actuel == mo["avant"].lower():
                            nouveaux[i] = gb.resref_brut(mo["apres"])
                        else:
                            ecart += 1
                    elif mo["type"] == "strref":
                        _, _, ref, subs = next(x for x in g.locstrings() if x[0] == i)
                        ref = -1 if ref == 0xFFFFFFFF else ref
                        if ref == mo["apres"]:
                            deja += 1
                        elif ref == mo["avant"]:
                            nouveaux[i] = gb.locstring_brut(mo["apres"], subs)
                        else:
                            ecart += 1
                    elif mo["type"] == "texte":       # texte ecrit en dur, a cet endroit seulement
                        _, _, ref, subs = next(x for x in g.locstrings() if x[0] == i)
                        code = {"en": 0, "fr": 1, "de": 2, "it": 3, "es": 4}.get(self.langue_jeu or "en", 0)
                        miens = [s for s in subs if s[0] in (code * 2, code * 2 + 1)]
                        av, ap = mo["avant"].encode("cp1252"), mo["apres"].encode("cp1252")
                        if miens and all(s[1] == ap for s in miens):
                            deja += 1
                        elif miens and all(s[1] in (av, ap) for s in miens):
                            for s in miens:
                                s[1] = ap
                            nouveaux[i] = gb.locstring_brut(ref, subs)
                        else:
                            ecart += 1
                    elif mo["type"] == "dword":       # entier range dans le champ lui-meme (ex. Delay)
                        t, _, actuel = g.champ(i)
                        if t not in (4, 5):
                            ecart += 1
                        elif actuel == mo["apres"]:
                            deja += 1
                        elif actuel == mo["avant"]:
                            simples[i] = mo["apres"]
                        else:
                            ecart += 1
                if ecart:
                    self.log.info(f"   {nom} ({fichier.name}) : contenu different de celui attendu, non retouche")
                    continue
                if not nouveaux and not simples:
                    if deja:
                        self.log.info(f"   {nom} ({fichier.name}) : deja corrige")
                    continue
                nb = gb.ecrire_simples(gb.reecrire(b, nouveaux), simples)
                if resref:
                    donnees = [x for _, _, x in res]
                    donnees[k] = nb
                    fichier.write_bytes(gb.erf_reecrire(d, donnees))
                else:
                    fichier.write_bytes(nb)
                self.log.ok(f"Etape finale : {nom} ({fichier.name}) - {L.champ_journal(r, 'note')}")

    def objets_empilables(self):
        """Etape finale (toutes langues) : objets de l'Override dont le nom ou la description est
        ecrit dans l'objet (StrRef -1, ex. K2CP, Droid Special Weapons Fix). Le moteur ne reconnait
        pas deux tels objets comme identiques : ils ne s'empilent pas et le compteur de l'etabli
        reste a 0 (lunettes de visee, cellules a ions...). Leurs textes passent dans dialog.tlk
        (entree existante au texte identique, sinon entree ajoutee) et l'objet pointe dessus.
        Patch communautaire de Alcias01200 (01/12), valide en jeu ; confirmation de JCarter426."""
        import re
        import struct
        import gff_brut as gb
        tlk = self.jeu / "dialog.tlk"
        if not tlk.is_file() or not self.override.is_dir():
            return
        d = tlk.read_bytes()
        if d[:8] != b"TLK V3.0":
            return
        n_ent, debut = struct.unpack("<II", d[12:20])
        textes = []
        for i in range(n_ent):
            o, l = struct.unpack_from("<II", d, 20 + i * 40 + 28)
            textes.append(d[debut + o:debut + o + l])
        index = {}
        for i, t in enumerate(textes):
            if t:
                index.setdefault(t, i)
        code = {"en": 0, "fr": 1, "de": 2, "it": 3, "es": 4}.get(self.langue_jeu or "en", 0)
        nouveaux_textes, objets = [], 0
        for f in sorted(p for p in self.override.iterdir() if p.suffix.lower() == ".uti" and p.is_file()):
            b = f.read_bytes()
            if not gb.est_gff(b):
                continue
            g, modifs = gb.Gff(b), {}
            for i, lab, ref, subs in g.locstrings():
                if lab not in ("LocalizedName", "Description", "DescIdentified") or ref != 0xFFFFFFFF or not subs:
                    continue
                m = {s: t for s, t in subs}
                t = m.get(code * 2) or m.get(0) or next((x for x in m.values() if x), b"")
                t = re.sub(rb"^(\{[^}]*\}\s*)+", b"", t)          # prefixes techniques « {sc 03} »
                if not t:
                    continue
                if t not in index:
                    index[t] = n_ent + len(nouveaux_textes)
                    nouveaux_textes.append(t)
                modifs[i] = gb.locstring_brut(index[t], [])
            if modifs:
                f.write_bytes(gb.reecrire(b, modifs))
                objets += 1
        if not objets:
            return
        if nouveaux_textes:
            table = bytearray(d[:debut])
            for _ in nouveaux_textes:
                table += struct.pack("<I16sIIIIf", 1, b"", 0, 0, 0, 0, 0.0)
            donnees = bytearray(d[debut:])
            pos = len(donnees)
            for k, t in enumerate(nouveaux_textes):
                struct.pack_into("<II", table, 20 + (n_ent + k) * 40 + 28, pos, len(t))
                donnees += t
                pos += len(t)
            struct.pack_into("<II", table, 12, n_ent + len(nouveaux_textes), len(table))
            tlk.write_bytes(bytes(table) + bytes(donnees))
        self.log.ok(f"Etape finale : {objets} objet(s) rendus empilables ({len(nouveaux_textes)} texte(s) "
                    "ajoute(s) a dialog.tlk)")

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
        l = [T("Credits - build KOTOR 2 (guide Neocities)",
               "Credits - KOTOR 2 build (Neocities guide)"), "",
             T("Mods installes, dans l'ordre :", "Installed mods, in order:"), ""]
        for x in self.installes:
            l.append(f"  {x['ordre']:>5}  {champ(x, 'nom').replace('**', '')} - {L.auteur(x, self.langue_jeu)}")
            for lien in x.get("liens", []):
                l.append(f"         {lien}")
        l += ["", T("Outils : HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0) ; TSLPatcher (stoffe, Fair Strides) ;",
                    "Tools: HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0); TSLPatcher (stoffe, Fair Strides);"),
              T("3C-FD Patcher (J) ; guide Neocities (KOTOR Community Portal).",
                "3C-FD Patcher (J); Neocities guide (KOTOR Community Portal)."),
              T("Installateur : Alcias01200, avec l'aide de Claude (IA d'Anthropic).",
                "Installer: Alcias01200, with the help of Claude (Anthropic AI)."),
              T("Tests et relecture de l'installateur : The_Chaser_One et PoopaPapaPalpatine.",
                "Installer testing and review: The_Chaser_One and PoopaPapaPalpatine.")]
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
        if os.environ.get("K2_TEST_SANS_PYKOTOR"):   # tests de copie uniquement
            pass
        else:
          msg = ("PyKotor est introuvable : lancez Installateur_K2.exe (dossier Installateur_K2), pas ce script.\n"
                 "PyKotor is missing: run Installateur_K2.exe (Installateur_K2 folder), not this script.")
          try:
              import tkinter as _tk
              from tkinter import messagebox as _mb
              _r = _tk.Tk(); _r.withdraw(); _mb.showerror("KOTOR 2", msg)
          except Exception:
              print(msg)
          sys.exit(1)
    if len(sys.argv) == 1:
        import gui_k2
        gui_k2.main()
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
