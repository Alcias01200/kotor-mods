"""Exilee v1.2 "Epanouie" (choix A de Alcias01200, 21/12) : trois stades obscurs et portrait assortis au visage clair A. -> age/v12"""
import sys, shutil
from pathlib import Path
A0=Path(r"D:\CerveauIA\travaux\portrait_exilee\age"); t=(A0/"age_obscur.py").read_text("utf-8-sig"); exec(compile(t[:t.index("# Version choisie par Alcias01200")],"obscur","exec"))
B1=A/"beaute/brut_v12"; D1=A/"v12"; B1.mkdir(parents=True,exist_ok=True); D1.mkdir(exist_ok=True)
for nom,q in (("PFHX01D1",.20),("PFHX01D2",.14),("PFHX01D3",.12)):
    s=Image.open(R/f"pour_le_jeu/{nom}.tga"); a0=np.asarray(s.convert("RGB")).astype(float)/255
    f=np.ones((K,K,3)); f*=1+(fin-1)*(m*q)[...,None]; f*=1+(moy-1)*(m*q*.6)[...,None]
    for tr,k in ((oie,.22*.30),(poche,.17*.22),(sillon,.18*.22)): f*=1-(np.clip(tr,0,1)*k)[...,None]
    P=pose(f); P=P.mean(-1,keepdims=True)*.7+P*.3; a=a0*(1+(P-1)*poids[...,None])*(1+(g*peau*.006)[...,None])
    o=Image.fromarray((np.clip(a,0,1)*255).round().astype("uint8")).convert("RGBA"); o.putalpha(s.split()[3]); o.save(B1/f"{nom}.tga")
ft=(A0/"finition.py").read_text("utf-8-sig"); ft=ft[:ft.index("shutil.copy2(S/")].replace('(("PFHX01",.8),','(').replace('S=R/"age/pour_le_jeu"; D=R/"age/v11"','S=R/"age/beaute/brut_v12"; D=R/"age/v12"')
exec(compile(ft,"finition","exec"),{"__name__":"fin"}); shutil.copy2(A/"beaute/A/PFHX01.tga",D1/"PFHX01.tga")
a=Image.open(R/"F0.png").convert("RGB"); p=Image.blend(a,Image.open(r"D:\CerveauIA\invites\image\essais\retouche_00036_.png").convert("RGB"),.15); p.save(D1/"po_pexile0.tga")
for n in ("PFHX01","PFHX01D1","PFHX01D2","PFHX01D3","po_pexile0"):
    u,v=(D1/f"{n}.tga"),(A/f"v11/{n}.tga"); assert u.stat().st_size==v.stat().st_size and u.read_bytes()[:18]==v.read_bytes()[:18],n
sys.path.insert(0,str(R)); from apercu3d import lire,rendu
from PIL import ImageFont
M=lire(R/"tete_M/m09f.mdl"); o=Image.new("RGB",(2480,1510),(30,26,23)); d=ImageDraw.Draw(o); fo=ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf",34)
for i,n in enumerate(("PFHX01","PFHX01D1","PFHX01D2","PFHX01D3")):
    d.text((620*i+310,35),("Claire","Obscur 1","Obscur 2","Obscur 3")[i]+" (haut : 1.1, bas : Épanouie)",font=fo,fill=(240,230,215),anchor="mm")
    for r,q in enumerate(("v11","v12")):
        x=np.asarray(Image.open(A/q/f"{n}.tga").convert("RGBA")).astype(float)/255; o.paste(rendu(M,x,0,1500,1).crop((440,200,1060,920)),(620*i,70+720*r))
o.save(A/"beaute/controle_stades.png")
o=Image.new("RGB",(1800,900))
for i,q in enumerate(("v11","v12")): o.paste(Image.open(A/q/"po_pexile0.tga").convert("RGB").resize((900,900),Image.LANCZOS),(900*i,0))
o.save(A/"beaute/controle_portrait.png"); print("ok")
