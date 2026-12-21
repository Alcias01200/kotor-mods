"""KOTOR 2 : profil du jeu et operations propres a K2 (installateur multilingue, build Neocities).

Contenu :
  - PROFIL : ce qui distingue K2 de K1 (executable, Steam, guide) ;
  - controles au demarrage : dossier du jeu, version Aspyr, Workshop, Override, lecture seule ;
  - etat_3cfd : verifie ce que 3C-FD (J) a applique a swkotor2.exe, sans rien modifier ;
  - dedoublonner_tpc : equivalent de « Remove Duplicate TGA/TPC » (Flachzangen ; script .sh de Malacand) ;
  - nettoyer_redrob : equivalent de cleaner.bat + cleanlist_k2.txt (guide Neocities) pour
    « Character Textures & Model Fixes » (Redrob41).

Aucune fonction ne supprime definitivement un fichier : tout ce qui est retire est deplace dans
un dossier de sauvegarde, pour pouvoir revenir en arriere.
Les fonctions renvoient des resultats ; c'est l'installateur qui les ecrit dans le journal.
"""
from __future__ import annotations

import os
import re
import shutil
import stat
import struct
from dataclasses import dataclass, field
from pathlib import Path

# --------------------------------------------------------------------------- profil
PROFIL = {
    "jeu": "KOTOR 2",
    "exe": "swkotor2.exe",
    "exe_autre_jeu": "swkotor.exe",          # present = dossier de KOTOR 1
    "steam_appid": "208580",
    "dossier_steam": "Knights of the Old Republic II",
    "guide": "https://kotor.neocities.org/modding/mod_builds/k2/full",
    "journal": "installateur_k2.log",
    "motif_traduction": "Trad{langue}_KOTOR2_v*.zip",
}

# Signatures de version (16 octets a l'offset 4096 de swkotor2.exe), relevees dans
# version-signatures.json de 3C-FD (github.com/J0-o/3C-FD-Patcher). Ces octets ne sont pas
# modifies par les patchs : ils identifient l'exe meme apres 3C-FD.
SIGNATURES_K2 = {
    "Steam (patch Aspyr)": bytes.fromhex("83C4048945ECC745FC00000000837DEC"),
    "GOG (patch Aspyr)": bytes.fromhex("518B55E88B4A08E8D4A324008B45E88B"),
}


def chemins_jeu_probables() -> list[Path]:
    """Dossiers ou KOTOR 2 est souvent installe (Steam, GOG), sur tous les lecteurs."""
    sous = [rf"Program Files (x86)\Steam\steamapps\common\{PROFIL['dossier_steam']}",
            rf"Program Files\Steam\steamapps\common\{PROFIL['dossier_steam']}",
            rf"SteamLibrary\steamapps\common\{PROFIL['dossier_steam']}",
            rf"Steam\steamapps\common\{PROFIL['dossier_steam']}",
            r"GOG Games\Star Wars - KotOR2",
            r"Program Files (x86)\GOG Galaxy\Games\Star Wars - KotOR2"]
    cands = []
    for lettre in "CDEFGHIJ":
        for s in sous:
            p = Path(f"{lettre}:\\") / s
            try:
                if (p / "chitin.key").is_file():
                    cands.append(p)
            except OSError:
                # lecteur illisible (lecteur de cartes, DVD, disque virtuel...) : WinError 87 chez un
                # joueur le 10/12 ; on passe au suivant au lieu de planter au demarrage
                continue
    return cands


def verifier_dossier_jeu(p: Path) -> str | None:
    """None si le dossier est bien celui de KOTOR 2, sinon le probleme en clair (francais/anglais)."""
    if not p.is_dir():
        return "Dossier introuvable. / Folder not found."
    if not (p / "chitin.key").is_file():
        return ("Ce n'est pas le dossier de KOTOR 2 : chitin.key est introuvable. / "
                "This is not the KOTOR 2 folder: chitin.key was not found.")
    if (p / PROFIL["exe_autre_jeu"]).is_file() and not (p / PROFIL["exe"]).is_file():
        return "C'est le dossier de KOTOR 1, pas de KOTOR 2. / This is the KOTOR 1 folder, not KOTOR 2."
    if not (p / PROFIL["exe"]).is_file():
        return "swkotor2.exe est introuvable dans ce dossier. / swkotor2.exe was not found in this folder."
    return None


