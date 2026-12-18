"""Efface le lisere orange a la naissance des cheveux (stade 3) : toute teinte orangee (vert > bleu) hors du globe de l'oeil devient gris violet."""
import shutil
import numpy as np
from pathlib import Path
from PIL import Image
M = Path(__file__).parent/"tete_M"; s = M/"d3_avant_lisere.tga"
if not s.exists(): shutil.copy2(M/"d3.tga", s)
im = Image.open(s).convert("RGBA"); a = np.asarray(im).astype(float); r, v, b = a[..., 0], a[..., 1], a[..., 2]; m = np.clip((v-b-2)/6, 0, 1)*np.clip((r-b-6)/10, 0, 1); m[1720:, :330] = 0      # globe garde
l = a[..., :3] @ [.3, .59, .11]; g = np.stack([l*1.01, l*.985, l*1.02], -1); a[..., :3] = a[..., :3]*(1-m[..., None]) + g*m[..., None]; print("pixels touches %", round(100*(m > .1).mean(), 2))
Image.fromarray(a.clip(0, 255).round().astype("uint8"), "RGBA").save(M/"d3.tga")
