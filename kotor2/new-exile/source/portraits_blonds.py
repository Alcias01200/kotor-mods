"""Passe les cheveux roux des portraits en blond venitien : seules les teintes cuivrees changent (rapport vert/rouge bas), sans toucher au fond ni a la peau."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
B = Path(r"D:\CerveauIA\travaux\portrait_exilee"); k = 1024/644
m = Image.new("L", (1024, 1024), 0); D = ImageDraw.Draw(m)
D.polygon([(x*k, y*k) for x, y in [(40, 10), (440, 10), (470, 280), (600, 600), (520, 560), (430, 478), (378, 452), (330, 440), (335, 300), (300, 280), (250, 200), (205, 170), (120, 165), (100, 215), (88, 240), (100, 380), (125, 520), (90, 520), (40, 300)]], fill=255)
m = np.asarray(m.filter(ImageFilter.GaussianBlur(9))).astype(float)/255
for n in range(4):
    a = np.asarray(Image.open(B / f"B{n}.png").convert("RGB")).astype(float)/255
    if n < 3:
        q = np.asarray(Image.fromarray((np.clip(a[..., 1]/np.maximum(a[..., 0], .02), 0, 1)*255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255
        s = (.66, .70, .80)[n]; w = (m*np.clip((s-q)/.12, 0, 1))[..., None]; f = [np.array([1.20, 1.52, 1.50]), np.array([1.12, 1.36, 1.30]), np.array([1.05, 1.12, 1.08])][n]
        b = 1-(1-np.clip(a*f, 0, 1)); a = a*(1-w) + b*w
    Image.fromarray((np.clip(a, 0, 1)*255).astype("uint8")).save(B / f"C{n}.png")
