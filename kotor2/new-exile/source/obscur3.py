"""Cote obscur, etape 3 : marques lisibles a la taille du jeu (veines ramifiees, marbrures, joues creusees, cernes larges) -> obscur_fort_1..3.tga"""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
S = Path(__import__("os").environ.get("TETE", r"D:\CerveauIA\travaux\portrait_exilee\tete_A")); N = 2048; Y, X = np.mgrid[0:N, 0:N]
w = np.asarray(Image.open(S / "masque_cheveux.png")).astype(float)/255
pr = np.clip(1-w*1.6, 0, 1)*(1-np.clip(1.15-np.hypot((X-355)/165, (Y-578)/82)**3, 0, 1))*(1-((X < 220) & (Y > 1690)))*(1-np.clip((X-1000)/80, 0, 1))      # ni cheveux, ni oeil, ni globe, ni dents
pr = np.asarray(Image.fromarray((pr*255).astype("uint8")).filter(ImageFilter.GaussianBlur(6))).astype(float)/255
# racines : (x, y, direction en degres, longueur, epaisseur)
RAC = [(800, 560, 170, 330, 1.), (780, 700, 150, 330, .9), (470, 130, 100, 300, 1.), (250, 110, 80, 260, .75), (640, 250, 125, 260, .8), (330, 690, 80, 330, 1.), (480, 690, 60, 300, .85), (230, 660, 110, 230, .7), (700, 1180, 112, 300, .9), (420, 1400, 250, 220, .8), (330, 1660, 280, 330, 1.1), (560, 1700, 265, 380, 1.2), (740, 1660, 262, 330, 1.)]
def veines(graine, prof, ep, rac):
    R = np.random.default_rng(graine); im = Image.new("L", (N, N), 0); D = ImageDraw.Draw(im)
    def branche(x, y, a, l, e, n):
        pas = 16; k = int(l/pas); d = 0
        for i in range(k):
            d = d*.55 + R.normal(0, 17); a2 = a + d; x2, y2 = x + pas*np.cos(np.radians(a2)), y + pas*np.sin(np.radians(a2)); q = max(1.5, e*(1-.75*i/k)); D.line([(x, y), (x2, y2)], fill=255, width=max(2, round(q))); r = q/2; D.ellipse((x2-r, y2-r, x2+r, y2+r), fill=255); x, y = x2, y2
            if n and R.random() < .17: branche(x, y, a2 + R.choice([-1, 1])*R.uniform(28, 62), l*(1-i/k)*R.uniform(.45, .8), q*.72, n-1)
    for x, y, a, l, e in rac: branche(x, y, a, l, ep*e, prof)
    return im
def bruit(g, t):
    r = np.random.default_rng(g).random((N//t+2, N//t+2)); return np.asarray(Image.fromarray((r*255).astype("uint8")).resize((N, N), Image.BICUBIC)).astype(float)/255
marb = np.clip((.55*bruit(5, 150) + .3*bruit(6, 60) + .15*bruit(7, 24) - .40)/.28, 0, 1)
gau = lambda cx, cy, rx, ry, p=1.: np.exp(-(((X-cx)/rx)**2 + ((Y-cy)/ry)**2)**p)
creux = np.clip(gau(590, 1010, 190, 130) + .8*gau(780, 560, 110, 170) + .5*gau(330, 1380, 260, 60), 0, 1); cerne = np.clip(gau(350, 600, 235, 135, 1.4) + .5*gau(330, 720, 190, 70), 0, 1)
for k, g, prof, ep, rac, fv, cv, fm, cm, fc, fe, ce in (
    (1, 11, 1, 8, RAC[:1]+RAC[5:7]+RAC[10:12], .42, (.46, .28, .36), .16, (.72, .55, .58), .22, .38, (.50, .36, .42)),
    (2, 12, 2, 13, RAC[:8]+RAC[8:9]+RAC[10:13], .78, (.24, .10, .15), .34, (.50, .34, .38), .42, .72, (.27, .13, .17)),
    (3, 13, 3, 14, RAC, .82, (.09, .05, .075), .50, (.42, .37, .42), .60, .92, (.09, .04, .05))):
    t = Image.open(S / f"obscur_{k}.tga"); a = np.asarray(t.convert("RGB")).astype(float)/255; v = veines(g, prof, ep, rac); net = np.asarray(v.filter(ImageFilter.GaussianBlur(2.4))).astype(float)/255; flou = np.clip(np.asarray(v.filter(ImageFilter.GaussianBlur(13))).astype(float)/255*1.5, 0, 1)
    def mele(a, f, c, mult): f = (f*pr)[..., None]; return a*(1-f) + (a*np.array(c)*1.15 if mult else np.array(c))*f
    a = mele(a, marb*fm, cm, True); a = mele(a, creux*fc, (.52, .42, .46), True); a = mele(a, cerne*fe, ce, True); a = mele(a, flou*fv*.55, (.55, .36, .44), True); a = mele(a, net*fv, cv, False)
    o = Image.fromarray((np.clip(a, 0, 1)*255).astype("uint8")).convert("RGBA"); o.putalpha(t.split()[3]); o.save(S / f"obscur_fort_{k}.tga")
