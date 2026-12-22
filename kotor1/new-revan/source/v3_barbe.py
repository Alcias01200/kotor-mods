import sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw
src,dst,force=sys.argv[1],sys.argv[2],float(sys.argv[3])
im=Image.open(src).convert("RGB"); a=np.asarray(im).astype(float)
flou=np.asarray(im.filter(ImageFilter.GaussianBlur(6))).astype(float)
# masque de barbe : bas du visage (joues, machoire, menton, levre superieure), bords tres fondus ; levres protegees
m=Image.new("L",im.size,0); d=ImageDraw.Draw(m)
d.polygon([(0,930),(420,900),(780,1000),(900,1250),(820,1520),(500,1640),(0,1660)],fill=255)
d.ellipse((-300,1085,300,1235),fill=0)          # levres
m=np.asarray(m.filter(ImageFilter.GaussianBlur(40))).astype(float)[...,None]/255
lum=lambda x:x.mean(-1,keepdims=True)
detail=np.clip(lum(flou)-lum(a),0,None)          # poils = points plus sombres que leur voisinage
brun=np.array([45,32,26.])
poils=np.clip(detail*force/60,0,1)
ombre=0.10*force/3                                # voile sombre de barbe naissante
b=a*(1-ombre*m) ; b=b*(1-poils*m)+brun*(poils*m)
# levres : un peu plus de couleur
L=Image.new("L",im.size,0); ImageDraw.Draw(L).ellipse((-280,1100,280,1222),fill=255); L=np.asarray(L.filter(ImageFilter.GaussianBlur(12))).astype(float)[...,None]/255
b=b*(1-0.25*L)+(b*np.array([1.05,0.80,0.80]))*0.25*L
Image.fromarray(np.clip(b,0,255).astype("uint8")).save(dst); print("ok")
