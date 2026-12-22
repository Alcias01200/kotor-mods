from PIL import Image, ImageFilter
R=r"D:\CerveauIA\travaux\revan_k1"
t=Image.open(R+r"\base\PMHC02.png").convert("RGB")
c=t.crop((0,0,256,416))
full=Image.new("RGB",(512,416)); full.paste(c.transpose(Image.FLIP_LEFT_RIGHT),(0,0)); full.paste(c,(256,0))
big=full.resize((1024,832),Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5))
big.save(R+r"\visage_miroir_1024.png"); print(big.size)
