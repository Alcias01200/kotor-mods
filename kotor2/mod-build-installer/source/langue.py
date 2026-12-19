"""Langues de l'installateur.

Deux notions distinctes :
  - la langue de l'INTERFACE (fenetre, journal, Credits.txt) : « fr » ou « en », choisie par le joueur ;
  - la langue du JEU, lue dans l'en-tete de dialog.tlk : elle decide des etapes propres a une
    langue (pack « fr » : traduction des mods, coquilles de la VF, voix francaises...).
"""
from __future__ import annotations

import struct
from pathlib import Path

LANGUE = "fr"           # langue de l'interface
LANGUES_UI = ["en", "fr", "de", "es", "it"]     # ordre du menu deroulant (allemand, espagnol, italien : textes a faire relire)
# textes deja prets (langue_textes.py), a activer apres relecture par des locuteurs natifs :
LANGUES_A_VENIR = []
MOT_LANGUE = {"fr": "Langue", "en": "Language", "de": "Sprache", "es": "Idioma", "it": "Lingua"}

# identifiants de langue de l'en-tete TLK (KOTOR)
LANGUES_TLK = {0: "en", 1: "fr", 2: "de", 3: "it", 4: "es", 5: "pl"}
NOMS = {"en": "English", "fr": "Français", "de": "Deutsch", "it": "Italiano", "es": "Español", "pl": "Polski"}  # autonymes
_NOMS_FR = {"en": "anglais", "fr": "français", "de": "allemand", "it": "italien", "es": "espagnol", "pl": "polonais"}
_NOMS_EN = {"en": "English", "fr": "French", "de": "German", "it": "Italian", "es": "Spanish", "pl": "Polish"}
_NOMS_DE = {"en": "Englisch", "fr": "Französisch", "de": "Deutsch", "it": "Italienisch", "es": "Spanisch", "pl": "Polnisch"}
_NOMS_ES = {"en": "inglés", "fr": "francés", "de": "alemán", "it": "italiano", "es": "español", "pl": "polaco"}
_NOMS_IT = {"en": "inglese", "fr": "francese", "de": "tedesco", "it": "italiano", "es": "spagnolo", "pl": "polacco"}


def nom_langue(code: str | None) -> str:
    """Nom d'une langue dans la langue de l'interface (« anglais » / « English »)."""
    d = {"fr": _NOMS_FR, "de": _NOMS_DE, "es": _NOMS_ES, "it": _NOMS_IT}.get(LANGUE, _NOMS_EN)
    return d.get(code or "", code or "?")


def choisir(langue: str):
    global LANGUE
    LANGUE = langue if langue in LANGUES_UI else "en"


def T(fr: str, en: str, **kw) -> str:
    """Texte dans la langue de l'interface. Le texte anglais sert de cle pour l'allemand,
    l'espagnol et l'italien (traductions dans langue_textes.py ; repli sur l'anglais)."""
    if LANGUE == "fr" and fr:
        s = fr
    elif LANGUE in ("de", "es", "it"):
        from langue_textes import TEXTES
        s = TEXTES.get(LANGUE, {}).get(en) or en
    else:
        s = en
    return s.format(**kw) if kw else s


def champ(d: dict, cle: str, defaut=""):
    """Champ du manifeste dans la langue de l'interface (« cle_de », « cle_en »..., repli sur « cle »)."""
    if LANGUE != "fr":
        for suffixe in (LANGUE, "en"):
            if d.get(f"{cle}_{suffixe}"):
                return d[f"{cle}_{suffixe}"]
    return d.get(cle, defaut)


def champ_journal(d: dict, cle: str, defaut=""):
    """Champ du manifeste pour le JOURNAL : francais si l'interface est francaise, anglais sinon
    (le journal est technique : jamais en allemand, espagnol ou italien)."""
    if LANGUE != "fr" and d.get(f"{cle}_en"):
        return d[f"{cle}_en"]
    return d.get(cle, defaut)


def Tj(fr: str, en: str, **kw) -> str:
    """Texte du journal : francais ou anglais seulement."""
    s = fr if LANGUE == "fr" else en
    return s.format(**kw) if kw else s


def auteur(element: dict, langue: str | None) -> str:
    """Auteur(s) d'un mod selon la langue du JEU (« auteur_fr » : credit du traducteur quand le pack
    francais est installe), repli sur « auteur »."""
    v = element.get(f"auteur_{langue}")
    if v:
        return v
    if LANGUE != "fr" and element.get("auteur_en"):     # interface non francaise : credit en anglais
        return element["auteur_en"]
    return element.get("auteur", "")