def version_exe(exe: Path) -> str | None:
    """« Steam (patch Aspyr) », « GOG (patch Aspyr) » ou None (version inconnue : ancienne ou Mac)."""
    try:
        with open(exe, "rb") as f:
            f.seek(4096)
            sig = f.read(16)
    except OSError:
        return None
    return next((nom for nom, s in SIGNATURES_K2.items() if s == sig), None)


# --------------------------------------------------------------------------- 3C-FD
@dataclass
class Etat3CFD:
    version: str | None
    patchs: dict[str, bool | None] = field(default_factory=dict)   # True applique, False non, None indetermine

    @property
    def complet(self) -> bool:
        """Tous les patchs voulus par le guide (tous sauf « fenetre sans bordure »)."""
        voulus = ("4 Go", "brouillard et reflets", "volume de la musique", "couleurs")
        return all(self.patchs.get(k) is True for k in voulus) and self.patchs.get("fenetre sans bordure") is False

    @property
    def vierge(self) -> bool:
        """Exe jamais modifie : aucun patch present (condition pour lancer 3C-FD)."""
        return all(v is False for v in self.patchs.values())


# Reperes de chaque patch : (motif d'origine, motif patche). Releves dans les fichiers patches/*.json
# de 3C-FD et verifies sur un swkotor2.exe Steam avant/apres 3C-FD 4.1.2 (sauvegarde .bak de l'outil).
_REPERES = {
    "volume de la musique": (bytes.fromhex("D84DD8D95DF0DB45"), bytes.fromhex("909090D95DF0DB45")),
    "fenetre sans bordure": (bytes.fromhex("0000CF02C745"), bytes.fromhex("00000090C745")),
    "couleurs": (b"PARAM exponent = program.env[1];", b"MUL r0.r,r0.r,.90;"),
    # le motif d'origine existe aussi dans des shaders que 3C-FD ne touche pas : seul le motif patche compte
    "brouillard et reflets": (None, b"PARAM mvM[4]={state.matrix.mo"),
}


def _laa(donnees: bytes) -> bool | None:
    """Drapeau « Large Address Aware » (patch 4 Go) dans l'en-tete PE."""
    try:
        pe = struct.unpack_from("<I", donnees, 0x3C)[0]
        if donnees[pe:pe + 4] != b"PE\0\0":
            return None
        return bool(struct.unpack_from("<H", donnees, pe + 22)[0] & 0x0020)
    except struct.error:
        return None


def etat_3cfd(exe: Path) -> Etat3CFD:
    """Lit swkotor2.exe (sans le modifier) et dit quels patchs de 3C-FD sont en place."""
    d = exe.read_bytes()
    e = Etat3CFD(version_exe(exe))
    e.patchs["4 Go"] = _laa(d)
    for nom, (orig, patche) in _REPERES.items():
        b = patche in d
        if orig is None:
            e.patchs[nom] = b
            continue
        a = orig in d
        e.patchs[nom] = True if (b and not a) else False if (a and not b) else None
    return e


# --------------------------------------------------------------------------- controles au demarrage
def dossier_workshop(jeu: Path) -> Path | None:
    """steamapps\\workshop\\content\\208580 de la bibliotheque Steam qui contient le jeu."""
    for parent in jeu.parents:
        if parent.name.lower() == "steamapps":
            return parent / "workshop" / "content" / PROFIL["steam_appid"]
    return None


def contenu_workshop(jeu: Path) -> list[str]:
    """Elements Workshop encore presents pour K2 (abonnements oublies). Liste vide = rien."""
    w = dossier_workshop(jeu)
    if w is None or not w.is_dir():
        return []
    return sorted(p.name for p in w.iterdir())


def fichiers_override(jeu: Path) -> int:
    o = next((p for p in jeu.iterdir() if p.is_dir() and p.name.lower() == "override"), None)
    return sum(1 for f in o.rglob("*") if f.is_file()) if o else 0


