"""Rapproche le teint des degres obscurs de celui du corps (remarque de Alcias01200 en jeu, 22/12 : visage gris-blanc, bras hales).
On garde la luminosite et les marques colorees (cernes rouges, yeux jaunes, veines), on rend a la peau grise une partie de la couleur d'origine,
et le bas du cou revient au teint d'origine pour se raccorder au corps. teint_obscur.py degre(1-4) entree.png sortie.png"""
import sys, numpy as np
from PIL import Image, ImageFilter
k=int(sys.argv[1]); src,dst=sys.argv[2],sys.argv[3]
o=np.asarray(Image.open(r"D:/CerveauIA/travaux/revan_k1/revan_v5_sans_cou.png").convert("RGB")).astype(float)
d=np.asarray(Image.open(src).convert("RGB")).astype(float); N=d.shape[0]
lo=o.mean(-1,keepdims=True); ld=d.mean(-1,keepdims=True)
sat=(d.max(-1)-d.min(-1))/np.maximum(d.max(-1),1)
gris=np.clip(1-(sat-.06)/.14,0,1)[...,None]                       # peau devenue grise ; les marques colorees gardent leur couleur
peau=(np.clip((lo-90)/30,0,1))                                    # pas les cheveux
chroma=o/np.maximum(lo,1)
c={1:1.,2:1.,3:1.,4:1.}[k]   # Alcias01200 22/12 : chute mesuree, teint presque naturel                                     # part de couleur d'origine rendue
L=ld*(1-.8)+lo*.8                                               # un peu moins blafard
cible=L*chroma
w=gris*peau*c
out=d*(1-w)+cible*w
# bas du cou : retour progressif au teint d'origine (raccord avec le corps sous le col)
yy=np.arange(N)[:,None,None]; bas=np.clip((yy-1780)/220,0,1)*(np.arange(N)[None,:,None]<1300)*peau
out=out*(1-bas*.8)+(L*chroma)*(bas*.8)
Image.fromarray(np.clip(out,0,255).astype("uint8")).save(dst); print("ok",k)
