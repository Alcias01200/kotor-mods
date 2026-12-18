"""Pose les meches droites dans la zone de la queue de cheval. meches.py meches.png entree.tga sortie.tga"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
t = Image.open(sys.argv[2]).convert("RGBA"); a = t.split()[3]; b = np.asarray(t.convert("RGB")).astype(float)
h = Image.open(sys.argv[1]).convert("RGB"); W, H = h.size; h = h.crop((int(W*.12), 0, int(W*.88), int(H*.52))).resize((230, 1060), Image.LANCZOS); h = np.asarray(h).astype(float)
ref = b[1150:1700, 1000:1600].reshape(-1, 3); h = (h-h.reshape(-1, 3).mean(0))/h.reshape(-1, 3).std(0)*ref.std(0)*.85 + ref.mean(0)*[1.05, 1.06, 1.02]     # memes couleurs que le reste des cheveux
e = 28; g = h[:, 10:10+174+e].copy(); r = np.linspace(0, 1, e)[None, :, None]; g[:, :e] = g[:, :e]*r + g[:, 174:]*(1-r); g = g[:, :174]      # bord droit fondu dans le bord gauche
h = g[:, (np.arange(1775, 2005)-1802) % 174]
h *= np.linspace(.80, 1.12, 1060)[:, None, None]                                              # racines plus sombres
c = b.copy(); c[790:1850, 1775:2005] = h; m = Image.new("L", (2048, 2048), 0); ImageDraw.Draw(m).rectangle((1781, 797, 1998, 1843), fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(3))).astype(float)[..., None]/255
z = Image.new('L', (2048, 2048), 0); ImageDraw.Draw(z).polygon([(1690, 1660), (1770, 1640), (1770, 1890), (1690, 1905), (1620, 1945), (1620, 1780)], fill=255); z = np.asarray(z.filter(ImageFilter.GaussianBlur(6))).astype(float)[..., None]/255
gris = (b @ [.3, .59, .11])[..., None]/255; sat = ((b.max(-1)-b.min(-1))/np.maximum(b.max(-1), 1))[..., None]; z = z*np.clip((.62-sat)/.2, 0, 1); cuir = np.clip(gris*1.25+.06, 0, 1)**1.05*np.array([.62, .36, .20])*255; b = b*(1-z) + cuir*z; c = c*(1-z) + cuir*z   # attache en cuir brun
o = Image.fromarray(np.clip(b*(1-m)+c*m, 0, 255).astype("uint8")).convert("RGBA"); q = np.asarray(a).copy(); q[797:1843, 1781:1998] = 255; o.putalpha(Image.fromarray(q)); o.save(sys.argv[3])
