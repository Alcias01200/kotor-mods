"""Tete B (texture d'origine du jeu, 256 px), etape 0 : remise a l'endroit, agrandissement doux -> vanille_1024.png. Aucun fichier d'un autre mod."""
from pathlib import Path
from PIL import Image, ImageFilter
D = Path(r"D:\CerveauIA\travaux\portrait_exilee"); t = Image.open(D / "origine/pfhc03.tga").convert("RGBA").transpose(Image.FLIP_TOP_BOTTOM)
t.save(D / "tete_B/vanille_256.png"); g = t.resize((1024, 1024), Image.BICUBIC).convert("RGB").filter(ImageFilter.GaussianBlur(1.6)); g.save(D / "tete_B/vanille_1024.png")
a = t.split()[3]; print("alpha", a.getextrema())
