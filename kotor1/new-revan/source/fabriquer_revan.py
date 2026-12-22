"""Assemble le mod Revan (nouvelle tete masculine de KOTOR 1, choisie a la creation) et l'essaie sur deux copies de tables :
jeu nu (swkotor_tests) et tables du build (swkotor_2212). N'ecrit rien dans aucun jeu. fabriquer_revan.py dossier_essai"""
import hashlib, shutil, sys
from pathlib import Path
from PIL import Image
from pykotor.extract.installation import Installation, SearchLocation as L
from pykotor.resource.type import ResourceType as T
from pykotor.resource.formats.twoda import read_2da
from pykotor.tslpatcher.patcher import ModInstaller
B=Path(r"D:\CerveauIA\travaux\revan_k1"); G=Path(r"D:\SteamLibrary\steamapps\common\swkotor_tests"); GB=Path(r"D:\SteamLibrary\steamapps\common\swkotor_2212")
M=B/"mod_revan"; D=M/"tslpatchdata"; shutil.rmtree(M,ignore_errors=True); D.mkdir(parents=True)
mdl=(B/"m10.mdl").read_bytes(); print("PMHC02 dans le modele :",mdl.count(b"PMHC02"),mdl.count(b"pmhc02"))
(D/"PMHX01.mdl").write_bytes(mdl.replace(b"PMHC02",b"PMHX01").replace(b"pmhc02",b"pmhx01")); shutil.copy2(B/"m10.mdx",D/"PMHX01.mdx")
tex={"PMHX01":"revan_v5","PMHX01D1":"revan_v5_d1","PMHX01D2":"revan_v5_d2","PMHX01D3":"revan_v5_d3","PMHX01D":"revan_v5_d4"}
for n,s in tex.items(): Image.open(B/f"{s}.png").convert("RGB").save(D/f"{n}.tga")
po={"po_pmhx1":"vignette_revan_v1_net","po_pmhx1d1":"vignette_obscur_1_net","po_pmhx1d2":"vignette_obscur_2_net","po_pmhx1d3":"vignette_obscur_3_net","po_pmhx1d":"vignette_obscur_4_net"}
for n,s in po.items(): Image.open(B/f"{s}.png").convert("RGB").resize((1024,1024),Image.LANCZOS).save(D/f"{n}.tga")
TAB=("heads","appearance","portraits"); I=Installation(G)
for t in TAB: (D/f"{t}.2da").write_bytes(I.resource(t,T.TwoDA,[L.CHITIN]).data)
F=["PMHX01.mdl","PMHX01.mdx"]+[f"{n}.tga" for n in tex]+[f"{n}.tga" for n in po]
tailles="".join(f"CopyRow{k}=revan_{n}\n" for k,n in enumerate(("sml","med","lrg")))
lignes="".join(f"[revan_{n}]\nRowIndex={169+k}\nExclusiveColumn=label\nlabel=P_MAL_X_{n.upper()}_01\nnormalhead=2DAMEMORY1\n2DAMEMORY{k+2}=RowIndex\n" for k,n in enumerate(("sml","med","lrg")))
ini=f"""[Settings]
FileExists=1
WindowCaption=New Revan: Warrior and Strategist
ConfirmMessage=N/A
LogLevel=3
InstallerMode=1
BackupFiles=1
PlaintextLog=1
LookupGameFolder=0
LookupGameNumber=1
SaveProcessedScripts=0

[TLKList]

[InstallList]
install_folder0=override

[install_folder0]
{chr(10).join(f"Replace{i}={f}" for i,f in enumerate(F))}

[2DAList]
Table0=heads.2da
Table1=appearance.2da
Table2=portraits.2da

[heads.2da]
AddRow0=revan_head
[revan_head]
ExclusiveColumn=head
head=PMHX01
headtexe=PMHX01D1
headtexve=PMHX01D2
headtexvve=PMHX01D3
headtexvvve=PMHX01D
2DAMEMORY1=RowIndex

[appearance.2da]
{tailles}{lignes}
[portraits.2da]
AddRow0=revan_portrait
[revan_portrait]
ExclusiveColumn=baseresref
baseresref=po_pmhx1
sex=0
appearancenumber=2DAMEMORY3
race=6
plot=0
appearance_s=2DAMEMORY2
appearance_l=2DAMEMORY4
forpc=1
baseresrefe=po_pmhx1d1
baseresrefve=po_pmhx1d2
baseresrefvve=po_pmhx1d3
baseresrefvvve=po_pmhx1d

[GFFList]

[CompileList]

[SSFList]
"""
(D/"changes.ini").write_bytes(ini.replace("\n","\r\n").encode("cp1252"))
h=lambda b:hashlib.sha256(b).hexdigest()[:12]; avant={t:h((GB/f"Override/{t}.2da").read_bytes()) for t in ("heads","appearance")}
W=Path(sys.argv[1])/"essai_revan"; shutil.rmtree(W,ignore_errors=True)
for nom,src in (("jeu_nu",None),("tables_du_build",GB/"Override")):
    J=W/nom; (J/"override").mkdir(parents=True); (J/"modules").mkdir(); (J/"data").mkdir()
    for f in ("chitin.key","dialog.tlk","swkotor.exe"): shutil.copy2(G/f,J/f)
    if src:
        for t in TAB:
            if (src/f"{t}.2da").exists(): shutil.copy2(src/f"{t}.2da",J/"override")
    m2=W/("mod_"+nom); shutil.copytree(M,m2)
    for passe in (1,2):
        x=ModInstaller(m2/"tslpatchdata",J,m2/"tslpatchdata/changes.ini"); x.install(); lg=x.log; print(f"== {nom}, passe {passe} : erreurs",[e.message for e in lg.errors],"avertissements",[e.message for e in lg.warnings][:3])
    for t in TAB:
        a=read_2da(((src/f"{t}.2da") if src and (src/f"{t}.2da").exists() else D/f"{t}.2da").read_bytes()); b=read_2da((J/"override"/f"{t}.2da").read_bytes()); ra,rb=list(a),list(b); Hh=a.get_headers()
        print(t,len(ra),"->",len(rb),"anciennes lignes changees",sum(x.get_string(c)!=y.get_string(c) for x,y in zip(ra,rb) for c in Hh),[{c:y.get_string(c) for c in Hh if y.get_string(c) and c in ("label","normalhead","modela","head","headtexe","headtexve","headtexvve","headtexvvve",*(Hh if t=="portraits" else []))} for y in rb[len(ra):]])
    print("fichiers conformes",all((J/"override"/f).read_bytes()==(D/f).read_bytes() for f in F))
print("vrai jeu intact",avant=={t:h((GB/f"Override/{t}.2da").read_bytes()) for t in ("heads","appearance")},"| taille du mod",sum(p.stat().st_size for p in D.iterdir())//2**20,"Mo")
