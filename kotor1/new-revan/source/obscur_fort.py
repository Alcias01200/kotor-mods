"""Renforce les marques du cote obscur sur la vue de face retouchee (lecon de l'Exilee : a la taille du jeu, il faut des traits larges).
obscur_fort.py entree.png degre(1-4) sortie.png"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
src,k,dst=sys.argv[1],int(sys.argv[2]),sys.argv[3]
a=np.asarray(Image.open(src).convert("RGB")).astype(float); H,W=a.shape[:2]
def masque(dessin,flou):
    m=Image.new("L",(W,H),0); dessin(ImageDraw.Draw(m)); return np.asarray(m.filter(ImageFilter.GaussianBlur(flou))).astype(float)[...,None]/255
yeux=[(350,333),(650,333)]
f=[0,.35,.6,.85,1.0][k]
# cernes larges, rouge-noir, plus marques sous l'oeil
cer=masque(lambda d:[d.ellipse((x-115,y-60,x+115,y+85),fill=255) for x,y in yeux],30)
oeil=masque(lambda d:[d.ellipse((x-55,y-22,x+55,y+22),fill=255) for x,y in yeux],6)
cer=np.clip(cer-oeil*1.2,0,1)
teinte=np.array([70,35,45.]) if k<3 else np.array([45,15,20.])
a=a*(1-cer*f*.65)+teinte*(cer*f*.65)
# joues creusees : ombre sous les pommettes
creux=masque(lambda d:[d.ellipse((x-120,470,x+60,620),fill=255) if x<500 else d.ellipse((x-60,470,x+120,620),fill=255) for x,_ in yeux],35)
a=a*(1-creux*f*.28)
# veines epaisses (traits de 4 a 7 px a cette echelle), depuis les tempes et le front
if k>=2:
    rng=np.random.default_rng(2026)
    v=Image.new("L",(W,H),0); d=ImageDraw.Draw(v)
    # (x, y, angle de depart en degres) : tempes, pommettes, cotes du front ; jamais depuis la bouche
    departs=[(205,255,200),(795,255,-20),(215,330,160),(785,330,20),(380,95,250),(640,95,-70)][:2+2*(k-2) if k<4 else 6]   # tempes et front seulement (des traits sur les joues font des balafres)
    for x0,y0,a0 in departs:
        for b in range(1+k):
            x,y=x0+rng.normal(0,12),y0+rng.normal(0,12); ang=np.radians(a0+rng.uniform(-35,35)); larg=[0,0,4,5,6][k]
            n=int(rng.integers(8,14))
            for t in range(n):
                ang+=rng.normal(0,.22); nx,ny=x+np.cos(ang)*13,y+np.sin(ang)*13
                w=max(1,int(round(larg*(1-t/n)+1))); d.line((x,y,nx,ny),fill=255,width=w); x,y=nx,ny
                if rng.random()<.12: ang+=rng.choice([-.8,.8])
    vm=np.asarray(v.filter(ImageFilter.GaussianBlur(2.2))).astype(float)[...,None]/255
    peau=np.clip((a.mean(-1,keepdims=True)-70)/40,0,1)
    vc={2:np.array([95,60,100.]),3:np.array([60,30,60.]),4:np.array([28,10,28.])}[k]; al={2:.45,3:.6,4:.75}[k]
    a=a*(1-vm*peau*al)+vc*(vm*peau*al)
# levres grises
if k>=3:
    lv=masque(lambda d:d.ellipse((400,640,620,730),fill=255),12)
    g=a.mean(-1,keepdims=True); a=a*(1-lv*.6)+(g*.6)*(lv*.6)
Image.fromarray(np.clip(a,0,255).astype("uint8")).save(dst); print("ok",k)
