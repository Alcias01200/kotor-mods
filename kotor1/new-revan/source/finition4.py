"""Finitions sur PMHC4 : cheveux brun fonce (detectes a la couleur, pas au maillage), barbe de trois jours dessinee par calcul
dans la zone du bas du visage reperee sur la vue de face. finition4.py entree.png sortie.png"""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
R=Path(r"D:\CerveauIA\travaux\revan_k1")
a=np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float); N=a.shape[0]
c=np.load(R/"carte4.npz"); FX,FY,W,pc=c["FX"],c["FY"],c["W"],c["pc"]
orig=np.asarray(Image.open(R/"base/PMHC04.png").convert("RGB").resize((N,N),Image.BICUBIC)).astype(float)
lum=orig.mean(-1); sat=(orig.max(-1)-orig.min(-1))/np.maximum(orig.max(-1),1)
# cheveux : sombres dans la texture d'origine (la peau y est claire)
h=np.clip((125-lum)/35,0,1)
ex=pc[:2,0].mean(); ey=pc[:2,1].mean(); my=pc[2,1]; dy=my-ey; dx=abs(pc[0,0]-pc[1,0])
visage=(FX>=0)&(np.abs(FX-ex)<1.05*dx)&(FY>ey-.55*dy)&(FY<my+1.15*dy)&(W>.2)
oreille=(FX>=0)&(FY>ey-.45*dy)&(FY<my+.2*dy)&(np.abs(FX-ex)>.95*dx)&(np.abs(FX-ex)<1.7*dx)
h=h*(~visage)*np.maximum(c["C"].astype(float),(~oreille)&c["H"])   # les yeux (autres mailles) ne sont jamais touches   # partout sauf le visage et les oreilles (la maille des cheveux toujours)
h=np.asarray(Image.fromarray((h*255).astype("uint8")).filter(ImageFilter.GaussianBlur(2))).astype(float)/255
g=a.mean(-1,keepdims=True); brun=np.clip(g*0.72,0,255)*np.array([1.0,.80,.70])/0.9
out=a*(1-h[...,None])+brun*h[...,None]
# barbe : sous le nez et sur la machoire (coordonnees de la vue de face), levres exclues
u=(FX-ex)/dx; v=(FY-ey)/dy      # v=0 aux yeux, v=1 a la bouche
barbe=np.clip((v-.5)/.3,0,1)*np.clip((1.75-v)/.15,0,1)*np.clip((1.0-np.abs(u))/.2,0,1)*np.clip((W-.3)/.2,0,1)*(FX>=0)
barbe*=1-np.exp(-((v-1.0)/.09)**2-(u/.48)**4)          # levres
barbe*=1-np.exp(-((v-.62)/.07)**2-(u/.22)**4)*.6        # sous les narines, plus leger
barbe=np.asarray(Image.fromarray((np.clip(barbe,0,1)*255).astype("uint8")).filter(ImageFilter.GaussianBlur(10))).astype(float)/255
rng=np.random.default_rng(2026); pts=(rng.random((N,N))<.10).astype(float)
pts=np.asarray(Image.fromarray((pts*255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.1))).astype(float)/255
d=np.clip(pts*2.2,0,1)*barbe
ombre=0.07*barbe
out=out*(1-ombre[...,None]); out=out*(1-d[...,None]*.65)+np.array([40,30,25.])*d[...,None]*.65
Image.fromarray(np.clip(out,0,255).astype("uint8")).save(sys.argv[2]); print("ok")
