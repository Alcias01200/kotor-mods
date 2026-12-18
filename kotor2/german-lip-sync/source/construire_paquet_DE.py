# Construit le paquet « Lippensynchronisation DE » a partir de lip_DE (Alcias01200 & Claude)
import os, sys, struct, shutil, zipfile, hashlib, json
ICI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(ICI)
LIP = os.path.join(BASE, "lip_DE")
NOM = "01_Lippensynchronisation_DE"
PAQ = os.path.join(BASE, "paquet", NOM)
ZIP = os.path.join(BASE, "Lippensynchronisation_DE_KOTOR2_v1.0.zip")
REGIONS = [("1", "Peragus"), ("0g", "Ebon Hawk + Gespräche der Gefährten"), ("2", "Telos"),
           ("3", "Nar Shaddaa"), ("6", "Dantooine"), ("4", "Dxun"), ("5", "Onderon"),
           ("7", "Korriban"), ("9", "Malachor (mit Spielende)")]

def nombre(n): return f"{n:,}".replace(",", ".")      # 13.348 (allemand)

noms = [l.strip().lower() for l in open(os.path.join(ICI, "liste_lip.txt")) if l.strip()]
lips = []; vides = []
for n in noms:
    p = os.path.join(LIP, n)
    if not os.path.isfile(p): continue
    d = open(p, "rb").read()
    dur, k = struct.unpack("<fI", d[8:16])
    if d[:8] != b"LIP V1.0" or len(d) != 16 + 5 * k: sys.exit("ERREUR : .lip invalide " + n)
    lips.append(n)
    if k <= 2 and dur >= 1.0: vides.append(n)
if len(vides) > 20: sys.exit("ERREUR : %d .lip vides (bouche fermee), ex. %s : relancer le calcul" % (len(vides), vides[0]))
if len(lips) < 13000: sys.exit("ERREUR : seulement %d .lip, calcul incomplet ?" % len(lips))

if os.path.isdir(os.path.join(BASE, "paquet")): shutil.rmtree(os.path.join(BASE, "paquet"))
tpd = os.path.join(PAQ, "tslpatchdata"); os.makedirs(tpd); os.makedirs(os.path.join(PAQ, "outils"))
for n in lips: shutil.copyfile(os.path.join(LIP, n), os.path.join(tpd, n))
ini = ["[Settings]", "WindowCaption=Deutsche Lippensynchronisation - KOTOR II",
       "ConfirmMessage=Dieser Mod ist NUR fuer die deutsch synchronisierte Fassung. Nicht auf der englischen Fassung installieren.",
       "LogLevel=3", "InstallerMode=1", "BackupFiles=1", "PlaintextLog=0", "LookupGameFolder=0",
       "LookupGameNumber=2", "SaveProcessedScripts=0", "Required=", "RequiredMsg=", "", "[TLKList]", "",
       "[InstallList]", "install_folder0=Override", "", "[install_folder0]"]
ini += ["Replace%d=%s" % (i, n) for i, n in enumerate(lips)]
ini += ["", "[2DAList]", "", "[GFFList]", "", "[CompileList]", "", "[SSFList]", ""]
open(os.path.join(tpd, "changes.ini"), "w", encoding="ascii", newline="\r\n").write("\n".join(ini))

def rtf(s):
    return "".join(c if ord(c) < 128 else "\\'%02x" % c.encode("cp1252")[0] for c in s)
