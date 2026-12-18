"""Cote obscur, etape 1 : teinte la peau et prepare le visage a redessiner pour chaque stade."""
import numpy as np
from pathlib import Path
from PIL import Image
S = Path(__import__("os").environ.get("TETE", r"D:\CerveauIA\travaux\portrait_exilee\tete_A")); a = np.asarray(Image.open(S / "v9.tga").convert("RGB")).astype(float)/255; w = np.asarray(Image.open(S / "masque_cheveux.png")).astype(float)[..., None]/255
R = {1: (.30, (1.03, .98, .96), .98), 2: (.62, (1.02, .97, .97), .95), 3: (.88, (1.02, 1.0, 1.02), 1.06)}
for k, (q, t, l) in R.items():
    g = (a @ [.3, .59, .11])[..., None]*np.array(t); b = np.clip((a*(1-q)+g*q)*l, 0, 1); b = a*w + b*(1-w); i = Image.fromarray((b*255).astype("uint8")); i.save(S / f"peau_{k}.png")
    z = i.crop((0, 0, 960, 1520)); f = Image.new("RGB", (1920, 1520)); f.paste(z, (960, 0)); f.paste(z.transpose(Image.FLIP_LEFT_RIGHT), (0, 0)); f.resize((1024, 1024), Image.LANCZOS).save(S / f"visage_obscur_{k}.png")
