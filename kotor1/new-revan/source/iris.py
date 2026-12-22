"""Iris jaunes aux degres 3 et 4 : iris = pixels moyennement sombres dans le rectangle de l'oeil (x 1230-1385, y 1030-1165 de la texture 2048) ;
la pupille (tres sombre) et le blanc de l'oeil ne bougent pas."""
import numpy as np
from PIL import Image, ImageFilter
R="D:/CerveauIA/travaux/revan_k1/"
for k,(c,f) in ((3,(np.array([225,195,95.]),.7)),(4,(np.array([250,160,35.]),.9))):
    a=np.asarray(Image.open(R+f"revan_v5_d{k}.png").convert("RGB")).astype(float)
    z=a[1030:1165,1230:1385]; l=z.mean(-1,keepdims=True)
    iris=np.clip((l-25)/20,0,1)*np.clip((150-l)/25,0,1)
    iris=np.asarray(Image.fromarray((iris[...,0]*255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))).astype(float)[...,None]/255
    z[:]=z*(1-iris*f)+np.clip(c*(l/110),0,255)*(iris*f)
    Image.fromarray(np.clip(a,0,255).astype("uint8")).save(R+f"revan_v5_d{k}.png"); print(k,int((iris>.5).sum()))
