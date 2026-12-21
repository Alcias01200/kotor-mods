"""Exilee v1.2 : vieillissement adouci (Alcias01200, 21/12 : le degre 2 est trop marque en jeu ; une Jedi dans toute sa plenitude, belle). Variantes A et B -> age/beaute/<X>/PFHX01.tga, finitions v1.1 comprises."""
import sys
from pathlib import Path
A0=Path(r"D:\CerveauIA\travaux\portrait_exilee\age"); t=(A0/"age3.py").read_text("utf-8-sig"); exec(compile(t[:t.index('for nom,q,c in (("a1"')],"age3","exec"))
ft=(A0/"finition.py").read_text("utf-8-sig"); ft=ft[:ft.index("shutil.copy2(S/")].replace('for n,k in (("PFHX01",.8),("PFHX01D1",.7),("PFHX01D2",.4),("PFHX01D3",.25))','for n,k in (("PFHX01",.8),)')
# grain et modele de la retouche, puis force de chaque marque par rapport au degre 2 (1.0)
V={"A":dict(fin=.22,moy=.18,front=.0,lion=.0,oie=.30,poche=.22,poche2=.0,sillon=.22,amer=.0,cerne=.10,teint=.10,grain=.5),
   "B":dict(fin=.40,moy=.35,front=.28,lion=.12,oie=.50,poche=.42,poche2=.15,sillon=.42,amer=.15,cerne=.28,teint=.35,grain=.7)}
for nom,v in V.items():
    f=np.ones((K,K,3)); f*=1+(fin-1)*(m*v["fin"])[...,None]; f*=1+(moy-1)*(m*v["moy"]*.9)[...,None]
    for n,tr,k,tt in (("front",front,.17,(.7,1,1.05)),("lion",lion,.17,(.7,1,1.05)),("oie",oie,.20,(.7,1,1.05)),("poche",poche,.19,(.75,1.05,.95)),("poche2",poche2,.12,(.8,1.05,.95)),("sillon",sillon,.16,(.7,1,1.05)),("amer",amer,.13,(.7,1,1.05)),("cerne",cerne,.17,(.95,1.1,.80))): f*=1-(np.clip(tr,0,1)*k*v[n])[...,None]*np.array(tt)
    P=pose(f); a=b*(1+(P-1)*poids[...,None]); L=(a@[.3,.59,.11])[...,None]; c=v["teint"]
    j=(pose(joue[...,None])[...,0]*poids*.30*c)[...,None]; a=a*(1-j)+L*np.array([1.17,.965,.85])*j
    YY,XX=np.mgrid[0:N,0:N]; le=np.exp(-(((XX/262)**2+((YY-1180)/100)**2)**2.5))[...,None]*.30*c; a=a*(1-le)+L*np.array([1.32,.89,.83])*le
    a=a*(1+(g*peau*.013*v["grain"])[...,None])
    B1=A/"beaute"/("brut_"+nom); D1=A/"beaute"/nom; B1.mkdir(parents=True,exist_ok=True); D1.mkdir(exist_ok=True)
    o=Image.fromarray((np.clip(a,0,1)*255).round().astype("uint8")).convert("RGBA"); o.putalpha(al); o.save(B1/"PFHX01.tga")
    e={"__name__":"fin"}; exec(compile(ft.replace('S=R/"age/pour_le_jeu"; D=R/"age/v11"',f'S=R/"age/beaute/brut_{nom}"; D=R/"age/beaute/{nom}"'),"finition","exec"),e); assert (D1/"PFHX01.tga").is_file()
sys.path.insert(0,str(R)); from apercu3d import lire,rendu
from PIL import ImageFont
M=lire(R/"tete_M/m09f.mdl"); T=[("1.0.1 (jeune)",R/"pour_le_jeu/PFHX01.tga"),("A - Épanouie",A/"beaute/A/PFHX01.tga"),("B - Adoucie",A/"beaute/B/PFHX01.tga"),("1.1 (actuelle)",A/"v11/PFHX01.tga")]
o=Image.new("RGB",(2480,1510),(30,26,23)); d=ImageDraw.Draw(o); fo=ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf",38)
for i,(n,p) in enumerate(T):
    x=np.asarray(Image.open(p).convert("RGBA")).astype(float)/255; d.text((620*i+310,35),n,font=fo,fill=(240,230,215),anchor="mm")
    for r,(an,cx) in enumerate(((0,750),(35,760))): o.paste(rendu(M,x,an,1500,1).crop((cx-310,200,cx+310,920)),(620*i,70+720*r))
o.save(A/"beaute/choix_beaute.png"); print("ok")
