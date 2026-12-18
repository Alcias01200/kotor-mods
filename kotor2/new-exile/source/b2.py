"""Tete B, etape 2 : assemble cheveux (retouche_00023_), oreille et iris sur la texture d'origine -> tete_B/pfhc03.tga (2048), pris ensuite par la chaine de la tete A."""
import sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
D = Path(r"D:\CerveauIA\travaux\portrait_exilee\tete_B"); E = Path(r"D:\CerveauIA\invites\image\essais"); N = 2048
V = Image.open(D / "vanille_1024.png").convert("RGB").resize((N, N), Image.BICUBIC); H = Image.open(E / "retouche_00023_.png").convert("RGB").resize((N, N), Image.LANCZOS)
def poly(p, f): m = Image.new("L", (N, N), 0); ImageDraw.Draw(m).polygon(p, fill=255); return m.filter(ImageFilter.GaussianBlur(f))
im = Image.composite(H, V, poly([(-200, -200), (1770, -200), (1760, 240), (1900, 560), (1770, 800), (1770, 1640), (1640, 1660), (1600, 1900), (1300, 1960), (940, 1640), (860, 1500), (-200, 1500)], 12))
o = Image.open(E / sys.argv[1]).convert("RGB").resize((576, 576), Image.LANCZOS); c = im.copy(); c.paste(o, (704, 800))
im = Image.composite(c, im, poly([(820, 900), (900, 880), (1010, 900), (1080, 960), (1110, 1060), (1150, 1170), (1150, 1240), (1080, 1330), (980, 1345), (910, 1290), (850, 1210), (790, 1140), (790, 1010)], 10))
fl = im.filter(ImageFilter.GaussianBlur(11)); im = Image.composite(fl, im, poly([(850, 440), (910, 440), (1010, 660), (1075, 900), (1130, 985), (1090, 990), (1010, 890), (960, 800)], 12)); im = Image.composite(fl, im, poly([(870, 1350), (950, 1390), (1080, 1330), (1170, 1250), (1170, 1290), (1080, 1380), (960, 1410), (900, 1560), (860, 1480)], 8))
a = np.asarray(im).astype(float); ref = a[1500:1700, 300:700].reshape(-1, 3).mean(0); print("peau", ref); a = np.clip(a*np.array([204, 144, 113])/ref, 0, 255); Y, X = np.mgrid[0:N, 0:N]; dy, dx = Y-1902, X-2; r = np.hypot(dy, dx); th = np.arctan2(dy, np.abs(dx)+1e-6); R = 86
rng = np.random.default_rng(4); fib = sum(rng.uniform(.4, 1)*np.sin(th*k + rng.uniform(0, 6)+ r/R*rng.uniform(-1, 1)) for k in range(9, 60, 4))/6
t = np.clip(r/R, 0, 1); lum = (.46 + .17*fib*np.clip((t-.3)*3, 0, 1) + .12*np.exp(-((t-.48)/.12)**2))*(1-.62*np.clip((t-.78)/.22, 0, 1)**1.5)
ir = np.clip(lum, 0, 1)[..., None]*np.array([.80, .84, .80])*200; pu = np.clip((r-31)/4, 0, 1)[..., None]; ir = ir*pu + 8*(1-pu); rf = np.exp(-(((X-22)/7)**2+((Y-1868)/6)**2)**2)[..., None]; ir = ir*(1-rf*.9) + 235*rf*.9
bl = np.array([158, 136, 129])*(1-.28*np.clip((r-150)/90, 0, 1))[..., None]; z = np.clip((215-r)/40, 0, 1)[..., None]*(X < 215)[..., None]; a = a*(1-z) + bl*z; k = np.clip((R-r)/4+.5, 0, 1)[..., None]; a = a*(1-k) + ir*k
Image.fromarray(np.clip(a, 0, 255).astype("uint8")).convert("RGBA").save(D / "pfhc03.tga"); im.resize((1024, 1024)).save(D / "vis2.png"); Image.open(D / "pfhc03.tga").convert("RGB").resize((1024, 1024)).save(D / "vis2.png")
