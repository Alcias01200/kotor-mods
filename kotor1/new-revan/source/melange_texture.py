"""Melange des textures : donne au Revan (PMHC2 retravaille) une part du modele peint de PMHC4 (le Revan de Alcias01200).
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
src,mdl,part,dst=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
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
for (x0,y0) in pa[:2]: zone*=1-np.exp(-((xx-x0)/(.22*dx))**2-((yy-y0)/(.12*dx))**2)
zone*=peau
fl=lambda a,r:np.asarray(Image.fromarray(np.clip(a,0,255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))).astype(float)
la=fl(np.repeat(L(fa)[...,None],3,-1),18)[...,0]+1; lc=fl(np.repeat(L(fc2)[...,None],3,-1),18)[...,0]+1
# on retire l'ecart de teint global : seul le modele (creux et bosses) passe
k=(lc/lc[zone>.5].mean())/(la/la[zone>.5].mean())
rap=np.clip(k,0.7,1.3)**(part*zone)
Image.fromarray(np.clip((rap-0.7)/0.6*255,0,255).astype("uint8")).save(R/"rapport_face.png")
# report sur la texture
tex=np.asarray(Image.open(src).convert("RGB")).astype(float); N=tex.shape[0]; out=tex.copy()
M=A; tout=np.concatenate([m[1] for m in M]); c=ca; e=ea; acc=np.zeros((N,N)); wsum=np.zeros((N,N))
for n,V,Nm,U,F in M:
    if n.lower()!="head": continue
    sx=T/2-(V[:,0]-c[0])*e; sy=T/2-(V[:,2]-c[2])*e; nz=Nm[:,1]
    for f in F:
        if nz[f].mean()<.15: continue
        x=U[f,0]*(N-1); y=(1-U[f,1])*(N-1); D=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(D)<1e-9 or x.min()<0 or x.max()>N or y.min()<0 or y.max()>N: continue
        gy,gx=np.mgrid[int(y.min()):min(N,int(y.max())+2),int(x.min()):min(N,int(x.max())+2)]
        b0=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/D; b1=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/D; b2=1-b0-b1; ok=(b0>-.01)&(b1>-.01)&(b2>-.01)
        b=np.stack([b0,b1,b2],-1)[ok]; px=np.clip(b@sx[f],0,T-1).astype(int); py=np.clip(b@sy[f],0,T-1).astype(int); w=np.clip(b@nz[f],0,1)
        acc[gy[ok],gx[ok]]=rap[py,px]; wsum[gy[ok],gx[ok]]=w
m=np.clip((wsum-.15)/.25,0,1); fac=1+(acc-1)*m
out=np.clip(tex*fac[...,None],0,255); Image.fromarray(out.astype("uint8")).save(dst); print("ok, texels touches",(m>0).sum(), "rapport min/max",round(float(acc[m>0].min()),2),round(float(acc[m>0].max()),2))
