"""Etape 1 : base 2048 preparee + visage complet en miroir a redessiner (visage_base.png)."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
S = Path(__import__("os").environ.get("TETE", r"D:\CerveauIA\travaux\portrait_exilee\tete_A"))
src = Image.open(S / "pfhc03.tga").convert("RGBA").resize((2048, 2048), Image.LANCZOS); a = src.split()[3]; im = src.convert("RGB")
def masque(forme, pts, flou):
    m = Image.new("L", (2048, 2048), 0); getattr(ImageDraw.Draw(m), forme)(pts, fill=255); return m.filter(ImageFilter.GaussianBlur(flou))
# peau de reference (joue / front) pour couvrir fard et sourcil
peau = Image.new("RGB", (2048, 2048), (205, 150, 120))
sourcil = im.crop((170, 320, 560, 450))
im = Image.composite(peau, im, masque("ellipse", (150, 290, 600, 480), 22).point(lambda v: int(v*.97)))     # sourcil efface
oeil = masque("ellipse", (205, 485, 520, 660), 14)                                                            # on garde l'oeil et les cils
fard = masque("ellipse", (170, 420, 600, 700), 30); fard = Image.fromarray((np.asarray(fard).astype(float)*(1-np.asarray(oeil)/255.)*.85).astype("uint8"))
im = Image.composite(peau, im, fard)
# sourcil repose plus a plat, un peu eclairci
s = sourcil.rotate(-11, Image.BICUBIC, expand=False, fillcolor=(205, 150, 120)); s = Image.blend(s, Image.new("RGB", s.size, (150, 95, 65)), .18)
g = np.asarray(s.convert("L")).astype(float); ms = Image.fromarray((np.clip((165-g)/55, 0, 1)*255).astype("uint8")).filter(ImageFilter.GaussianBlur(2))
im.paste(s, (170, 345), ms)
im.save(S / "base_2048.png"); a.save(S / "alpha_2048.png")
z = im.crop((0, 0, 960, 1520)); f = Image.new("RGB", (1920, 1520)); f.paste(z, (960, 0)); f.paste(z.transpose(Image.FLIP_LEFT_RIGHT), (0, 0))
f.resize((1024, 1024), Image.LANCZOS).save(S / "visage_base.png")
