"""Prolonge la barbe sous la machoire jusqu'a la naissance du cou (remarque de Alcias01200, 22/12).
Carte de la texture 2048 : la peau juste sous la bande de cheveux (x 200-1250) est le dessous de la machoire ;
plus bas, le cou (x 600-800 cote, 1000-1250 gorge). barbe_cou.py entree.png sortie.png"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
src,dst=sys.argv[1],sys.argv[2]
L=np.asarray(Image.open(r"D:/CerveauIA/travaux/revan_k1/revan_v5.png").convert("L")).astype(float)
a=np.asarray(Image.open(src).convert("RGB")).astype(float); N=a.shape[0]
alpha=np.load(r"D:/CerveauIA/travaux/revan_k1/carte_barbe_cou.npy").astype(float).clip(0,1)
for x in range(0,1165):                                  # la ou la barbe du visage existe deja (au-dessus de la bande de cheveux) : rien
    sombre=np.where(L[1300:1900,x]<85)[0]
    alpha[:1300+(sombre.max()+1 if len(sombre) else 0),x]=0
peau=np.clip((L-95)/30,0,1)*(L<240); alpha*=peau
rng=np.random.default_rng(2026)
bruit=np.asarray(Image.fromarray((rng.random((N//24,N//24))*255).astype("uint8")).resize((N,N),Image.BICUBIC)).astype(float)/255
alpha=np.asarray(Image.fromarray((alpha*255).astype("uint8")).filter(ImageFilter.GaussianBlur(10))).astype(float)/255
alpha=np.clip(alpha*(0.7+0.6*bruit),0,1)
# poils : traits courts, comme la barbe de la joue
poils=Image.new("L",(N,N),0); d=ImageDraw.Draw(poils)
ys,xs=np.nonzero(alpha>0.03)
k=rng.choice(len(ys),size=min(len(ys),int(alpha.sum()*0.06)),replace=False)
for y,x in zip(ys[k],xs[k]):
    if rng.random()>alpha[y,x]: continue
    ang=rng.normal(1.9,0.5); l=rng.uniform(5,11)
    d.line((x,y,x+np.cos(ang)*l,y+np.sin(ang)*l),fill=int(150+100*rng.random()),width=2)
pm=np.asarray(poils.filter(ImageFilter.GaussianBlur(0.7))).astype(float)[...,None]/255
A=alpha[...,None]
couleur=np.array([55,40,35.])
out=a*(1-0.12*A)                                         # leger voile de barbe
out=out*(1-pm*0.7)+couleur*(pm*0.7)
Image.fromarray(np.clip(out,0,255).astype("uint8")).save(dst); print("ok",len(k))
