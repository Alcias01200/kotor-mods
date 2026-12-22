"""Cote obscur de la tete : ternit toute la peau de la texture (visage, cou, oreilles) a quatre degres. obscur_tete_prep.py"""
import numpy as np
from PIL import Image, ImageFilter
R="D:/CerveauIA/travaux/revan_k1/"
a=np.asarray(Image.open(R+"revan_v5.png").convert("RGB")).astype(float)
lum=a.mean(-1); sat=(a.max(-1)-a.min(-1))/np.maximum(a.max(-1),1)
peau=np.clip((lum-80)/40,0,1)*np.clip((sat-.08)/.08,0,1)          # cheveux sombres et dents exclus
peau=np.asarray(Image.fromarray((peau*255).astype("uint8")).filter(ImageFilter.GaussianBlur(3))).astype(float)[...,None]/255
for k,p in enumerate((.3,.55,.8,1.0),1):
    g=lum[...,None]*np.array([.97,.97,1.0])
    cible=g*(1.0+.08*p)+10*p
    out=a*(1-p*.75*peau)+cible*(p*.75*peau)
    Image.fromarray(np.clip(out,0,255).astype("uint8")).save(R+f"tete_obscur_prep_{k}.png")
print("ok")