# Fichiers qu'Aspyr installe d'office dans Override (version Steam actuelle, jeu sans mod) : nom -> taille.
# Releve sur une installation Steam propre (28/11/2026). Ils ne viennent d'aucun mod : pas d'alerte pour eux.
# Un fichier du meme nom mais d'une autre taille (remplace par un mod) n'est pas compte comme d'origine.
OVERRIDE_ASPYR = {
    "001comp_voc001.wav": 216150,
    "001comp_voc002.wav": 183568,
    "001comp_voc003.wav": 187886,
    "001comp_voc004.wav": 130192,
    "001comp_voc005.wav": 164378,
    "001comp_voc006.wav": 191648,
    "101pervoice001.wav": 788524,
    "101pervoice002.wav": 473132,
    "101pervoice003.wav": 501804,
    "101pervoice004.wav": 647212,
    "101pervoice005.wav": 544812,
    "101pervoice006.wav": 497708,
    "101pervoice007.wav": 202796,
    "101pervoice008.wav": 178220,
    "abilities_p.gui": 19676,
    "character_p.gui": 34314,
    "classsel_p.gui": 13207,
    "cntrl_ps3_eng.tga": 6566444,
    "cntrl_ps3_fre.tga": 6566444,
    "cntrl_ps3_ger.tga": 6566444,
    "cntrl_ps3_ita.tga": 6566444,
    "cntrl_ps3_spa.tga": 6566444,
    "cntrl_xb360_eng.tga": 6566444,
    "cntrl_xb360_fre.tga": 6566444,
    "cntrl_xb360_ger.tga": 6566444,
    "cntrl_xb360_ita.tga": 6566444,
    "cntrl_xb360_spa.tga": 6566444,
    "computer_p.gui": 13099,
    "cus_button_a.tga": 35388,
    "cus_button_aps.tga": 35388,
    "cus_button_b.tga": 35388,
    "cus_button_bps.tga": 35388,
    "cus_button_x.tga": 35388,
    "cus_button_xps.tga": 35388,
    "cus_button_y.tga": 35388,
    "cus_button_yps.tga": 35388,
    "cus_gpad_bg.tga": 1432844,
    "cus_gpad_fper.tga": 21848,
    "cus_gpad_fper2.tga": 21848,
    "cus_gpad_gen.tga": 21848,
    "cus_gpad_gen2.tga": 21848,
    "cus_gpad_hand.tga": 21848,
    "cus_gpad_hand2.tga": 21848,
    "cus_gpad_help.tga": 21848,
    "cus_gpad_help2.tga": 21848,
    "cus_gpad_map.tga": 21848,
    "cus_gpad_map2.tga": 21848,
    "cus_gpad_save.tga": 21848,
    "cus_gpad_save2.tga": 21848,
    "cus_gpad_solo.tga": 21848,
    "cus_gpad_solo2.tga": 21848,
    "cus_gpad_solox.tga": 21848,
    "cus_gpad_solox2.tga": 21848,
    "cus_gpad_ste.tga": 21848,
    "cus_gpad_ste2.tga": 21848,
    "cus_gpad_ste3.tga": 21848,
    "custom.txt": 4938,
    "custpnl_p.gui": 16367,
    "d2xfnt_d16x16b.tga": 4194348,
    "d2xfont16x16b.tga": 1048620,
    "d2xfont16x16b_ps.tga": 1048620,
    "d3xfnt_d16x16b.tga": 16777260,
    "d3xfont16x16b.tga": 4194348,
    "d3xfont16x16b_ps.tga": 4194348,
    "diafnt16x16b_ps.tga": 262188,
    "dialogfont10x10.tpc": 142189,
    "dialogfont16x16b.tga": 262188,
    "equip_p.gui": 37553,
    "fx_step_splash.mdl": 3677,
    "gamepad.txt": 541,
    "gui_scroll.wav": 1964,
    "handmaiden.dlg": 1372903,
    "inventory_p.gui": 18622,
    "journal_p.gui": 13887,
    "keymap.2da": 6892,
    "lbl_iplotxp.tpc": 4235,
    "lbl_miscroll_open_f.tga": 31196,
    "lbl_miscroll_open_f2.tga": 31196,
    "legal.tpc": 524427,
    "maincg_p.gui": 20452,
    "maininterface_p.gui": 66359,
    "mainmenu8x6_p.gui": 14367,
    "mi8x6_p.gui": 66359,
    "mipc28x6_p.gui": 84348,
    "optgraphics_p.gui": 14985,
    "partyselect_p.gui": 42864,
    "saveload_p.gui": 15538,
    "tooltip10x8_p.gui": 1517,
    "tooltip12x9_p.gui": 1517,
    "tooltip16x12_p.gui": 1517,
    "tooltip6x4_p.gui": 1517,
    "tooltip8x6_p.gui": 1517,
    "uibut_lstick.tpc": 1520,
    "uibut_ltrig.tpc": 5616,
    "uibut_rstick.tpc": 1520,
    "uibut_rstick_ud.tpc": 2896,
    "uibut_rtrig.tpc": 5616,
    "upgradesel_p.gui": 13137,
    "v_damagetat.mdl": 3751,
    "w_rockpoisn.mdl": 26999,
}


