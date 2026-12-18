"""Tete C (PFHC05, texture d'origine du jeu, 512 px), etape 1 : base 2048 sans fard ni sourcil, visage en miroir, oreille agrandie."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
D = Path(r"D:\CerveauIA\travaux\portrait_exilee"); C = D / "tete_C"; N = 2048
t = Image.open(D / "origine/pfhc05_droit.tga").convert("RGB"); t.resize((1024, 1024), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1)).save(C / "vanille_1024.png")
im = t.resize((N, N), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.6)); brut = np.asarray(im).astype(float)
def masque(forme, pts, flou): m = Image.new("L", (N, N), 0); getattr(ImageDraw.Draw(m), forme)(pts, fill=255); return m.filter(ImageFilter.GaussianBlur(flou))
ref = np.median(brut[640:760, 300:640].reshape(-1, 3), 0); print("peau", ref); peau = Image.new("RGB", (N, N), tuple(int(v) for v in ref*[1.0, 1.03, 1.04]))
s = im.crop((160, 280, 660, 440)); im = Image.composite(peau, im, masque("ellipse", (130, 270, 690, 450), 22))
oeil = masque("polygon", [(225, 530), (300, 468), (420, 455), (520, 470), (590, 500), (545, 570), (450, 612), (330, 610)], 12); fard = masque("ellipse", (170, 390, 690, 650), 30); fard = Image.fromarray((np.asarray(fard).astype(float)*(1-np.asarray(oeil)/255.)*.85).astype("uint8")); im = Image.composite(peau, im, fard)
s = s.rotate(-6, Image.BICUBIC, fillcolor=tuple(int(v) for v in ref)); s = Image.blend(s, Image.new("RGB", s.size, (150, 95, 65)), .22); g = np.asarray(s.convert("L")).astype(float); yy, xx = np.mgrid[0:160, 0:500]; bas = np.clip((128-.06*xx-yy)/12, 0, 1); ms = Image.fromarray((np.clip((118-g)/34, 0, 1)*bas*255).astype("uint8")).filter(ImageFilter.GaussianBlur(2)); im.paste(s, (160, 285), ms)
b = np.asarray(im).copy(); b[:125, :52] = b[:125, 104:52:-1]; b[125:1300, :26] = b[125:1300, 52:26:-1]; im = Image.fromarray(b); im.save(C / "base_2048.png"); z = im.crop((0, 0, 960, 1520)); f = Image.new("RGB", (1920, 1520)); f.paste(z, (960, 0)); f.paste(z.transpose(Image.FLIP_LEFT_RIGHT), (0, 0)); f.resize((1024, 1024), Image.LANCZOS).save(C / "visage_base.png")
t.crop((340, 365, 500, 485)).resize((1024, 768), Image.BICUBIC).rotate(90, expand=True).save(C / "oreille_r.png"); e = Image.new("RGB", (1024, 1024), (150, 95, 70)); q = t.crop((340, 345, 500, 505)).resize((1024, 1024), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)).rotate(-90); q.save(C / "oreille.png")
o = Image.new("RGB", (2048, 1024)); o.paste(Image.open(C / "visage_base.png")); o.paste(q, (1024, 0)); o.save(C / "vis1.png")
