from PIL import Image
A=r"D:\CerveauIA\travaux\portrait_exilee"; a=Image.open(A+r"\F0.png").convert("RGB"); b=Image.open(r"D:\CerveauIA\invites\image\essais\retouche_00036_.png").convert("RGB")
o=Image.blend(a,b,.6); o.save(A+r"\age\F0_age.png"); o.save(A+r"\age\pour_le_jeu\po_pexile0.tga")
s=Image.new("RGB",(1800,900)); s.paste(a.resize((900,900),Image.LANCZOS),(0,0)); s.paste(o.resize((900,900),Image.LANCZOS),(900,0)); s.save(A+r"\age\portrait_avant_apres.png")
r=Image.open(A+r"\age\r4.png").crop((0,0,2480,720)); r.save(A+r"\age\visages_v2.png")