def fichiers_override_ajoutes(jeu: Path) -> list[str]:
    """Fichiers d'Override qui ne sont pas ceux livres par Aspyr (chemins relatifs a Override)."""
    o = next((p for p in jeu.iterdir() if p.is_dir() and p.name.lower() == "override"), None) if jeu.is_dir() else None
    if o is None:
        return []
    ajoutes = []
    for f in sorted(o.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(o)
        if len(rel.parts) == 1 and OVERRIDE_ASPYR.get(f.name.lower()) == f.stat().st_size:
            continue
        ajoutes.append(rel.as_posix())
    return ajoutes


def fichiers_lecture_seule(jeu: Path, limite: int = 20) -> list[str]:
    """Fichiers du jeu marques en lecture seule (les mods executables doivent pouvoir les modifier)."""
    trouves = []
    for f in jeu.rglob("*"):
        if f.is_file() and (not os.access(f, os.W_OK) or _attribut_lecture_seule(f)):
            trouves.append(str(f.relative_to(jeu)))
            if len(trouves) >= limite:
                break
    return trouves


def _attribut_lecture_seule(f: Path) -> bool:
    attrs = getattr(f.stat(), "st_file_attributes", None)       # Windows uniquement
    return bool(attrs & stat.FILE_ATTRIBUTE_READONLY) if attrs is not None else False


# --------------------------------------------------------------------------- Remove Duplicate TGA/TPC
def _dossier_override(jeu: Path) -> Path:
    return next((p for p in jeu.iterdir() if p.is_dir() and p.name.lower() == "override"), jeu / "Override")


def dedoublonner_tpc(jeu: Path, sauvegarde: Path | None = None) -> list[str]:
    """Deplace hors d'Override chaque .tpc qui a un .tga ou un .dds du meme nom dans le meme dossier.

    Le jeu charge le .tpc en priorite : sans ce tri, la texture TGA/DDS du mod n'est jamais vue,
    et selon le guide le jeu plante. Comparaison des noms sans tenir compte de la casse (comme Windows).
    Renvoie la liste des fichiers deplaces (chemins relatifs a Override). Liste vide = aucun doublon."""
    override = _dossier_override(jeu)
    sauvegarde = sauvegarde or (jeu / "sauvegarde_installateur" / "tpc_doublons")
    deplaces = []
    for dossier in [override, *[p for p in override.rglob("*") if p.is_dir()]]:
        noms = {f.name.lower() for f in dossier.iterdir() if f.is_file()}
        for f in sorted(dossier.iterdir()):
            if f.is_file() and f.suffix.lower() == ".tpc":
                base = f.stem.lower()
                if base + ".tga" in noms or base + ".dds" in noms:
                    rel = f.relative_to(override)
                    dest = sauvegarde / rel
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(f), str(dest))
                    deplaces.append(str(rel))
    return deplaces


# --------------------------------------------------------------------------- nettoyeur de Redrob
# Chaque ligne de cleanlist_k2.txt (guide Neocities) -> numeros d'ordre du guide concernes.
# La ligne s'applique si l'un de ces mods est installe ; « obligatoire » : toujours.
CORRESPONDANCE_CLEANLIST = {
    "Mandatory Deletions: click Y to delete": "obligatoire",
    "The \"Saedhe's Head\" module of the TSLRCM Tweak Pack": [6],   # option Saedhe's Head du Tweak Pack
    "HQ Blasters by Sithspecter": [121],
    "Refurbished Astromech Droids by Dark Hope & Sith Holocron": [63],
    "HQ Blasters by Sithspecter OR Droid Animations Fix by Zobizob": [121, 122],
    "HD War Droids by Dark Hope": [64],
    "Ultimate Character Overhaul by Shiningred": [16],
    "HD Ithorians by Dark Hope": [66],
    "Detran's Darth Revan by Detran": [57],
    "HD Duros by Dark Hope": [65],
    "Mandalorian Worn-Out Armor by LordRevan999": [45],
    "K2CP by various authors": [12],
    "Thigh-High Boots for Twi'lek by DarthParametric": [39],
    "Atton Rand with Scruff by felixfelicitas": [51],
    "4k Atton Rand by Constar": [50],
    "Bao-Dur/Darth Maul by Nimduril": [144],
    "Handmaiden - Fit and Athletic by Fair Strides AND/OR Robes With Shadows by PapaZinos": [129, 11],
    "Visually Repair HK by Kexikus": [126],
    "Robes with Shadows by PapaZinos": [11],
    "Lore-Friendly Mandalore by constantinople33": [58],
    "Mira Unpoofed by Ashton Scorpius": [61],
    "T3M4 HD 2K by Darth_Sapiens": [62],
    "HD Visas Marr by Darth_Sapiens": [60],
    "Visas Reduced Clipping by Feeling": [59],
    "Darth Malak's Armor by DarthParametric": [43],
}


