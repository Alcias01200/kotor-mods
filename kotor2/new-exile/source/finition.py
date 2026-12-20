"""Finitions v1.1 : ombre de machoire adoucie (de profil elle faisait barbe naissante) et trait au coin de la bouche efface. age/pour_le_jeu -> age/v11"""
import sys, shutil, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G
R=Path(r"D:\CerveauIA\travaux\portrait_exilee"); S=R/"age/pour_le_jeu"; D=R/"age/v11"; D.mkdir(exist_ok=True); N=2048; sys.path.insert(0,str(R))
w=np.asarray(Image.open(R/"tete_B/masque_cheveux.png")).astype(float)/255; Y,X=np.mgrid[0:N,0:N].astype(float)
def flouN(a,m,r): d=G(m,r)+1e-4; return np.stack([G(a[...,c]*m,r)/d for c in range(3)],-1)
def poly(p,r): im=Image.new("L",(N,N),0); ImageDraw.Draw(im).polygon(p,fill=255); return G(np.asarray(im).astype(float)/255,r)
mach=poly([(60,1330),(330,1300),(520,1200),(640,1080),(760,1000),(860,1080),(900,1180),(900,1400),(700,1480),(300,1500),(60,1480)],38)
mach*=1-np.clip(G(((X>690)&(Y>1120)).astype(float),16)*1.6,0,1); mach[(X>705)&(Y>1130)]=0   # le disque sombre (x 715-900, y 1180-1400) est l'INTERIEUR DES NARINES : ne pas y toucher
for n,k in (("PFHX01",.8),("PFHX01D1",.7),("PFHX01D2",.4),("PFHX01D3",.25)):
    s=Image.open(S/f"{n}.tga"); a=np.asarray(s.convert("RGB")).astype(float)/255; peau=(w<.1)&(a.max(-1)>.12)
    cible=np.median(a[1000:1120,430:560].reshape(-1,3),0); bas=flouN(a,peau.astype(float),26); L=lambda v:(v@[.3,.59,.11])
    g=np.clip(L(cible)*.97/np.clip(L(bas),.05,None),1,2.2); teinte=cible/L(cible); m=(mach*(w<.1)*k)[...,None]
    clair=a*(1+(g[...,None]-1)); lc=L(clair)[...,None]; clair=clair*.5+lc*teinte*.5; b=a*(1-m*(g[...,None]>1.0))+clair*m*(g[...,None]>1.0)
    # trait clair : la facette du coin des levres (triangle 81 du modele) est tournee vers le haut et prend la lumiere ; on assombrit sa peau pour compenser
    c=G(np.maximum(poly([(196,1156),(371,1168),(371,1171),(196,1180)],.1),0),2.2)*np.clip((X-185)/40,0,1); b=b*(1-c[...,None]*np.array([.09,.12,.12]))
    o=Image.fromarray((np.clip(b,0,1)*255).round().astype("uint8")).convert("RGBA"); o.putalpha(s.split()[3]); o.save(D/f"{n}.tga")
shutil.copy2(S/"po_pexile0.tga",D)
from apercu3d import lire,rendu
M=lire(R/"tete_M/m09f.mdl"); o=Image.new("RGB",(2400,1600))
for j,d in enumerate((S,D)):
    x=np.asarray(Image.open(d/"PFHX01.tga").convert("RGBA")).astype(float)/255; o.paste(Image.open(d/"PFHX01.tga").convert("RGB").crop((0,900,960,1540)).resize((600,400)),(1800,800*j))
    for i,an in enumerate((0,35,90)): o.paste(rendu(M,x,an,1500,1).crop((350,250,1150,1300)).resize((600,788),Image.LANCZOS),(600*i,800*j))
    x=np.asarray(Image.open(d/"PFHX01D2.tga").convert("RGBA")).astype(float)/255; o.paste(rendu(M,x,90,800,1).resize((400,400)),(1900,400+800*j))
o.save(R/"age/r5.png")
z=Image.new("RGB",(1800,1200))
for j,d in enumerate((S,D)):
    x=np.asarray(Image.open(d/"PFHX01.tga").convert("RGBA")).astype(float)/255
    for i,(an,b) in enumerate(((0,(1150,1400,1750,2000)),(35,(1350,1400,1950,2000)),(60,(1200,1300,1800,1900)))): z.paste(rendu(M,x,an,3000,1).crop(b),(600*i,600*j))
z.save(R/"age/r6.png"); a,b=[np.asarray(Image.open(d/"PFHX01.tga").convert("RGB")).astype(int) for d in (S,D)]; print("narines changees :",np.abs(a-b)[1130:1420,706:960].max())
