"""Chute mesuree (Alcias01200, 22/12 : « une humeur plus qu'une deformation ») : on part de la texture claire et on n'y reporte que
les assombrissements du degre obscur (cernes, veines, levres), jamais de paleur ; les yeux viennent du degre obscur.
teint_humeur.py degre entree_obscure_sans_cou.png sortie.png"""
import sys, numpy as np
from PIL import Image, ImageFilter
k=int(sys.argv[1]); src,dst=sys.argv[2],sys.argv[3]
o=np.asarray(Image.open(r"D:/CerveauIA/travaux/revan_k1/revan_v5_sans_cou.png").convert("RGB")).astype(float)
d=np.asarray(Image.open(src).convert("RGB")).astype(float)
lo=o.mean(-1,keepdims=True); ld=d.mean(-1,keepdims=True)
r=np.clip(ld/np.maximum(lo,1),0.35,1.0)                    # seulement ce qui assombrit
r=np.asarray(Image.fromarray((r[...,0]*255).astype("uint8")).filter(ImageFilter.GaussianBlur(1))).astype(float)[...,None]/255
rs=np.asarray(Image.fromarray((r[...,0]*255).astype('uint8')).filter(ImageFilter.GaussianBlur(10))).astype(float)[...,None]/255
yy=np.arange(o.shape[0])[:,None,None]; jm=np.zeros(o.shape[:2]); jm[790:1060,170:560]=1; joue=(np.asarray(Image.fromarray((jm*255).astype('uint8')).filter(ImageFilter.GaussianBlur(30))).astype(float)/255)[...,None]   # joue sur la texture (sous la cerne)   # sous les yeux : veines fines adoucies (craquelures)
r=1-(1-r)*(1-.8*joue)   # joues : on retire veines et taches, les cernes restent
out=o*r
g=out.mean(-1,keepdims=True); des=0.   # Alcias01200 22/12 : plus aucune perte de couleur  # a peine plus terne
out=out*(1-des)+g*des
yeux=np.zeros(o.shape[:2]); yeux[1030:1165,1230:1385]=1      # zone de l'oeil : on garde l'oeil du degre obscur (jaune aux degres 3 et 4)
yeux=np.asarray(Image.fromarray((yeux*255).astype("uint8")).filter(ImageFilter.GaussianBlur(6))).astype(float)[...,None]/255
out=out*(1-yeux)+d*yeux
Image.fromarray(np.clip(out,0,255).astype("uint8")).save(dst); print("ok",k)
