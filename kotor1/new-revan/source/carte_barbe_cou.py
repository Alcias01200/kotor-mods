"""Carte de la barbe du cou, calculee en 3D sur m10.mdl puis projetee dans la texture :
devant et cotes du cou (pas la nuque), du dessous de la machoire jusqu'a la naissance du cou. -> carte_barbe_cou.npy"""
import sys, numpy as np
sys.path.insert(0, r"D:\CerveauIA\travaux\revan_k1")
from apercu3d_k1 import lire
M=lire(r"D:\CerveauIA\travaux\revan_k1\m10.mdl"); N=2048
V=np.concatenate([m[1] for m in M]); U=np.concatenate([m[3] for m in M])
c=(V.min(0)+V.max(0))/2; Hh=V[:,2].max()-V[:,2].min()
tex_y=(1-U[:,1]%1)*N; tex_x=(U[:,0]%1)*N
nez=np.argmin((tex_x-40)**2+(tex_y-900)**2); front=V[nez,:2]-c[:2]; front/=np.linalg.norm(front)
menton=(tex_x<300)&(tex_y>1450)&(tex_y<1620); zm=V[menton,2].min()
print("front",front.round(2),"menton z",round(zm,3),"hauteur",round(Hh,3), "z cou min", round(V[:,2].min(),3))
alpha=np.zeros((N,N)); cnt=np.zeros((N,N))
for n,Vm,_,Um,F in M:
    d=Vm[:,:2]-c[:2]; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; cs=d@front
    cote=np.clip((cs+0.15)/0.45,0,1)                       # devant et cotes, rien derriere les oreilles
    z=Vm[:,2]; haut=zm+0.06*Hh                              # un peu au-dessus du bas du menton (dessous de la machoire)
    bas=zm-0.11*Hh                                          # naissance du cou
    vert=np.clip((z-bas)/(haut-bas),0,1)**0.8*(z<haut+0.04*Hh)
    w=cote*vert
    tx=(Um[:,0]%1)*N; ty=(1-Um[:,1]%1)*N
    for f in F:
        if not (ty[f]>1300).all(): continue                 # seulement la zone du cou dans la texture
        x,y=tx[f],ty[f]
        if x.max()-x.min()>N/2: continue
        D=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(D)<1e-9: continue
        x0,x1,y0,y1=int(max(0,x.min())),int(min(N-1,x.max()+1)),int(max(0,y.min())),int(min(N-1,y.max()+1))
        gy,gx=np.mgrid[y0:y1+1,x0:x1+1]
        b0=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/D; b1=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/D; b2=1-b0-b1
        ok=(b0>=-.02)&(b1>=-.02)&(b2>=-.02)
        val=b0*w[f[0]]+b1*w[f[1]]+b2*w[f[2]]
        alpha[y0:y1+1,x0:x1+1][ok]=np.maximum(alpha[y0:y1+1,x0:x1+1][ok],val[ok])
np.save(r"D:\CerveauIA\travaux\revan_k1\carte_barbe_cou.npy",alpha.astype(np.float32))
from PIL import Image; Image.fromarray((alpha*255).astype("uint8")).resize((512,512)).save(r"C:\Users\USER\AppData\Local\Temp\claude\s\529523467166\scratchpad\carte_cou.png"); print("max",alpha.max())
