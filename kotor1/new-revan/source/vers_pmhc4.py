"""Porte le visage du Revan (texture sur PMHC2 modifie) sur le modele PMHC4 (cheveux longs, visage ovale).
vers_pmhc4.py texture_revan.png modele_revan.mdl sortie.png [assombrir_cheveux]"""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
R=Path(r"D:\CerveauIA\travaux\revan_k1")
s=(R/"apercu3d_k1.py").read_text("utf-8").replace("np.clip(s[garde, :3]*li[garde], 0, 1)","np.clip(s[garde, :3], 0, 1)"); P={"__name__":"plat"}; exec(compile(s,"plat","exec"),P)
T=1600
def reperes(M):
    tout=np.concatenate([m[1] for m in M]); c=(tout.min(0)+tout.max(0))/2; e=T*.92/(tout.max(0)-tout.min(0)).max(); d={}
    for n,V,_,_,_ in M: d[n.lower()]=(T/2-(V[:,0].mean()-c[0])*e, T/2-(V[:,2].mean()-c[2])*e)
    return d,c,e
pts=lambda r:np.array([r["eyela"],r["eyera"],r["teethua"]])
src,mdl,dst=sys.argv[1],sys.argv[2],sys.argv[3]; sombre=float(sys.argv[4]) if len(sys.argv)>4 else 0
A=P["lire"](mdl); C=P["lire"](R/"base/pmhc04.mdl")
fa=np.asarray(P["rendu"](A,np.asarray(Image.open(src).convert("RGBA")).astype(float)/255,0,T,1)).astype(float)
ra,_,_=reperes(A); rc,cc,ec=reperes(C); pa,pc=pts(ra),pts(rc)
X=np.linalg.solve(np.c_[pc,np.ones(3)],pa)   # point de C -> point de A (pour echantillonner fa)
fa2=np.asarray(Image.fromarray(fa.astype("uint8")).transform((T,T),Image.AFFINE,(X[0,0],X[1,0],X[2,0],X[0,1],X[1,1],X[2,1]),Image.BICUBIC)).astype(float)
yy,xx=np.mgrid[0:T,0:T]; ex=pc[:2,0].mean(); ey=pc[:2,1].mean(); my=pc[2,1]; dy=my-ey; dx=abs(pc[0,0]-pc[1,0])
zone=np.exp(-(((xx-ex)/(1.15*dx))**4)-(((yy-(ey+my)/2-.25*dy)/(1.25*dy))**4))
fond=np.array([.36,.30,.25])*255; zone*=(np.abs(fa2-fond).sum(-1)>8)
tex=np.asarray(Image.open(R/"base/PMHC04.png").convert("RGB").resize((2048,2048),Image.BICUBIC)).astype(float); N=2048
acc=np.zeros((N,N,3)); wsum=np.zeros((N,N)); zt=np.zeros((N,N)); cheveux=np.zeros((N,N)); FX=np.full((N,N),-1.); FY=np.full((N,N),-1.); H=np.zeros((N,N),bool)
for n,V,Nm,U,F in C:
    nl=n.lower()
    if nl not in ("head02","object01"): continue
    sx=T/2-(V[:,0]-cc[0])*ec; sy=T/2-(V[:,2]-cc[2])*ec; nz=Nm[:,1]
    for f in F:
        x=U[f,0]*(N-1); y=(1-U[f,1])*(N-1); D=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(D)<1e-9 or x.min()<0 or x.max()>N or y.min()<0 or y.max()>N: continue
        gy,gx=np.mgrid[int(y.min()):min(N,int(y.max())+2),int(x.min()):min(N,int(x.max())+2)]
        b0=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/D; b1=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/D; b2=1-b0-b1; ok=(b0>-.01)&(b1>-.01)&(b2>-.01)
        if nl=="object01": cheveux[gy[ok],gx[ok]]=1; continue
        H[gy[ok],gx[ok]]=True
        if nz[f].mean()<.15: continue
        b=np.stack([b0,b1,b2],-1)[ok]; px=np.clip(b@sx[f],0,T-1).astype(int); py=np.clip(b@sy[f],0,T-1).astype(int); w=np.clip(b@nz[f],0,1)
        acc[gy[ok],gx[ok]]=fa2[py,px]; wsum[gy[ok],gx[ok]]=w; zt[gy[ok],gx[ok]]=zone[py,px]; FX[gy[ok],gx[ok]]=b@sx[f]; FY[gy[ok],gx[ok]]=b@sy[f]
m=np.clip((wsum-.45)/.3,0,1)*np.clip(zt,0,1)
m=np.asarray(Image.fromarray((m*255).astype("uint8")).filter(ImageFilter.GaussianBlur(8))).astype(float)/255
sel=m>.5
# teint : on garde celui du Revan sur le visage, et on accorde le reste de la peau de PMHC4 (cou, oreilles) a ce teint
gain=acc[sel].mean(0)/tex[sel].mean(0)
peau=(1-cheveux)*np.clip((tex.mean(-1)-110)/40,0,1)   # le gain de teint ne touche pas les cheveux sombres (sinon reflets violets)
tex2=tex*(1+(gain-1)*peau[...,None])
out=tex2*(1-m[...,None])+acc*m[...,None]
np.savez_compressed(R/"carte4.npz",FX=FX.astype("float32"),FY=FY.astype("float32"),W=wsum.astype("float32"),M=m.astype("float32"),C=cheveux.astype("uint8"),H=H,pc=pc)
if sombre: 
    h=np.asarray(Image.fromarray((cheveux*255).astype("uint8")).filter(ImageFilter.GaussianBlur(3))).astype(float)[...,None]/255
    gris=out.mean(-1,keepdims=True); brun=gris*np.array([.62,.50,.46])*(1-sombre)+gris*np.array([.55,.45,.42])*sombre
    out=out*(1-h)+brun*h
Image.fromarray(np.clip(out,0,255).astype("uint8")).save(dst); print("ok", sel.sum(), "gain", gain.round(2))
