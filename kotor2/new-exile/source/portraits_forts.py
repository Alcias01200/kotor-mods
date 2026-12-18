"""Portraits renforces : F0 = C0, F1..F3 = C1..C3 avec veines, cernes et contraste plus lisibles en petit."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
B = Path(r"D:\CerveauIA\travaux\portrait_exilee"); A = [np.asarray(Image.open(B / f"C{k}.png").convert("RGB")).astype(float)/255 for k in range(4)]; Y, X = np.mgrid[0:1024, 0:1024]
g = lambda cx, cy, rx, ry: np.exp(-(((X-cx)/rx)**2+((Y-cy)/ry)**2)**1.2)
yeux = np.clip(g(188, 440, 75, 48)+g(362, 428, 88, 52), 0, 1); iris = np.clip(g(196, 436, 15, 15)+g(361, 422, 17, 16), 0, 1)
L3 = A[3] @ [.3, .59, .11]; fl = np.asarray(Image.fromarray((L3*255).astype("uint8")).filter(ImageFilter.GaussianBlur(14))).astype(float)/255
visage = np.clip(g(290, 480, 290, 420)*1.6, 0, 1)*(1-yeux); fis = np.clip((fl-L3-.035)/.10, 0, 1)*visage          # fissures et veines du stade 3
for k, fv, ce, ir, q in ((1, .18, .22, None, 1.), (2, .72, .42, (1.75, 1.15, .35), 1.15), (3, .75, .42, (2.1, .95, .25), 1.25)):
    a = A[k]*(1-(fis*fv)[..., None]*np.array([.72, .86, .80])); a = a*(1-(yeux*(1-iris)*ce)[..., None]*np.array([.75, 1., .92]))
    if ir: i = (iris*.75)[..., None]; a = a*(1-i) + np.clip((a @ [.3, .59, .11])[..., None]*np.array(ir)*1.25, 0, 1)*i
    v = visage[..., None]*.8; m = .36; a = a*(1-v) + np.clip((a-m)*q+m*1.04, 0, 1)*v; Image.fromarray((np.clip(a, 0, 1)*255).astype("uint8")).save(B / f"F{k}.png")
Image.open(B / "C0.png").save(B / "F0.png")
