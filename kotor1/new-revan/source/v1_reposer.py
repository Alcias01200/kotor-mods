import sys
from PIL import Image, ImageFilter, ImageDraw
R=r"D:\CerveauIA\travaux\revan_k1"
src,dst=sys.argv[1],sys.argv[2]
t=Image.open(R+r"\base\PMHC02.png").convert("RGB").resize((2048,2048),Image.BICUBIC)
r=Image.open(src).convert("RGB").crop((512,0,1024,832)).resize((1024,1664),Image.LANCZOS)
m=Image.new("L",(1024,1664),0); d=ImageDraw.Draw(m); d.rectangle((0,0,1024-60,1664-60),fill=255); m=m.filter(ImageFilter.GaussianBlur(25))
# ne pas peindre sur les morceaux de cheveux/oreille du bord : masque limite a la peau de l'original (zone sans cheveux)
t.paste(r,(0,0),m); t.save(dst); print("ok")
