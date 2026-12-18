"""Etape 2 : repose le visage redessine, teinte les cheveux en roux, yeux bleu-gris. peindre2.py visage.png sortie.tga"""
import sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
S = Path(__import__("os").environ.get("TETE", r"D:\CerveauIA\travaux\portrait_exilee\tete_A")); N = 2048
def poly(pts, flou):
    m = Image.new("L", (N, N), 0); ImageDraw.Draw(m).polygon(pts, fill=255); return m.filter(ImageFilter.GaussianBlur(flou))
im = Image.open(S / "base_2048.png").convert("RGB"); v = Image.open(sys.argv[1]).convert("RGB").crop((512, 0, 1024, 1024)).resize((960, 1520), Image.LANCZOS)
c = im.copy(); c.paste(v, (0, 0))
im = Image.composite(c, im, poly([(-300, 70), (430, 70), (640, 240), (800, 480), (860, 680), (800, 900), (720, 1180), (640, 1400), (-300, 1420)], 26))
a = np.asarray(im).astype(float)/255
Yg, Xg = np.mgrid[0:N, 0:N]                                                                    # arc du sourcil un peu abaisse
dy = np.clip(11*np.exp(-((Xg-400)/130)**2/2)*np.exp(-((Yg-385)/55)**2/2), 0, 11); Ys = np.clip(Yg-dy, 0, N-1); y0 = Ys.astype(int); fy = (Ys-y0)[..., None]; a = a[y0, Xg]*(1-fy) + a[np.minimum(y0+1, N-1), Xg]*fy
lev = np.asarray(poly([(-100, 1085), (60, 1085), (150, 1105), (285, 1165), (170, 1250), (60, 1285), (-100, 1285)], 9)).astype(float)/255*np.clip((a[..., 0]-a[..., 1]-.20)/.10, 0, 1); lev = lev[..., None]
a = a*(1-lev) + np.clip(a*[.93, .74, .76], 0, 1)*lev                                           # levres un peu plus rouges
visage = np.asarray(poly([(-300, 110), (400, 110), (600, 280), (760, 520), (800, 700), (760, 900), (690, 1180), (600, 1380), (-300, 1400)], 60)).astype(float)/255
a = np.clip(a*(1 + visage[..., None]*np.array([.085, .045, .03])), 0, 1)                      # visage rechauffe pour rejoindre le cou
lisse = np.asarray(im.filter(ImageFilter.GaussianBlur(26))).astype(float)/255*np.array([1.06, 1.03, 1.02]); r = np.asarray(poly([(545, 430), (740, 430), (740, 680), (545, 680)], 14)).astype(float)[..., None]/255; a = a*(1-r) + lisse*r   # petites rides au coin de l oeil
nez = np.asarray(poly([(-200, 620), (110, 620), (190, 780), (190, 900), (-200, 930)], 34)).astype(float)[..., None]/255
a = a*(1-nez) + np.clip(a*[.99, 1.035, 1.04], 0, 1)*nez                                          # bout du nez moins rouge
L = a @ [.3, .59, .11]
cheveux = np.asarray(poly([(700, -80), (760, 260), (900, 520), (985, 760), (1060, 860), (1150, 1060), (1160, 1250), (1000, 1370), (900, 1420), (930, 1560), (1100, 1640), (1130, 1800), (1400, 1960), (1610, 1940), (1640, 1660), (1760, 1640), (1860, 1890), (2100, 1890), (2100, 700), (1880, 560), (1780, 200), (1760, -80)], 8)).astype(float)/255
bord = np.asarray(poly([(-300, -80), (760, -80), (1000, 640), (960, 860), (820, 620), (640, 330), (420, 130), (-300, 110)], 30)).astype(float)/255 * np.clip((.44-L)/.16, 0, 1)
w = np.maximum(cheveux, bord)[..., None]; Image.fromarray((w[..., 0]*255).astype('uint8')).save(S / 'masque_cheveux.png')
# teinte rousse : luminance conservee et un peu relevee, rampe acajou -> cuivre
l = np.clip(L*1.32, 0, 1); X = [0, .15, .35, .6, 1]
roux = np.stack([np.interp(l, X, C) for C in ([.05, .29, .57, .79, .96], [.025, .142, .315, .52, .77], [.018, .07, .15, .295, .55])], -1)
a = a*(1-w*.88) + roux*w*.88
iris = np.asarray(Image.fromarray((np.hypot(*(np.mgrid[0:N, 0:N] - np.array([1902, 10])[:, None, None])) < 82).astype("uint8")*255).filter(ImageFilter.GaussianBlur(4))).astype(float)/255
i3 = iris[..., None]; a = a*(1-i3) + np.clip(a*[.80, 1.02, 1.22], 0, 1)*i3
o = Image.fromarray((np.clip(a, 0, 1)*255).astype("uint8")).filter(ImageFilter.UnsharpMask(3, 60, 2)).convert("RGBA"); o.putalpha(Image.open(S / "alpha_2048.png")); o.save(sys.argv[2])