def langue_jeu(jeu: Path) -> str | None:
    """Langue du jeu d'apres dialog.tlk (None si illisible)."""
    try:
        with open(Path(jeu) / "dialog.tlk", "rb") as f:
            h = f.read(12)
        if h[:8] != b"TLK V3.0":
            return None
        return LANGUES_TLK.get(struct.unpack("<I", h[8:12])[0], "autre")
    except OSError:
        return None


def pour_langue(element: dict, langue: str | None) -> bool:
    """Un element du manifeste marque « langue » ne vaut que pour cette langue du jeu (« de,es » : ces langues ; « !fr,de » : toutes sauf celles-ci)."""
    lg = element.get("langue")
    if lg is None:
        return True
    if lg.startswith("!"):          # « !fr,de » : toutes les langues sauf celles-ci
        return langue not in lg[1:].split(",")
    return langue in lg.split(",")  # « fr » ou « de,es »


# ----------------------------------------------------------------- journal en anglais
# Les messages du journal sont ecrits en francais dans le code ; en interface anglaise,
# ils sont traduits ici d'apres leur forme (le reste : noms de mods, chemins, passe tel quel).
import re as _re

_JOURNAL = [
    (r"^Analyse des telechargements : ", "Scanning downloads: "),
    (r"^(\s*)illisible : ", r"\1unreadable: "),
    (r"  \(version differente \? (\d+)/(\d+) fichiers\)", r"  (different version? \1/\2 files)"),
    (r"  \(dossier fourre-tout : (\d+) fichier\(s\) du mod, le reste est ignore\)", r"  (mixed folder: \1 file(s) of this mod, the rest is ignored)"),
    (r"^(\s*)non reconnu \(ignore\) : ", r"\1not recognised (ignored): "),
    (r"^(\s*)paquet\(s\) non trouve\(s\) : ", r"\1package(s) not found: "),
    (r"^(\s*)traduction francaise : (\d+) fichier\(s\)", r"\1French translation: \2 file(s)"),
    (r"^(\s*)traduction \((\w+)\) : (\d+) fichier\(s\)", r"\1translation (\2): \3 file(s)"),
    (r"^(\s*)fichier traduit sans equivalent dans le mod : ", r"\1translated file with no match in the mod: "),
    (r"^(\s*)retire du mod : ", r"\1removed from the mod: "),
    (r"^(\s*)\(deja absent : (.*)\)$", r"\1(already absent: \2)"),
    (r"^(\s*)choix « (.*) » : ", r'\1choice "\2": '),
    (r"^(\s*)dossier introuvable dans le mod : ", r"\1folder not found in the mod: "),
    (r"^(\s*)(\d+) fichier\(s\) en plusieurs versions dans le mod \(ex\. (.*)\) : un choix manque dans le manifeste\.",
     r"\1\2 file(s) in several versions in the mod (e.g. \3): a choice is missing from the manifest."),
    (r"^(\s*)copie : (\d+) nouveaux, (\d+) remplaces", r"\1copy: \2 new, \3 replaced"),
    (r", (\d+) gardes \(sans ecraser\)", r", \1 kept (no overwrite)"),
    (r"^(\s*)non copie, mod d'origine absent : ", r"\1not copied, original mod missing: "),
    (r"^(\s*)deplace \(jeu\) ", r"\1moved (game) "),
    (r"^(\s*)aucun dossier tslpatchdata", r"\1no tslpatchdata folder"),
    (r"^(\s*)options manquantes dans le manifeste", r"\1options missing from the manifest"),
    (r"^(\s*)option « (.*) » introuvable dans namespaces\.ini \(disponibles : ", r'\1option "\2" not found in namespaces.ini (available: '),
    (r"^(\s*)changes\.ini introuvable", r"\1changes.ini not found"),
    (r"^(\s*)patcher : installation unique", r"\1patcher: single installation"),
    (r"^(\s*)patcher : ", r"\1patcher: "),
    (r"^(\s*)erreur attendue \(consigne du guide\) : ", r"\1expected error (per the guide): "),
    (r"^(\s*)patcher termine \((\d+) avertissements du patcher\)", r"\1patcher done (\2 patcher warnings)"),
    (r"^(\s*)\((\d+) script\(s\) \.nss converti\(s\) en UTF-8 dans la copie de travail\)", r"\1(\2 .nss script(s) converted to UTF-8 in the working copy)"),
    (r"^(\s*)(\d+) fichier\(s\) non installe\(s\) \(voir « ne_pas_installer »\)", r'\1\2 file(s) not installed (see "ne_pas_installer")'),
    (r"^(\s*)\(RequiredMsg ajoute a la copie de travail de l'ini\)", r"\1(RequiredMsg added to the working copy of the ini)"),
    (r"^(\s*)\(RequiredMsg orphelin retire de la copie de travail de l'ini\)", r"\1(orphan RequiredMsg removed from the working copy of the ini)"),
    (r"^(\s*)\(cle en double dans \[(.*)\] renumerotee : ", r"\1(duplicate key in [\2] renumbered: "),
    (r"^(\s*)supprime d'Override : ", r"\1deleted from Override: "),
    (r"^(\s*)\(absent d'Override : (.*)\)$", r"\1(not in Override: \2)"),
    (r"^(\s*)a renommer mais absent : ", r"\1to rename but missing: "),
    (r"^(\s*)renomme ", r"\1renamed "),
    (r"^(\s*)a copier mais absent du jeu : ", r"\1to copy but missing from the game: "),
    (r"^(\s*)a copier mais absent : ", r"\1to copy but missing: "),
    (r"^(\s*)copie \(jeu\) ", r"\1copied (game) "),
    (r"^(\s*)copie (?!:)", r"\1copied "),
    (r"^(\s*)(\d+) fichier\(s\) \.tpc en double supprime\(s\)", r"\1\2 duplicate .tpc file(s) deleted"),
    (r"^(\s*)complement a telecharger : ", r"\1extra download needed: "),
    (r"^(\s*)operation inconnue : ", r"\1unknown operation: "),
    (r"^(\[[^\]]*\] .*) - par (.*?) : saute \(", r"\1 - by \2: skipped ("),
    (r"^(\[[^\]]*\] .*) - par (.*?) : ecarte par le joueur \(mod facultatif\)", r"\1 - by \2: left out by the player (optional mod)"),
    (r"^(\[[^\]]*\] .*) - par (.*?) : autre langue \(", r"\1 - by \2: other language ("),
    (r"^(\[[^\]]*\] .*) - par (.*?) : remplace par le mod (\d+) deja installe",
     r"\1 - by \2: not installed, mod \3 already installed instead"),
    (r"^(\[[^\]]*\] .*) - par ", r"\1 - by "),
    (r"^(\s*)non telecharge : ignore", r"\1not downloaded: skipped"),
    (r"^(\s*)mod introuvable dans les sources : a telecharger \(voir liens ci-dessus\)",
     r"\1mod not found in the sources: to download (see links above)"),
    (r"^(\s*)type « (.*) » : etape manuelle", r'\1type "\2": manual step'),
    (r"^(\s*)paquet absent : (.*?) - a telecharger : ", r"\1package missing: \2 - to download: "),
    (r"^(\s*)paquet absent : ", r"\1package missing: "),
    (r"^(\s*)etape : ", r"\1step: "),
    (r"^(\s*)(\d+) fichier\(s\) ajoute\(s\) dans ", r"\1\2 file(s) added to "),
    (r"^Installateur KOTOR 2 - guide Neocities du ", "KOTOR 2 installer - Neocities guide of "),
    (r"^Langue du jeu : ", "Game language: "),
    (r"^Patch de traduction : ", "Translation patch: "),
    (r"^Installation interrompue par le joueur\.", "Installation stopped by the player."),
    (r"^(\s*)echec : ", r"\1failed: "),
    (r"^Termine : (\d+) mod\(s\), (\d+) erreur\(s\), (\d+) avertissement\(s\)\.", r"Done: \1 mod(s), \2 error(s), \3 warning(s)."),
    (r"^Patch de traduction introuvable : les mods resteront en anglais\.", "Translation patch not found: the mods will stay in English."),
    (r"^7-Zip : introuvable \(les archives \.rar ne peuvent pas etre lues\)", "7-Zip: not found (.rar archives cannot be read)"),
    (r"^7-Zip : ", "7-Zip: "),
    # ajouts du 07/12 (lignes restees en francais dans le journal anglais)
    (r"^Executable : version non reconnue", "Executable: unrecognised version"),
    (r"^Executable : ", "Executable: "),
    (r"^3C-FD \(J\) : executable d'origine, pas encore patche", "3C-FD (J): original executable, not patched yet"),
    (r"^(\s*)lancement de (.*?) : ", r"\1launching \2: "),
    (r"^(\s*)lancement de ", r"\1launching "),
    (r"^(\s*)3C-FD applique \(4 Go, brouillard et reflets, musique, couleurs ; sans fenetre sans bordure\)",
     r"\g<1>3C-FD applied (4 GB, fog and reflections, music, colours; without borderless window)"),
    (r"^(\s*)l'executable utilise deja 4 Go de memoire \(3C-FD\) : rien a faire",
     r"\1the executable already uses 4 GB of memory (3C-FD): nothing to do"),
    (r"^(\s*)TSLRCM installe en ", r"\1TSLRCM installed in "),
    (r"^(\s*)\(marque UTF-8 en tete de l'ini retiree de la copie de travail\)", r"\1(UTF-8 mark removed from the start of the ini, in the working copy)"),
    (r"^(\s*)\(ini Windows-1252 converti en UTF-8 dans la copie de travail\)", r"\1(Windows-1252 ini converted to UTF-8 in the working copy)"),
    (r"^(\s*)(\d+) fichier\(s\) \.tpc en double retire\(s\) d'Override \(sauvegardes dans (.*)\)",
     r"\1\2 duplicate .tpc file(s) removed from Override (backed up in \3)"),
    (r"^(\s*)nettoyage \((.*?)\) : (\d+) fichier\(s\) en conflit retire\(s\)", r"\1clean-up (\2): \3 conflicting file(s) removed"),
    (r"^(\s*)original garde : ", r"\1original kept: "),
    (r"^(\s*)son d'origine greffe dans (.*) \((\d+) images, (\d+) piste\(s\) audio\)", r"\1original sound grafted into \2 (\3 frames, \4 audio track(s))"),
    (r"^(\s*)son a greffer : (.*) ou son original absent, rien a faire", r"\1sound to graft: \2 or original sound missing, nothing to do"),
    (r"^(\s*)programme a lancer soi-meme : ", r"\1program to run yourself: "),
    (r"^Etape finale : (\d+) replique\(s\) du jeu d'origine restee\(s\) en anglais traduite\(s\) dans dialog\.tlk", r"Final step: \1 line(s) of the original game left in English translated in dialog.tlk"),
    (r"^Etape finale : (\d+) coquille\(s\) du jeu d'origine corrigee\(s\) dans dialog\.tlk", r"Final step: \1 typo(s) of the original game fixed in dialog.tlk"),
    (r"^Etape finale : (\d+) texte\(s\) corrige\(s\) dans (\d+) fichier\(s\) \(apostrophes perdues, fautes des textes ecrits en dur\)",
     r"Final step: \1 text(s) fixed in \2 file(s) (lost apostrophes, typos in hard-coded texts)"),
    (r"^Etape finale : (\d+) objet\(s\) rendus empilables \((\d+) texte\(s\) ajoute\(s\) a dialog\.tlk\)",
     r"Final step: \1 item(s) made stackable (\2 text(s) added to dialog.tlk)"),
    # ajouts du 07/12 au soir (controle systematique de tous les messages du journal)
    (r"^Etape finale : (\d+) apostrophe\(s\) courbe\(s\) remplacee\(s\) dans dialog\.tlk",
     r"Final step: \1 curly apostrophe(s) replaced in dialog.tlk"),
    (r"^(\s*)(.*) : format Bink inattendu, son non greffe", r"\1\2: unexpected Bink format, sound not grafted"),
    (r"^(\s*)(.*) a deja une piste audio : rien a greffer", r"\1\2 already has an audio track: nothing to graft"),
    (r"^Workshop : (\d+) element\(s\) encore present\(s\) pour KOTOR 2 \((.*)\) - desabonnez-vous dans Steam avant d'installer la build",
     r"Workshop: \1 item(s) still present for KOTOR 2 (\2) - unsubscribe in Steam before installing the build"),
    (r"^(\s*)dossier « Copy contents to TSL's Override folder » introuvable : nettoyage impossible",
     r"""\1folder "Copy contents to TSL's Override folder" not found: clean-up impossible"""),
    (r"^(\s*)ligne de cleanlist_k2\.txt sans correspondance : ", r"\1cleanlist_k2.txt line with no match: "),
    (r"^dialog\.tlk : format inattendu, coquilles non corrigees", "dialog.tlk: unexpected format, typos not fixed"),
    (r"^dialog\.tlk : format inattendu, apostrophes non traitees", "dialog.tlk: unexpected format, apostrophes not processed"),
    (r"^(\s*)(\d+) coquille\(s\) deja corrigee\(s\)", r"\1\2 typo(s) already fixed"),
    (r"^(\s*)archive traduite absente du patch : ", r"\1translated archive missing from the patch: "),
    (r"^(\s*)installateur choisi introuvable \((.*)\) : choix par defaut", r"\1chosen installer not found (\2): default choice"),
    (r"^(\s*)3C-FD n'est pas \(completement\) applique : ", r"\g<1>3C-FD is not (fully) applied: "),
    (r"^(\s*)3C-FD incomplet \(manque : (.*)\) : relance proposee au joueur",
     r"\g<1>3C-FD incomplete (missing: \2): the player is offered to run it again"),
    (r"^(\s*)dialogue (.*) introuvable : retouche ignoree", r"\1dialogue \2 not found: fix skipped"),
    (r"^(\s*)(.*) introuvable : retouche ignoree \((.*)\)", r"\1\2 not found: fix skipped (\3)"),
    (r"^(\s*)TSLRCM ne semble pas installe \((.*)\)", r"\1TSLRCM does not seem to be installed (\2)"),
    (r"^(\s*)etape ignoree : (.*) \(mod (.*) non installe\)", r"\1step skipped: \2 (mod \3 not installed)"),
    (r"^(\s*)dossier absent : (.*) \(dans (.*)\)", r"\1folder missing: \2 (in \3)"),
    (r"^(\s*)coquille (.*) \((.*)\) absente : texte different de celui attendu",
     r"\1typo \2 (\3) not found: text differs from the expected one"),
    (r"^(\s*)(.*) \((.*)\) : replique (.*) differente de celle attendue, non retouchee",
     r"\1\2 (\3): line \4 differs from the expected one, left unchanged"),
    (r"^(\s*)(.*) \((.*)\) : contenu different de celui attendu, non retouche",
     r"\1\2 (\3): content differs from the expected one, left unchanged"),
    (r" sur un jeu en (.*?) : relancez TSLRCM et choisissez la langue du jeu",
     r" on a game in \1: run TSLRCM again and choose the game's language"),
    (r"^(\s*)l'executable n'a pas le patch 4 Go", r"\1the executable does not have the 4 GB patch"),
    (r"^(\s*)(.*) \((.*)\) : deja corrige$", r"\1\2 (\3): already fixed"),
    (r"^(\s*)(\S+) introuvable dans (.*)$", r"\1\2 not found in \3"),
    (r"^(\s*)(\S.*) absent de (.*)$", r"\1\2 missing from \3"),
    (r"^(\s*)avertissement du patcher : ", r"\1patcher warning: "),
    (r"^(\s*)connu : ", r"\1known: "),
    (r"^Lancement du jeu par Steam", "Starting the game through Steam"),
    (r"^Lancement du jeu : ", "Starting the game: "),
    (r"^Etape finale : (\d+) voix coupee\(s\) corrigee\(s\) dans (\d+) fichier\(s\) \(duree imposee trop courte\)",
     r"Final step: \1 cut-off voice line(s) fixed in \2 file(s) (forced duration too short)"),
    (r"^Etape finale : (\d+) texte\(s\) reste\(s\) en anglais remplace\(s\) par la traduction officielle du jeu",
     r"Final step: \1 text(s) left in English replaced with the game's official translation"),
    (r"^(\s*)(.*) introuvable ou illisible : voix non creee \((.*)\)", r"\1\2 not found or unreadable: voice not created (\3)"),
    (r"^(\s*)(.*) : (.*) absent, retouche ignoree \((.*)\)", r"\1\2: \3 missing, fix skipped (\4)"),
    (r"^Etape finale : (\S+) laisse tel quel \(version non reconnue\)", r"Final step: \1 left as it is (unrecognised version)"),
    (r"^Etape finale : dialogf\.tlk cree, (\d+) texte\(s\) au feminin pour une Exilee",
     r"Final step: dialogf.tlk created, \1 text(s) in the feminine for a female Exile"),
    (r"^(\s*)dialogf\.tlk : texte (\d+) different de celui attendu, laisse tel quel",
     r"\1dialogf.tlk: text \2 differs from the expected one, left as it is"),
    (r"^Etape finale : ", "Final step: "),
]
_JOURNAL = [(_re.compile(a), b) for a, b in _JOURNAL]
NIVEAUX_EN = {"ATTENTION": "WARNING", "ERREUR": "ERROR"}


def traduire_journal(msg: str) -> str:
    """Journal en anglais pour toute interface non francaise (journal technique)."""
    if LANGUE == "fr":
        return msg
    for motif, rempl in _JOURNAL:
        msg = motif.sub(rempl, msg)
    return msg
