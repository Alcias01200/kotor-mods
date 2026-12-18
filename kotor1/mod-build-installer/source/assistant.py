"""Logique de l'assistant (sans interface) : verification du jeu, analyse des telechargements,
etat de chaque mod et options proposees au joueur. Testable sans fenetre."""
from __future__ import annotations

import re
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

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
    return json.loads(chemin_donnees("manifeste_k1.json").read_text(encoding="utf-8"))


def _cle_version(p: Path) -> list:
    """Tri par numero de version (v0.9.1 apres v0.9, v1.1.10 apres v1.1.9), pas par ordre alphabetique.
    Les copies de Windows (« … (1).zip ») passent apres l'original de meme version."""
    return [(0, int(x), "") if x.isdigit() else (1, 0, x.lower()) for x in re.split(r"(\d+)", p.stem)]


def patch_traduction(motif: str = "TradFR_KOTOR1_v*.zip", *dossiers: Path) -> Path | None:
    """Pack de traduction des mods (le motif vient du pack de langue du manifeste).
    Depuis la v1.4, le pack se telecharge sur sa page Deadly Stream, comme les autres mods :
    on le cherche d'abord dans le dossier des telechargements du joueur (« dossiers »),
    puis a cote de l'installateur. La version la plus recente trouvee l'emporte."""
    trouves = []
    for d in (*dossiers, dossier_base() / "donnees", dossier_base()):
        try:
            if d and d.is_dir():
                trouves += [p for p in d.glob(motif) if p.is_file()]
        except OSError:
            pass
    return max(trouves, key=_cle_version) if trouves else None


# ----------------------------------------------------------------- jeu

def chemins_jeu_probables() -> list[Path]:
    cands = []
    for lecteur in "CDEFG":
        for sous in (r"Program Files (x86)\Steam\steamapps\common\swkotor",
                     r"Program Files\Steam\steamapps\common\swkotor",
                     r"SteamLibrary\steamapps\common\swkotor",
                     r"Steam\steamapps\common\swkotor",
                     r"GOG Games\Star Wars - KotOR",
                     r"Program Files (x86)\GOG Galaxy\Games\Star Wars - KotOR"):
            cands.append(Path(f"{lecteur}:\\") / sous)
    trouves = []
    for c in cands:
        try:
            if (c / "chitin.key").is_file():
                trouves.append(c)
        except OSError:
            # v1.5.2 : lecteur illisible (lecteur de cartes, DVD, disque virtuel...) : WinError 87 chez un
            # joueur de l'installateur K2 le 10/12 ; on passe au suivant au lieu de planter au demarrage
            continue
    return trouves


def dossier_lisible(p: Path) -> bool:
    """Le dossier existe et son lecteur repond (lecteur illisible : WinError 87 au lieu de « non »)."""
    try:
        return bool(p) and p.is_dir()
    except OSError:
        return False


def verifier_jeu(p: Path) -> str | None:
    """None si le dossier est bien KOTOR 1, sinon le probleme en clair."""
    if not dossier_lisible(p):
        return T("Ce dossier n'existe pas.", "This folder does not exist.")
    if not (p / "chitin.key").is_file():
        return T("Ce n'est pas le dossier de KOTOR : chitin.key est introuvable.",
                 "This is not the KOTOR folder: chitin.key was not found.")
    if (p / "swkotor2.exe").is_file():
        return T("C'est le dossier de KOTOR 2, pas de KOTOR 1.", "This is the KOTOR 2 folder, not KOTOR 1.")
    if not (p / "swkotor.exe").is_file():
        return T("swkotor.exe est introuvable dans ce dossier.", "swkotor.exe was not found in this folder.")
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


@dataclass
class Analyse:
    mode_build: bool
    etats: list[EtatMod]
    inconnus: list[str]
    reconnus: dict | None
    espaces: dict = field(default_factory=dict)   # ordre -> [EspaceNom] (patchers a options)
    illisibles: list = field(default_factory=list)   # [(nom d'archive, raison)] : archives que 7-Zip n'a pas pu lire

    def compte(self, etat: str) -> int:
        return sum(1 for e in self.etats if e.etat == etat)


def analyser(m: dict, dossier: Path, langue: str | None = "fr") -> Analyse:
    """« langue » : langue du jeu. Les mods et paquets marques pour une autre langue sont ignores."""
    from installateur_k1 import lire_namespaces, lire_namespaces_texte, decoder_ini
    mods = sorted(m["mods"], key=lambda x: x.get("rang", x["ordre"]))
    build = any((dossier / x["dossier_fr"]).is_dir() for x in mods[:20])
    reconnus, inconnus, espaces, illisibles = None, [], {}, []
    if not build:
        from reconnaissance import inventorier, reconnaitre, lire_fichier, chercher_namespaces
        conts = inventorier(dossier)
        reconnus, inc = reconnaitre(m, conts, langue=langue)
        def _date(c):
            try:
                return c.chemin.stat().st_mtime
            except OSError:
                return 0
        inconnus = [c.chemin.name for c in sorted(inc, key=_date, reverse=True)]   # les plus recents d'abord
        illisibles = [(c.chemin.name, c.erreur) for c in inc if getattr(c, "erreur", None)]
    etats = []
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
        elif build:
            src = dossier / x.get("dossier_build", x["dossier_fr"])
            e.etat = "trouve" if src.is_dir() else ("facultatif" if x.get("facultatif") else "manquant")
            e.sources = [src.name] if src.is_dir() else []
        else:
            attendus = [p for p in x.get("paquets", []) if p.get("empreinte") and pour_langue(p, langue)]
            noms_ok = {p["nom"] for p in x.get("paquets", []) if pour_langue(p, langue)}
            corr = [c for c in reconnus.get(x["ordre"], []) if c.paquet in noms_ok]
            if not corr:
                e.etat = "facultatif" if x.get("facultatif") else "manquant"
            elif len(corr) < len(attendus):
                e.etat = "partiel"
                vus = {c.paquet for c in corr}
                e.detail = T("manque : ", "missing: ") + ", ".join(p["nom"] or "fichier" for p in attendus if p["nom"] not in vus)
            else:
                e.etat = "trouve"
            e.sources = [c.conteneur.chemin.name for c in corr]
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
                if len(lst) > 1:
                    espaces[x["ordre"]] = lst
            except Exception:
                pass
    return Analyse(build, etats, inconnus, reconnus, espaces, illisibles)


def options_defaut(m: dict, ordre) -> list[str]:
    x = next(y for y in m["mods"] if y["ordre"] == ordre)
    return [o for o in x.get("options", []) if not o.startswith("(")]


def option_cochee(espace, defauts: list[str]) -> bool:
    cles = {espace.namespace_id.lower(), Path(espace.ini_filename).stem.lower(), espace.name.lower()}
    return any(d.lower() in cles for d in defauts)


def options_interdites(mod: dict, presents) -> tuple[set[str], list[dict]]:
    """Options d'un patcher a ne pas proposer (« options_incompatibles » du manifeste) quand le mod
    « si_mod » fait partie de l'installation. « presents » : fonction ordre -> bool.
    Renvoie (identifiants en minuscules, regles actives)."""
    interdits, regles = set(), []
    for r in mod.get("options_incompatibles", []):
        if presents(r.get("si_mod")):
            interdits |= {o.lower() for o in r.get("options", [])}
            regles.append(r)
    return interdits, regles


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
