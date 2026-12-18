"""Assombrit et refroidit les etapes du cote obscur ; le visage est moins assombri que le fond."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageChops
B = Path(r"D:\CerveauIA\travaux\portrait_exilee"); E = Path(r"D:\CerveauIA\invites\image\essais")
m = Image.new("L", (1024, 1024), 0); ImageDraw.Draw(m).ellipse((90, 120, 660, 820), fill=255); m = m.filter(ImageFilter.GaussianBlur(90))
for n, src, sat, fond, visage, teinte in ((1, "retouche_00014_.png", .80, .72, .95, (.96, .98, 1.04)),
                                          (2, "retouche_00015_.png", .60, .45, .88, (.95, .98, 1.08)),
                                          (3, "retouche_00016_.png", .50, .24, .85, (.97, .97, 1.08))):
    i = ImageEnhance.Color(Image.open(E / src).convert("RGB")).enhance(sat)
    i = Image.merge("RGB", [c.point(lambda v, k=k: min(255, int(v * k))) for c, k in zip(i.split(), teinte)])
    Image.composite(ImageEnhance.Brightness(i).enhance(visage), ImageEnhance.Brightness(i).enhance(fond), m).save(B / f"B{n}.png")
