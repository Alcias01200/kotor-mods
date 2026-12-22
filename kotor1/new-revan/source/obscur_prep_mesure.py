"""Prepare les degres du cote obscur de la vignette (comme obscur1.py de l'Exilee) : peau ternie et palie, cernes larges,
fond vire au pourpre ; l'outil retoucher ne fait ensuite qu'unifier, a faible debruitage, pour garder le visage."""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
R="D:/CerveauIA/travaux/revan_k1/"
a=np.asarray(Image.open(R+"portrait_base.png").convert("RGB")).astype(float)
H,W=a.shape[:2]; yy,xx=np.mgrid[0:H,0:W]
r,g,b=a[...,0],a[...,1],a[...,2]; mx=a.max(-1); mn=a.min(-1); sat=(mx-mn)/np.maximum(mx,1); lum=a.mean(-1)
# fond : dore, peu contraste, hors de la silhouette (rectangle haut et cotes)
# fond : couleur proche de celle des coins hauts, et lisse (pas de cheveux ni de cuir)
ref=np.concatenate([a[20:200,20:120].reshape(-1,3),a[20:200,-120:-20].reshape(-1,3)]); fl=np.asarray(Image.fromarray(a.astype("uint8")).filter(ImageFilter.GaussianBlur(8))).astype(float)
dist=np.abs(fl[...,None,:]-np.stack([ref.mean(0)*s for s in (.55,.75,1.0,1.2)])).sum(-1).min(-1)/3
sil=Image.new("L",(W,H),0); ds=ImageDraw.Draw(sil); ds.ellipse((235,15,815,990),fill=255); ds.rectangle((0,800,W,H),fill=255)
sil=np.asarray(sil.filter(ImageFilter.GaussianBlur(10))).astype(float)/255
fond=np.clip((28-dist)/12,0,1)*(1-sil)
fond=np.asarray(Image.fromarray((np.clip(fond,0,1)*255).astype("uint8")).filter(ImageFilter.GaussianBlur(25))).astype(float)/255
# visage : ellipse du visage (front au menton)
m=Image.new("L",(W,H),0); ImageDraw.Draw(m).ellipse((250,230,780,940),fill=255); visage=np.asarray(m.filter(ImageFilter.GaussianBlur(40))).astype(float)/255
yeux=Image.new("L",(W,H),0); d=ImageDraw.Draw(yeux)
for (cx,cy) in ((368,478),(572,500)): d.ellipse((cx-95,cy-55,cx+95,cy+70),fill=255)
yeux=np.asarray(yeux.filter(ImageFilter.GaussianBlur(28))).astype(float)/255
fonds=[np.array([150,110,60.]),np.array([120,80,70.]),np.array([95,60,85.]),np.array([60,40,90.])]
for k,(p,c,fc) in enumerate(((.25,.25,0),(.5,.5,1),(.75,.75,2),(1.,1.,3))):
    gris=lum[...,None]*np.array([.98,.98,1.02])
    peau=a*(1-.12*p*visage[...,None])+(gris*1.03+5)*(.12*p*visage[...,None])   # chute mesuree : teint presque naturel
    cerne=np.array([70,40,50.])
    peau=peau*(1-.6*c*yeux[...,None])+(peau*0.4+cerne*0.45)*(.6*c*yeux[...,None])
    f=fonds[fc]; tf=(lum[...,None]/max(lum[fond>.5].mean(),1))*f
    out=peau*(1-fond[...,None]*min(1,.35+.65*p))+tf*(fond[...,None]*min(1,.35+.65*p))
    Image.fromarray(np.clip(out,0,255).astype("uint8")).save(R+f"obscur_mesure_{k+1}.png")
Image.fromarray((fond*255).astype("uint8")).save(R+"masque_fond_base.png"); print("ok")