def lire_cleanlist(p: Path) -> list[tuple[str, list[str]]]:
    lignes = []
    for l in p.read_text(encoding="utf-8").splitlines():
        if l.strip():
            parties = [x.strip() for x in l.split(",")]
            lignes.append((parties[0], [x for x in parties[1:] if x]))
    return lignes


def nettoyer_redrob(dossier_mod: Path, installes: set[int], cleanlist: Path,
                    sauvegarde: Path) -> tuple[list[str], list[str]]:
    """Retire du dossier « Copy contents to TSL's Override folder » de Redrob les fichiers qui
    entreraient en conflit avec les mods installes (meme logique que cleaner.bat, sans questions :
    l'installateur sait quels mods il a installes).
    Renvoie (fichiers retires, lignes de la cleanlist inconnues de la correspondance)."""
    index = {f.name.lower(): f for f in dossier_mod.iterdir() if f.is_file()}
    retires, inconnues = [], []
    for mod, fichiers in lire_cleanlist(cleanlist):
        regle = CORRESPONDANCE_CLEANLIST.get(mod)
        if regle is None:
            inconnues.append(mod)
            continue
        if regle != "obligatoire" and not installes.intersection(regle):
            continue
        for nom in fichiers:
            f = index.pop(nom.lower(), None)
            if f is not None:
                sauvegarde.mkdir(parents=True, exist_ok=True)
                shutil.move(str(f), str(sauvegarde / f.name))
                retires.append(f"{f.name}  ({mod})")
    return retires, inconnues


# --------------------------------------------------------------------------- TSLRCM
def langue_tslrcm(jeu: Path, donnees: Path) -> tuple[str | None, list[str]]:
    """Langue de TSLRCM installee, d'apres l'empreinte de modules propres a chaque langue
    (donnees/tslrcm_k2.json). A verifier juste apres TSLRCM, avant les mods qui modifient ces modules.
    Renvoie (langue ou None, details)."""
    import hashlib
    import json
    ref = json.loads(donnees.read_text(encoding="utf-8"))["empreintes"]
    modules = next((p for p in jeu.iterdir() if p.is_dir() and p.name.lower() == "modules"), None)
    trouvees, details = set(), []
    for fichier in ("301nar.mod", "351nar.mod"):
        p = next((q for q in modules.iterdir() if q.name.lower() == fichier), None) if modules else None
        if p is None:
            details.append(f"{fichier} absent")
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        lg = next((l for l, v in ref.items() if v[fichier]["sha256"] == h), None)
        details.append(f"{fichier} : {lg or 'version inconnue'}")
        trouvees.add(lg)
    if len(trouvees) == 1 and None not in trouvees:
        return trouvees.pop(), details
    return None, details


# --------------------------------------------------------------------------- programmes externes
LANGUES_INNO = {"fr": "french", "de": "german", "it": "italian", "es": "espanol", "en": "english"}


def trouver_programme(dossiers: list[Path], motifs: list[str]) -> Path | None:
    """Le plus recent des .exe correspondant aux motifs (ex. « 3C-FD*.exe »), dans les dossiers donnes
    et leurs sous-dossiers (2 niveaux : archives decompressees par le joueur)."""
    import fnmatch
    trouves = []
    for d in dossiers:
        if not d or not d.is_dir():
            continue
        for p in [*d.glob("*"), *d.glob("*/*"), *d.glob("*/*/*")]:
            if p.is_file() and any(fnmatch.fnmatch(p.name.lower(), m.lower()) for m in motifs):
                trouves.append(p)
    return max(trouves, key=lambda p: p.stat().st_mtime) if trouves else None


