"""Assemble le mod separe (19e visage feminin) et l'essaie sur deux copies : jeu nu, et tables du jeu de Alcias01200 avant nos essais. N'ecrit rien dans le vrai jeu."""
import hashlib, shutil, sys, tempfile
from pathlib import Path
from PIL import Image
from pykotor.extract.installation import Installation, SearchLocation as L
from pykotor.resource.type import ResourceType as T
from pykotor.resource.formats.twoda import read_2da, write_2da
from pykotor.tslpatcher.patcher import ModInstaller
B = Path(r"D:\CerveauIA\travaux\portrait_exilee"); Q = B / "tete_M"; G = Path(r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II"); M = B / "mod_nouvelle_exilee"; D = M / "tslpatchdata"; D.mkdir(parents=True, exist_ok=True)
(D / "PFHX01.mdl").write_bytes((Q / "m09f.mdl").read_bytes().replace(b"PFHC03", b"PFHX01")); shutil.copy2(Q / "m09f.mdx", D / "PFHX01.mdx"); shutil.copy2(Q / "v9.tga", D / "PFHX01.tga")
for k in (1, 2, 3): shutil.copy2(Q / f"d{k}.tga", D / f"PFHX01D{k}.tga")
for k in range(4): Image.open(B / f"F{k}.png").convert("RGB").save(D / f"po_pexile{k}.tga")
TAB = ("heads", "appearance", "portraits"); I = Installation(G)
for t in TAB: (D / f"{t}.2da").write_bytes(I.resource(t, T.TwoDA, [L.CHITIN]).data)
F = ["PFHX01.mdl", "PFHX01.mdx", "PFHX01.tga", "PFHX01D1.tga", "PFHX01D2.tga", "PFHX01D3.tga"] + [f"po_pexile{k}.tga" for k in range(4)]
tailles = "".join(f"CopyRow{k}=exile_{n}\n" for k, n in enumerate(("sml", "med", "lrg"))); lignes = "".join(f"[exile_{n}]\nRowIndex={133+k}\nExclusiveColumn=label\nlabel=P_FEM_X_{n.upper()}_01\nnormalhead=2DAMEMORY1\nbackuphead=39\n2DAMEMORY{k+2}=RowIndex\n" for k, n in enumerate(("sml", "med", "lrg")))
ini = f"""[Settings]
FileExists=1
WindowCaption=Nouvelle Exilee / New Exile
ConfirmMessage=N/A
LogLevel=3
InstallerMode=1
BackupFiles=1
PlaintextLog=1
LookupGameFolder=0
LookupGameNumber=2
SaveProcessedScripts=0

[TLKList]

[InstallList]
install_folder0=override

[install_folder0]
{chr(10).join(f"Replace{i}={f}" for i, f in enumerate(F))}

[2DAList]
Table0=heads.2da
Table1=appearance.2da
Table2=portraits.2da

[heads.2da]
AddRow0=exile_head
[exile_head]
ExclusiveColumn=head
head=PFHX01
alttexture=PFHX01
headtexe=PFHX01D1
headtexve=PFHX01D2
headtexvve=PFHX01D2
headtexvvve=PFHX01D3
2DAMEMORY1=RowIndex

[appearance.2da]
{tailles}{lignes}
[portraits.2da]
AddRow0=exile_portrait
[exile_portrait]
ExclusiveColumn=baseresref
baseresref=po_pexile0
sex=1
appearancenumber=2DAMEMORY3
race=6
plot=0
appearance_s=2DAMEMORY2
appearance_l=2DAMEMORY4
forpc=1
baseresrefe=po_pexile1
baseresrefve=po_pexile2
baseresrefvve=po_pexile2
baseresrefvvve=po_pexile3

[GFFList]

[CompileList]

[SSFList]
"""
(D / "changes.ini").write_bytes(ini.replace("\n", "\r\n").encode("cp1252"))
h = lambda b: hashlib.sha256(b).hexdigest()[:12]; avant = {t: h((G / f"Override/{t}.2da").read_bytes()) for t in TAB}
K = Path(r"D:\CerveauIA\sauvegardes\2026-12-18_kotor2_avant_nouvelle_tete"); W = Path(sys.argv[1]) / "essai19"
shutil.rmtree(W, ignore_errors=True)
for nom, src in (("jeu nu", None), ("jeu de Alcias01200", K)):
    J = W / nom.replace(" ", "_"); (J / "override").mkdir(parents=True); (J / "modules").mkdir(); (J / "data").mkdir()
    for f in ("chitin.key", "dialog.tlk", "swkotor2.exe"): shutil.copy2(G / f, J / f)
    for t in TAB:
        if src: shutil.copy2(src / f"{t}.2da", J / "override")
    m2 = W / ("mod_" + J.name); shutil.copytree(M, m2)
    for passe in (1, 2):
        x = ModInstaller(m2 / "tslpatchdata", J, m2 / "tslpatchdata/changes.ini"); x.install(); lg = x.log; print(f"== {nom}, passe {passe} : erreurs", [e.message for e in lg.errors], "avertissements", [e.message for e in lg.warnings])
    for t in TAB:
        a = read_2da((src or D).joinpath(f"{t}.2da").read_bytes()); b = read_2da((J / "override" / f"{t}.2da").read_bytes()); ra, rb = list(a), list(b); H = a.get_headers()
        print(t, len(ra), "->", len(rb), "anciennes lignes changees", sum(x.get_string(c) != y.get_string(c) for x, y in zip(ra, rb) for c in H), "etiquettes", b.get_labels()[len(ra):], [{c: y.get_string(c) for c in H if y.get_string(c) and c in ("label", "normalhead", "backuphead", "modela", "head", "alttexture", "headtexe", "headtexve", "headtexvve", "headtexvvve", *(H if t == "portraits" else []))} for y in rb[len(ra):]])
    print("fichiers conformes", all((J / "override" / f).read_bytes() == (D / f).read_bytes() for f in F))
print("vrai jeu intact", avant == {t: h((G / f"Override/{t}.2da").read_bytes()) for t in TAB}, "| taille du mod", sum(p.stat().st_size for p in D.iterdir())//2**20, "Mo")
E = {h(p.read_bytes()) for p in Path(r"D:\000_Mods Kotor 2\45_Restauration PFHC03").rglob("*") if p.is_file()}; print("fichier identique a un fichier d'Effixian :", [p.name for p in D.iterdir() if h(p.read_bytes()) in E])
