"""Tete C, etape 2 : pose le visage, refait les cheveux (meches de dessin_00019_), les yeux et l'oreille. c2.py visage.png sortie.tga"""
import sys, glob
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
C = Path(r"D:\CerveauIA\travaux\portrait_exilee\tete_C"); N = 2048; Y, X = np.mgrid[0:N, 0:N]
def poly(p, f, k=1): m = Image.new("L", (N, N), 0); ImageDraw.Draw(m).polygon([(x*k, y*k) for x, y in p], fill=255); return np.asarray(m.filter(ImageFilter.GaussianBlur(f))).astype(float)/255
fl = lambda a, s: np.asarray(Image.fromarray(np.clip(a*255, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(s))).astype(float)/255
a = np.asarray(Image.open(C/"base_2048.png").convert("RGB")).astype(float)/255; v = np.asarray(Image.open(sys.argv[1]).convert("RGB").crop((512, 0, 1024, 1024)).resize((960, 1520), Image.LANCZOS)).astype(float)/255*[1., .985, .97]
c = a.copy(); c[:1520, :960] = v; m = poly([(-300, -100), (470, -100), (620, 90), (740, 230), (850, 420), (870, 560), (835, 760), (760, 940), (600, 1150), (430, 1310), (-300, 1390)], 24)[..., None]; a = a*(1-m) + c*m
# taches noires de l'oreille
r = poly([(1530, 1545), (1660, 1520), (1660, 1580), (1560, 1625), (1530, 1600)], 8)[..., None]; a = a*(1-r) + np.array([.66, .45, .35])*r
# levres et fard
lev = poly([(-100, 1030), (70, 1030), (130, 1025), (300, 1140), (190, 1235), (60, 1262), (-100, 1262)], 9)*np.clip((a[..., 0]-a[..., 1]-.22)/.10, 0, 1); a = a*(1-lev[..., None]) + np.clip(a*[1.0, .88, .88], 0, 1)*lev[..., None]
g = (a @ [.3, .59, .11])[..., None]; p = poly([(760, 920), (1030, 920), (1030, 1010), (760, 1010)], 10, 2)[..., None]*np.clip((X-1500)/60, 0, 1)[..., None]; a = a*(1-p*.6) + np.clip(g*np.array([1.75, 1.22, 1.0])+[.10, .07, .05], 0, 1)*p*.6        # paupieres plus naturelles
# yeux : blanc moins creme, iris bleu-gris dessine
dy, dx = Y-132, X-866; ra = np.hypot(dy, dx); z = poly([(418, -20), (420, 200), (470, 190), (530, 185), (590, 140), (612, 60), (600, -20)], 4, 2)[..., None]; g = (a @ [.3, .59, .11])[..., None]; a = a*(1-z*.75) + np.clip(g*np.array([.86, .80, .78]), 0, 1)*z*.75
th = np.arctan2(dy, np.abs(dx)+1e-6); R = 94; rng = np.random.default_rng(4); fib = sum(rng.uniform(.4, 1)*np.sin(th*k+rng.uniform(0, 6)+ra/R*rng.uniform(-1, 1)) for k in range(9, 60, 4))/6; t = np.clip(ra/R, 0, 1)
lum = (.46+.17*fib*np.clip((t-.3)*3, 0, 1)+.12*np.exp(-((t-.48)/.12)**2))*(1-.62*np.clip((t-.78)/.22, 0, 1)**1.5); ir = np.clip(lum, 0, 1)[..., None]*np.array([.64, .84, .98])*.80; pu = np.clip((ra-35)/4, 0, 1)[..., None]; ir = ir*pu+.03*(1-pu)
rf = np.exp(-(((X-890)/8)**2+((Y-98)/7)**2)**2)[..., None]; ir = ir*(1-rf*.9)+.92*rf*.9; k = np.clip((R-ra)/4+.5, 0, 1)[..., None]*(X > 836)[..., None]; a = a*(1-k)+ir*k
# cheveux
L = a @ [.3, .59, .11]
gr = poly([(624, 72), (700, 10), (760, -30), (1060, -30), (1060, 915), (1000, 905), (960, 780), (880, 752), (800, 760), (738, 800), (745, 682), (645, 640), (552, 568), (640, 470), (520, 372), (487, 290), (480, 240), (505, 200), (580, 150)], 5, 2)
ch = poly([(-50, -50), (340, -50), (405, 100), (470, 200), (487, 300), (440, 392), (424, 300), (380, 175), (300, 75), (235, 10), (130, 28), (20, 48), (-50, 48)], 9, 2)*np.clip((.60-L)/.14, 0, 1)
fr = poly([(-100, -50), (260, -50), (350, 70), (450, 230), (470, 400), (425, 400), (410, 300), (350, 160), (250, 50), (150, 60), (-100, 70)], 16, 2)*np.clip((.47-L)/.14, 0, 1)
M = Image.open(sorted(glob.glob(r"D:\CerveauIA\invites\image\essais\dessin_00019_*.png"))[0]).convert("L").crop((70, 120, 440, 800)).resize((400, 1100), Image.LANCZOS); M = np.asarray(M).astype(float); M = M - np.asarray(Image.fromarray(M.astype("uint8")).filter(ImageFilter.GaussianBlur(24))).astype(float); M /= M.std()
per = 340; e = 50; rp = np.linspace(0, 1, e)[None]; h = M[:, 5:5+per+e].copy(); h[:, :e] = h[:, :e]*rp + h[:, per:per+e]*(1-rp); h = h[:, :per]; h = np.concatenate([h, h[::-1]]); det = h[np.ix_(np.arange(N) % 2200, (np.arange(N)-1604) % per)]      # periode = largeur d'une bande de la nappe
rg = np.random.default_rng(9); from numpy.fft import fft, ifft
def raies(s, pas):                                                                              # meches : colonnes de bruit periodiques, qui changent lentement de haut en bas
    nb = N//pas+3; b = rg.normal(size=(nb, per)); fr_ = np.fft.fftfreq(per); b = np.real(ifft(fft(b, axis=1)*np.exp(-2*(np.pi*s*fr_)**2)[None], axis=1)); b /= b.std(); y = np.arange(N)/pas; i0 = y.astype(int); f = (y-i0)[:, None]; f = f*f*(3-2*f); r = (b[i0]*(1-f)+b[i0+1]*f)/np.sqrt(f*f+(1-f)**2); return r[:, (np.arange(N)-1604) % per]
mec = .40*raies(1.1, 420) + .55*raies(3.5, 520) + .75*raies(11, 620)
van = np.asarray(Image.open(C/"vanille_1024.png").resize((N, N), Image.BICUBIC).convert("L")).astype(float)/255; num = fl(van*gr, 60); lb = num/np.maximum(fl(gr, 60), .05)
lig = lb[:, 1604:1944].mean(1)[:, None]; q = np.clip((X-1480)/120, 0, 1); lb = lb*(1-q) + lig*q; lb = np.where(lb < .43, .315 + (lb-.43)*.09, .315 + (lb-.43)*.12); racine = np.exp(-np.clip(Y-40, 0, None)/150.); lb = lb*(1-.30*racine)
lh = np.clip(lb*(1+.05*det+.085*mec), 0, 1)*gr + np.clip(L*.95, 0, 1)*(1-gr); w = np.maximum(np.maximum(gr, ch), fr)[..., None]; Image.fromarray((w[..., 0]*255).astype("uint8")).save(C/"masque_cheveux.png")
l = np.clip(lh*1.12, 0, 1); xs = [0, .15, .35, .6, 1]; roux = np.stack([np.interp(l, xs, c2) for c2 in ([.05, .28, .55, .78, .96], [.027, .146, .325, .54, .78], [.020, .078, .172, .33, .57])], -1); a = a*(1-w*.92) + roux*w*.92
o = Image.fromarray((np.clip(a, 0, 1)*255).astype("uint8")); o = Image.composite(o, o.filter(ImageFilter.UnsharpMask(3, 50, 2)), Image.fromarray((gr*255).astype("uint8"))).convert("RGBA"); o.save(sys.argv[2]); o.convert("RGB").resize((1024, 1024)).save(C/"vis4.png")