def lancer_et_attendre(exe: Path, parametres: str = "", dossier: Path | None = None) -> str | None:
    """Lance un programme et attend sa fermeture. Sous Windows, passe par ShellExecuteEx : les
    installateurs qui demandent les droits d'administrateur (fenetre UAC) se lancent aussi.
    Renvoie None si tout va bien, sinon le probleme en clair."""
    import os
    import subprocess
    if os.name != "nt":
        try:
            subprocess.run([str(exe), *parametres.split()], cwd=str(dossier or exe.parent))
            return None
        except OSError as e:
            return str(e)
    import ctypes
    from ctypes import wintypes

    class SHELLEXECUTEINFOW(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("fMask", ctypes.c_ulong), ("hwnd", wintypes.HWND),
                    ("lpVerb", wintypes.LPCWSTR), ("lpFile", wintypes.LPCWSTR), ("lpParameters", wintypes.LPCWSTR),
                    ("lpDirectory", wintypes.LPCWSTR), ("nShow", ctypes.c_int), ("hInstApp", wintypes.HINSTANCE),
                    ("lpIDList", ctypes.c_void_p), ("lpClass", wintypes.LPCWSTR), ("hkeyClass", wintypes.HKEY),
                    ("dwHotKey", wintypes.DWORD), ("hIconOrMonitor", wintypes.HANDLE), ("hProcess", wintypes.HANDLE)]
    SEE_MASK_NOCLOSEPROCESS, SW_SHOWNORMAL, INFINITE = 0x00000040, 1, 0xFFFFFFFF
    info = SHELLEXECUTEINFOW()
    info.cbSize = ctypes.sizeof(info)
    info.fMask = SEE_MASK_NOCLOSEPROCESS
    info.lpVerb = "open"
    info.lpFile = str(exe)
    info.lpParameters = parametres
    info.lpDirectory = str(dossier or exe.parent)
    info.nShow = SW_SHOWNORMAL
    import time
    debut = time.time()
    if not ctypes.windll.shell32.ShellExecuteExW(ctypes.byref(info)):
        return f"lancement impossible (erreur Windows {ctypes.GetLastError()})"
    if info.hProcess:
        pid = ctypes.windll.kernel32.GetProcessId(info.hProcess)
        ctypes.windll.kernel32.WaitForSingleObject(info.hProcess, INFINITE)
        ctypes.windll.kernel32.CloseHandle(info.hProcess)
        # Certains programmes (3C-FD) passent la main a un autre processus et se ferment aussitot :
        # on attend aussi tous les processus qu'ils ont lances, jusqu'a la derniere fenetre fermee.
        attendre_descendants(pid, depuis=debut)
    return None


def _processus() -> dict[int, int]:
    """{pid: pid du parent} de tous les processus en cours (Windows)."""
    import ctypes
    from ctypes import wintypes

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                    ("th32DefaultHeapID", ctypes.c_void_p), ("th32ModuleID", wintypes.DWORD),
                    ("cntThreads", wintypes.DWORD), ("th32ParentProcessID", wintypes.DWORD),
                    ("pcPriClassBase", ctypes.c_long), ("dwFlags", wintypes.DWORD), ("szExeFile", ctypes.c_wchar * 260)]
    k32 = ctypes.windll.kernel32
    k32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    snap = k32.CreateToolhelp32Snapshot(0x00000002, 0)      # TH32CS_SNAPPROCESS
    res: dict[int, int] = {}
    if not snap or snap == wintypes.HANDLE(-1).value:
        return res
    e = PROCESSENTRY32W()
    e.dwSize = ctypes.sizeof(e)
    ok = k32.Process32FirstW(snap, ctypes.byref(e))
    while ok:
        res[e.th32ProcessID] = e.th32ParentProcessID
        ok = k32.Process32NextW(snap, ctypes.byref(e))
    k32.CloseHandle(snap)
    return res


def _naissance(pid: int) -> float | None:
    """Heure de creation d'un processus (secondes Unix), ou None si Windows ne la donne pas."""
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.windll.kernel32
    k32.OpenProcess.restype = wintypes.HANDLE
    h = k32.OpenProcess(0x1000, False, pid)             # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return None
    try:
        c, x, n, u = (wintypes.FILETIME() for _ in range(4))
        if not k32.GetProcessTimes(wintypes.HANDLE(h), ctypes.byref(c), ctypes.byref(x), ctypes.byref(n), ctypes.byref(u)):
            return None
        return ((c.dwHighDateTime << 32) | c.dwLowDateTime) / 1e7 - 11644473600.0
    finally:
        k32.CloseHandle(wintypes.HANDLE(h))


