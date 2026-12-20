"""Outils : vue de face du modele sans eclairage (pour l'outil retoucher) et projection inverse d'une vue de face vers la texture.
La texture est tres deformee au front et aux tempes : des rides peintes a plat y font des motifs. On les dessine donc sur la vue de face."""
import sys, numpy as np
from pathlib import Path
from PIL import Image
R=Path(r"D:\CerveauIA\travaux\portrait_exilee"); A=R/"age"; sys.path.insert(0,str(R))
s=(R/"apercu3d.py").read_text("utf-8").replace("np.clip(s[garde, :3]*li[garde], 0, 1)","np.clip(s[garde, :3], 0, 1)"); P={"__name__":"plat"}; exec(compile(s,"plat","exec"),P)
M=P["lire"](R/"tete_M/m09f.mdl"); T=1800; CX,CY=900,770; B=(CX-512,CY-512,CX+512,CY+512)
def face(t): return P["rendu"](M,np.asarray(Image.open(t).convert("RGBA")).astype(float)/255,0,T,1).crop(B)
def carte(N=2048):
    """Pour chaque texel : position x, y dans la vue de face, et poids (orientation vers la camera)."""
    tout=np.concatenate([m[1] for m in M]); c=(tout.min(0)+tout.max(0))/2; e=T*.92/(tout.max(0)-tout.min(0)).max(); C=np.zeros((N,N,3)); 
    for n,V,Nm,U,F in M:
        if "eye" in n.lower() or "hair" in n.lower() or "pony" in n.lower() or "teeth" in n.lower() or "tongue" in n.lower(): print("ignore",n); continue
        print("projete",n,len(F)); sx=T/2-(V[:,0]-c[0])*e-B[0]; sy=T/2-(V[:,2]-c[2])*e-B[1]; nz=Nm[:,1]
        for f in F:
            if sx[f].mean()>512: continue        # une seule moitie du visage, celle sans la meche
            x=U[f,0]*(N-1); y=(1-U[f,1])*(N-1); D=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
            if abs(D)<1e-9 or x.min()<-40 or x.max()>N or y.min()<0 or y.max()>N: continue
            gy,gx=np.mgrid[max(0,int(y.min())-1):min(N,int(y.max())+2),max(0,int(x.min())-1):min(N,int(x.max())+2)]
            b0=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/D; b1=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/D; b2=1-b0-b1; ok=(b0>-.02)&(b1>-.02)&(b2>-.02); b=np.stack([b0,b1,b2],-1)[ok]; w=b@nz[f]
            g=C[gy[ok],gx[ok]]; q=w>g[:,2]; C[gy[ok][q],gx[ok][q]]=np.stack([b@sx[f],b@sy[f],w],-1)[q]
    return C
if __name__=="__main__":
    face(R/"pour_le_jeu/PFHX01.tga").save(A/"face_plate.png"); C=carte(); np.save(A/"carte.npy",C.astype("float32")); print("texels",(C[...,2]>.3).sum())
    Image.fromarray((np.clip(C/[1024,1024,1],0,1)*255).astype("uint8")).resize((1024,1024)).save(A/"carte.png")
