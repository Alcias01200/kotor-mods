"""Cote obscur, etape 2 : repose les visages redessines, ternit les cheveux, change les yeux -> obscur_1..3.tga"""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
S = Path(__import__("os").environ.get("TETE", r"D:\CerveauIA\travaux\portrait_exilee\tete_A")); E = Path(r"D:\CerveauIA\invites\image\essais"); N = 2048
al = Image.open(S / "v9.tga").split()[3]; w = np.asarray(Image.open(S / "masque_cheveux.png")).astype(float)[..., None]/255
m = Image.new("L", (N, N), 0); ImageDraw.Draw(m).polygon([(-300, 70), (430, 70), (640, 240), (800, 480), (860, 680), (800, 900), (720, 1180), (640, 1400), (-300, 1420)], fill=255); m = m.filter(ImageFilter.GaussianBlur(26))
dist = np.hypot(*(np.mgrid[0:N, 0:N] - np.array([1902, 10])[:, None, None])); dr = lambda r, f: np.clip((r-dist)/f+.5, 0, 1)[..., None]
RET = __import__("os").environ.get("RET", "00020,00021,00022").split(",")
for k, f, hq, hl, iq, iris, blanc in ((1, "00020", .22, .86, .45, (.95, 1.0, .98), (1, .96, .95)), (2, "00021", .58, .70, 1., (1.75, 1.12, .30), (1.0, .86, .82)), (3, "00022", .94, .86, 1., (2.1, .86, .16), (1.0, .66, .60))):
    b = Image.open(S / f"peau_{k}.png").convert("RGB"); v = Image.open(E / f"retouche_{RET[k-1]}_.png").convert("RGB").crop((512, 0, 1024, 1024)).resize((960, 1520), Image.LANCZOS); c = b.copy(); c.paste(v, (0, 0))
    a = np.asarray(Image.composite(c, b, m)).astype(float)/255; h0 = np.asarray(b).astype(float)/255
    a = a*(1-w) + h0*w; g = (a @ [.3, .59, .11])[..., None]*np.array([1.0, .985, .99]); a = a*(1-w) + (a*(1-hq)+g*hq)*hl*w
    Y, X = np.mgrid[0:N, 0:N]; ce = np.exp(-(((X-362)/185)**2+((Y-590)/100)**2)**1.3)[..., None]; a = a*(1-ce*(1-np.array([(.86, .80, .84), (.58, .42, .46), (.36, .24, .27)][k-1])))      # cernes
    lv = Image.new('L', (N, N), 0); ImageDraw.Draw(lv).polygon([(-100, 1088), (60, 1088), (150, 1108), (280, 1165), (170, 1248), (60, 1282), (-100, 1282)], fill=255); lv = np.asarray(lv.filter(ImageFilter.GaussianBlur(10))).astype(float)[..., None]/255; a = a*(1-lv*(1-np.array([(.95, .88, .90), (.78, .58, .62), (.46, .34, .36)][k-1])))      # levres
    oeil = dr(195, 30)*(np.mgrid[0:N, 0:N][1] < 190)[..., None]; a = a*(1-oeil) + np.clip(a*np.array(blanc), 0, 1)*oeil
    i = dr(82, 8); L = (a @ [.3, .59, .11])[..., None]; a = a*(1-i) + np.clip(a*(1-iq) + L*np.array(iris)*iq, 0, 1)*i
    o = Image.fromarray((np.clip(a, 0, 1)*255).astype("uint8")).filter(ImageFilter.UnsharpMask(3, 40, 2)).convert("RGBA"); o.putalpha(al); o.save(S / f"obscur_{k}.tga")