def attendre_descendants(pid: int, lire=None, pause: float = 0.5, calme: int = 4,
                         depuis: float | None = None, naissance=None) -> None:
    """Attend la fin de tous les processus lances (directement ou non) par le processus « pid ».
    « lire » : fonction qui renvoie {pid: parent} (tests) ; par defaut, la liste Windows.
    Fin quand aucun descendant ne tourne pendant « calme » releves de suite (laisse le temps
    a un programme qui se relance de demarrer son successeur).
    « depuis » (heure du lancement) : Windows garde le numero du parent meme apres sa mort et
    reutilise les numeros ; un vieux processus dont le parent disparu portait le meme numero
    passait pour un descendant et l'attente ne finissait jamais (TSLRCM, 08/12/2026). On ne
    retient donc que les processus nes apres le lancement ; si l'heure de naissance est
    illisible, on garde le processus (prudence : mieux vaut attendre trop que pas assez)."""
    import time
    lire = lire or _processus
    naissance = naissance or (_naissance if depuis is not None else None)
    connus, ecartes, vides = {pid}, set(), 0
    while vides < calme:
        procs = lire()
        change = True
        while change:                       # descendants de descendants
            change = False
            for p, parent in procs.items():
                if parent in connus and p not in connus and p not in ecartes:
                    if depuis is not None and naissance is not None:
                        t = naissance(p)
                        if t is not None and t < depuis - 2:
                            ecartes.add(p)
                            continue
                    connus.add(p); change = True
        if any(p in procs for p in connus - {pid}):
            vides = 0
        else:
            vides += 1
        time.sleep(pause)


# --------------------------------------------------------------------------- ecran
def format_ecran() -> str:
    """« 4:3 » si l'ecran principal est en 4:3 (ou 5:4), sinon « 16:9 » (16:9, 16:10, 21:9...).
    C'est le seul cas ou le guide change d'option (TSL Expanded Ending)."""
    import os
    if os.name != "nt":
        return "16:9"
    try:
        import ctypes
        u = ctypes.windll.user32
        u.SetProcessDPIAware()
        l, h = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
        return "4:3" if h and l / h < 1.4 else "16:9"
    except Exception:
        return "16:9"


def nom_normal(nom: str) -> str:
    """Nom de fichier compare sans tenir compte des majuscules, ni des espaces mis a la place des tirets bas
    (telechargements de Nexus : « TradDE KOTOR2 V0.9-1444-….zip »)."""
    return re.sub(r"[\s_+]+", "_", nom.replace("%20", " ")).lower()


def famille_version(nom: str) -> tuple[str, tuple[int, ...]]:
    """(nom sans numero de version, version) d'une archive, pour comparer deux versions d'un meme mod.
    « KOTOR2_New_Exile_v1.2.zip » -> (« kotor2_new_exile », (1, 2)). Le suffixe de Nexus (-1442-1-2-1) et le
    « (1) » d'un double telechargement sont ignores ; ce qui suit la version reste (« _2k » et « _4k » sont deux
    variantes, pas deux versions). Sans numero de version : ()."""
    n = re.sub(r"\.(zip|7z|rar|exe)$", "", nom_normal(nom))
    n = re.sub(r"_?\(\d+\)$", "", n)
    n = re.sub(r"-\d{2,}(-[0-9a-z]+)+$", "", n)
    m = (re.search(r"(?<![a-z])v[._]?(\d+(?:[._]\d+)*)(?![a-z0-9])", n)
         or re.search(r"(?<![0-9.])(\d+(?:\.\d+)+)(?![a-z0-9])", n))
    if not m:
        return n, ()
    v = [int(x) for x in re.split(r"[._]", m.group(1))]
    while len(v) > 1 and v[-1] == 0:       # 1.0 = 1.0.0
        v.pop()
    return (n[:m.start()] + "|" + n[m.end():]).replace("_|", "|").replace("-|", "|"), tuple(v)


def version_texte(nom: str) -> str:
    """Numero de version ecrit dans le nom de l'archive, tel que le joueur le lit (« 1.0 »), ou « » ."""
    m = re.search(r"(?<![a-z])v[._]?(\d+(?:[._]\d+)*)(?![a-z0-9])", nom_normal(nom))
    return m.group(1).replace("_", ".") if m else ""
