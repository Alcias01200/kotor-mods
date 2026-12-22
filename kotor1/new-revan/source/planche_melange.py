from PIL import Image
R="D:/CerveauIA/travaux/revan_k1/"
ims=[Image.open(R+n) for n in ('apercu_v3.png','apercu_m05.png','apercu_m10.png','apercu_pmhc04.png')]; ims[0]=ims[0].crop((0,560,2240,1120))
o=Image.new('RGB',(2240,2240)); [o.paste(im.crop((0,0,2240,560)),(0,560*k)) for k,im in enumerate(ims)]; o.resize((1120,1120)).save(R+'planche_melange.png')
