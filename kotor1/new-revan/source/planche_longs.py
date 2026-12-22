from PIL import Image
R="D:/CerveauIA/travaux/revan_k1/"
a=Image.open(R+"apercu4_v3.png"); b=Image.open(R+"apercu_v5.png").crop((0,560,2240,1120)); c=Image.open(R+"apercu_pmhc04.png")
o=Image.new("RGB",(2240,1680)); o.paste(b,(0,0)); o.paste(a,(0,560)); o.paste(c,(0,1120)); o.resize((1493,1120)).save(R+"planche_cheveux_longs.png")