info = ("{\\rtf1\\ansi\\ansicpg1252\\deff0{\\fonttbl{\\f0 Arial;}}\\f0\\fs20\n"
        "{\\b\\fs28 " + rtf("Deutsche Lippensynchronisation für KOTOR II (TSL)") + "\\par}\n"
        "von Alcias01200 & Claude (Anthropic)\\par\\par\n"
        + rtf("Die deutsche Fassung verwendet die .lip-Dateien (Mundbewegungen) der englischen Fassung: "
              "Sie passen nicht zur deutschen Synchronisation.") + "\\par\\par\n"
        + rtf("Dieser Mod ersetzt %s .lip-Dateien, neu berechnet aus den deutschen Sprachaufnahmen, "
              "für das ganze Spiel: Peragus, Ebon Hawk und Gefährten, Telos, Nar Shaddaa, Dantooine, "
              "Dxun, Onderon, Korriban, Malachor." % nombre(len(lips))) + "\\par\\par\n"
        "{\\b " + rtf("ACHTUNG: NUR für die deutsch synchronisierte Fassung.") + "} "
        + rtf("Nicht auf der englischen Fassung installieren.") + "\\par\\par\n"
        + rtf("Kompatibel mit TSLRCM. Als Letztes installieren (nach Mods mit .lip-Dateien).") + "\\par\n}")
open(os.path.join(tpd, "info.rtf"), "w", encoding="cp1252", newline="\r\n").write(info)

cpt = {k: 0 for k, _ in REGIONS}
for n in lips:
    for k, _ in REGIONS:
        if n[0] in k: cpt[k] += 1
largeur = 44
reg = "\n".join("  " + lab + " " + "." * (largeur - len(lab) - len(nombre(cpt[k]))) + " " + nombre(cpt[k])
                for k, lab in REGIONS)
for f, enc in (("LIESMICH.txt", "utf-8-sig"), ("README_EN.txt", "utf-8-sig")):
    t = open(os.path.join(ICI, "modele", f), encoding="utf-8").read().replace("\r\n", "\n")
    t = t.replace("{N}", nombre(len(lips)) if f.startswith("LIES") else f"{len(lips):,}").replace("{REGIONEN}", reg)
    open(os.path.join(PAQ, f), "w", encoding=enc, newline="\r\n").write(t)
shutil.copyfile(os.path.join(ICI, "HoloPatcher.exe"), os.path.join(PAQ, "HoloPatcher.exe"))
shutil.copyfile(os.path.join(ICI, "synchro_DE.py"), os.path.join(PAQ, "outils", "synchro_DE.py"))

if os.path.exists(ZIP): os.remove(ZIP)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for r, d, fs in os.walk(PAQ):
        for f in sorted(fs):
            p = os.path.join(r, f); z.write(p, os.path.relpath(p, os.path.dirname(PAQ)).replace("\\", "/"))
# controle : relire le zip
z = zipfile.ZipFile(ZIP); bad = z.testzip(); ent = z.namelist()
nb_lip = sum(1 for e in ent if e.endswith(".lip"))
racines = {e.split("/")[0] for e in ent}
# empreinte pour le manifeste : outils + 38 .lip repartis
ech = [lips[i * len(lips) // 38] for i in range(38)]
emp = [["outils/synchro_DE.py", os.path.getsize(os.path.join(PAQ, "outils", "synchro_DE.py"))]]
emp += [["tslpatchdata/" + n, os.path.getsize(os.path.join(tpd, n))] for n in ech]
emp.append(["tslpatchdata/changes.ini", os.path.getsize(os.path.join(tpd, "changes.ini"))])
json.dump({"nom": NOM, "empreinte": emp, "total": len(lips) + 2, "regions": cpt},
          open(os.path.join(ICI, "paquet_manifeste_DE.json"), "w", encoding="utf-8"), indent=1)
h = hashlib.sha256(open(ZIP, "rb").read()).hexdigest()
rap = (f"Zip : {ZIP}\nTaille : {os.path.getsize(ZIP)} octets\nSHA256 : {h}\nEntrees : {len(ent)}\n"
       f"Lip dans le zip : {nb_lip} (attendu {len(lips)})\nRacine(s) : {sorted(racines)}\n"
       f"Lip vides (bouche fermee) : {len(vides)} {vides}\n"
       f"Test d'integrite : {'OK' if bad is None else 'ERREUR ' + bad}\nRegions : {cpt}\n")
open(os.path.join(ICI, "rapport_paquet_DE.txt"), "w", encoding="utf-8").write(rap)
print(rap)
