"""Melange des textures, version image : etape « face » = vue de face melangee a part de PMHC4 (a retoucher), etape « reporter » = la vue retouchee est reportee sur la texture.
Ancienne version (rapport de luminosite) : melange_texture.py. : donne au Revan (PMHC2 retravaille) une part du modele peint de PMHC4 (le Revan de Alcias01200).
Vue de face sans eclairage des deux tetes, calage sur les yeux et la bouche, rapport des luminosites floutees (creux, pommettes, machoire),
puis report sur la texture par projection inverse. melange_texture.py texture_entree.png modele.mdl part sortie.png"""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
R=Path(r"D:\CerveauIA\travaux\revan_k1")
s=(R/"apercu3d_k1.py").read_text("utf-8").replace("np.clip(s[garde, :3]*li[garde], 0, 1)","np.clip(s[garde, :3], 0, 1)"); P={"__name__":"plat"}; exec(compile(s,"plat","exec"),P)
T=1600
def reperes(M):
    tout=np.concatenate([m[1] for m in M]); c=(tout.min(0)+tout.max(0))/2; e=T*.92/(tout.max(0)-tout.min(0)).max()
    ec=lambda V:(T/2-(V[:,0]-c[0])*e, T/2-(V[:,2]-c[2])*e)
    d={}
    for n,V,_,_,_ in M:
        x,y=ec(V); d[n.lower()]=(x.mean(),y.mean())
    return d,c,e
def plat(M,tex): return np.asarray(P["rendu"](M,np.asarray(Image.open(tex).convert("RGBA")).astype(float)/255,0,T,1)).astype(float)
mode,src,mdl,part,dst=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),sys.argv[5]
A=P["lire"](mdl); C=P["lire"](R/"base/pmhc04.mdl")
fa=plat(A,src); fc=plat(C,R/"base/PMHC04.png"); ra,ca,ea=reperes(A); rc,cc,ec_=reperes(C)
def pts(r): return np.array([r["eyela"],r["eyera"],r.get("teethua",r.get("teethla"))])
pa,pc=pts(ra),pts(rc)
# affine : points de A -> points de C (3 points, solution exacte)
Ma=np.c_[pa,np.ones(3)]; X=np.linalg.solve(Ma,pc)       # [x y 1] @ X = pc
img=Image.fromarray(fc.astype("uint8")); coeffs=(X[0,0],X[1,0],X[2,0],X[0,1],X[1,1],X[2,1])
fc2=np.asarray(img.transform((T,T),Image.AFFINE,coeffs,Image.BICUBIC)).astype(float)
L=lambda a:a.mean(-1)
fond=np.array([.36,.30,.25])*255
peau=(np.abs(fa-fond).sum(-1)>8)&(np.abs(fc2-fond).sum(-1)>8)
# zone de visage : des sourcils au menton, entre les tempes (en coordonnees de A)
yy,xx=np.mgrid[0:T,0:T]; ex=(pa[0,0]+pa[1,0])/2; ey=pa[:2,1].mean(); my=pa[2,1]; dy=my-ey; dx=abs(pa[0,0]-pa[1,0])
zone=np.exp(-(((xx-ex)/(1.25*dx))**4)-(((yy-(ey+my)/2-.15*dy)/(1.15*dy))**4))
# pas les yeux eux-memes (iris de couleur differente)
for (x0,y0) in (pa[:2] if sys.argv[-1]!="teint_libre" else []): zone*=1-np.exp(-((xx-x0)/(.22*dx))**2-((yy-y0)/(.12*dx))**2)
zone*=peau
B=(int(ex-512),int((ey+my)/2-512),int(ex+512),int((ey+my)/2+512))
if mode=="face":
    w=(part*zone)[...,None]
    mel=fa*(1-w)+fc2*w
    Image.fromarray(np.clip(mel,0,255).astype("uint8")).crop(B).save(dst)
    Image.fromarray((zone*255).astype("uint8")).crop(B).save(R/"zone_face.png"); print("cadre",B); sys.exit()
# reporter : dst = texture de sortie ; part = force du report ; mdl/src comme avant ; image retouchee dans sys.argv[6]
ret=np.zeros((T,T,3)); ret[B[1]:B[3],B[0]:B[2]]=np.asarray(Image.open(sys.argv[6]).convert("RGB")).astype(float)
tex=np.asarray(Image.open(src).convert("RGB")).astype(float); N=tex.shape[0]
acc=np.zeros((N,N,3)); wsum=np.zeros((N,N)); zt=np.zeros((N,N)); c=ca; e=ea
for n,V,Nm,U,F in A:
    if n.lower()!="head": continue
    sx=T/2-(V[:,0]-c[0])*e; sy=T/2-(V[:,2]-c[2])*e; nz=Nm[:,1]
    for f in F:
        if nz[f].mean()<.15: continue
        x=U[f,0]*(N-1); y=(1-U[f,1])*(N-1); D=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(D)<1e-9 or x.min()<0 or x.max()>N or y.min()<0 or y.max()>N: continue
        gy,gx=np.mgrid[int(y.min()):min(N,int(y.max())+2),int(x.min()):min(N,int(x.max())+2)]
        b0=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/D; b1=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/D; b2=1-b0-b1; ok=(b0>-.01)&(b1>-.01)&(b2>-.01)
        b=np.stack([b0,b1,b2],-1)[ok]; px=np.clip(b@sx[f],0,T-1).astype(int); py=np.clip(b@sy[f],0,T-1).astype(int); w=np.clip(b@nz[f],0,1)
        acc[gy[ok],gx[ok]]=ret[py,px]; wsum[gy[ok],gx[ok]]=w; zt[gy[ok],gx[ok]]=zone[py,px]
# zone elargie (le masque des yeux ne compte plus : la retouche les a deja accordes)
m=np.clip((wsum-.45)/.3,0,1)*np.clip(zt*1.0,0,1)
# teint : la couleur moyenne reste celle de la texture d'entree (raccord avec le cou et les oreilles)
sel=m>.5
if len(sys.argv)<8 or sys.argv[7]!="teint_libre": acc=acc*(tex[sel].mean(0)/np.maximum(acc[sel].mean(0),1))
m=np.asarray(Image.fromarray((m*255).astype("uint8")).filter(ImageFilter.GaussianBlur(6))).astype(float)/255*part
out=tex*(1-m[...,None])+acc*m[...,None]
Image.fromarray(np.clip(out,0,255).astype("uint8")).save(dst); print("ok", (m>.5).sum())