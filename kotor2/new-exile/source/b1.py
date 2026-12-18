"""Tete B, etape 1 : decoupes agrandies de l'oreille et de l'iris (texture d'origine)."""
from pathlib import Path
from PIL import Image, ImageFilter
D = Path(r"D:\CerveauIA\travaux\portrait_exilee\tete_B"); t = Image.open(D / "vanille_256.png").convert("RGB")
g = lambda im, b, f: im.crop(b).resize((1024, 1024), Image.BICUBIC).filter(ImageFilter.GaussianBlur(f))
g(t, (88, 100, 160, 172), 6).save(D / "oreille.png")
z = t.crop((0, 222, 16, 254)); m = Image.new("RGB", (32, 32)); m.paste(z, (16, 0)); m.paste(z.transpose(Image.FLIP_LEFT_RIGHT), (0, 0)); m.resize((1024, 1024), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10)).save(D / "iris.png")
o = Image.new("RGB", (2048, 1024)); o.paste(Image.open(D / "oreille.png")); o.paste(Image.open(D / "iris.png"), (1024, 0)); o.save(D / "vis1.png")
