from PIL import Image, ImageFilter
R="D:/CerveauIA/travaux/revan_k1/"
noms=["vignette_revan_v1"]+[f"vignette_obscur_{k}" for k in (1,2,3,4)]
ims=[]
for n in noms:
    a=Image.open(R+n+".png").convert("RGB")
    a=a.crop((6,0,1024,1024)).resize((1024,1024),Image.LANCZOS)          # liseré du bord gauche retiré
    a=a.filter(ImageFilter.UnsharpMask(radius=2.2,percent=90,threshold=2)).filter(ImageFilter.UnsharpMask(radius=0.8,percent=60,threshold=1))
    a.save(R+n+"_net.png"); ims.append(a.resize((400,400),Image.LANCZOS))
o=Image.new("RGB",(2000,400)); [o.paste(im,(400*k,0)) for k,im in enumerate(ims)]; o.save(R+"vignettes_obscur_net.png")
o2=Image.new("RGB",(1024,512)); o2.paste(Image.open(R+"vignette_revan_v1.png").convert("RGB").crop((256,256,768,768)),(0,0)); o2.paste(Image.open(R+"vignette_revan_v1_net.png").crop((256,256,768,768)),(512,0)); o2.save(R+"nettete_avant_apres.png")
