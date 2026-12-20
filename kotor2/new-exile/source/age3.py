"""Exilee plus agee : detail de retouche_00034_ (vue de face) + rides peintes sur la vue de face, reprojetes sur la texture publiee. -> a1..a3.tga"""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G, map_coordinates
R=Path(r"D:\CerveauIA\travaux\portrait_exilee"); A=R/"age"; N=2048; K=1024
src=Image.open(R/"pour_le_jeu/PFHX01.tga"); al=src.split()[3]; b=np.asarray(src.convert("RGB")).astype(float)/255; w=np.asarray(Image.open(R/"tete_B/masque_cheveux.png")).astype(float)/255
F0=np.asarray(Image.open(A/"face_plate.png").convert("RGB")).astype(float)/255; F1=np.asarray(Image.open(r"D:\CerveauIA\invites\image\essais\retouche_00034_.png").convert("RGB")).astype(float)/255
flou=lambda a,r: np.stack([G(a[...,c],r) for c in range(3)],-1)
Y,X=np.mgrid[0:K,0:K].astype(float)
def ell(cx,cy,l,e,ang=0,p=1.): t=np.radians(ang); dx,dy=X-cx,Y-cy; return np.exp(-((((dx*np.cos(t)+dy*np.sin(t))/l)**2+((-dx*np.sin(t)+dy*np.cos(t))/e)**2)**p))
def trait(pts,larg,fl):
    S=4; im=Image.new("L",(K*S//2,K*S),0); d=ImageDraw.Draw(im); P=np.array(pts,float); t=np.linspace(0,len(P)-1,300); xs=np.interp(t,range(len(P)),P[:,0]); ys=np.interp(t,range(len(P)),P[:,1]); n=41; k=np.hanning(n); k/=k.sum()
    xs=np.convolve(np.pad(xs,n//2,"reflect",reflect_type="odd"),k,"valid"); ys=np.convolve(np.pad(ys,n//2,"reflect",reflect_type="odd"),k,"valid")
    for i,(x,y) in enumerate(zip(xs,ys)): r=larg*S*(.15+.85*np.sin(np.pi*i/299)**.8); d.ellipse([x*S-r,y*S-r,x*S+r,y*S+r],fill=255)
    o=np.zeros((K,K)); o[:,:K//2]=np.asarray(im.resize((K//2,K),Image.LANCZOS)).astype(float)/255; return np.clip(G(np.maximum(o,o[:,::-1]),fl)*(1+fl*.35),0,1)
# masque du visage : ni cheveux, ni yeux, ni sourcils, ni levres
oeil=ell(354,430,92,40,0,2.5); sour=ell(345,352,108,24,-4,2.5); bouche=ell(512,772,165,62,0,2.5); nez=ell(512,628,62,26,0,2)
m=1-np.clip(oeil+sour+bouche+nez*.8,0,1); m=np.where(X<=512,m,m[:,::-1])
sym=lambda a: np.where((X<512)[...,None],a,a[:,::-1]); F0s,F1s=sym(F0),sym(F1)
fin=F1s/np.clip(flou(F1s,5),.03,None); moy=flou(F1s,5)/np.clip(flou(F1s,42),.03,None)/np.clip(flou(F0s,5)/np.clip(flou(F0s,42),.03,None),.4,None); moy=np.clip(moy,.80,1.16)
front=sum(trait(p,l,1.7)*f for p,l,f in (([(338,236),(372,225),(410,226),(450,221),(482,226),(512,225)],1.7,.75),([(304,270),(340,258),(378,255),(420,250),(462,257),(512,256)],2.0,.95),([(388,291),(420,285),(455,288),(490,284)],1.5,.45)))
irr=G(np.random.default_rng(5).normal(size=(K,K)),16); irr/=irr.std(); front=front*np.clip(.85+.28*irr,.3,1.2)
lion=trait([(488,370),(484,350),(486,330)],1.9,2.0)*.55
oie=sum(trait(p,1.5,.9) for p in ([(262,428),(240,418),(214,404)],[(262,440),(236,441),(206,437)],[(266,452),(242,462),(216,471)]))
poche=trait([(436,462),(405,484),(360,491),(315,482),(285,464)],2.2,1.6); poche2=trait([(424,486),(390,508),(345,510),(308,498)],1.6,2.2)*.6
sillon=trait([(447,606),(424,638),(404,672),(392,704)],4.2,5.0)*.95+trait([(446,612),(424,640),(406,668)],1.6,1.8)*.35; amer=trait([(380,788),(372,812),(375,832)],2.4,4.0)*.5
cerne=ell(365,474,78,21,3,1.4)+.6*ell(425,455,30,26,0,1.2); cerne=np.maximum(cerne,cerne[:,::-1]); cerne=np.clip(cerne,0,1)*(1-np.maximum(oeil,oeil[:,::-1])*.85)
joue=ell(255,600,120,100); joue=np.maximum(joue,joue[:,::-1])
C=np.load(A/"carte.npy"); ok=C[...,2]; poids=np.clip((ok-.22)/.35,0,1)
# bords du visage : fondu vers la racine des cheveux
pt=G(1-w,14)**2; poids=poids*np.clip((pt-.25)/.6,0,1); poids[1480:]=0; poids[:,1000:]=0
def pose(f): return np.stack([map_coordinates(f[...,c],[C[...,1],C[...,0]],order=1,mode="nearest") for c in range(f.shape[2])],-1)
rng=np.random.default_rng(11); g=sum(p*G(rng.normal(size=(N,N)),k)*k for k,p in ((1.2,.6),(2.4,1.),(5,.7))); g/=g.std(); peau=(1-w)*np.clip((1000-np.mgrid[0:N,0:N][1])/60,0,1); peau[1640:,:420]=0
for nom,q,c in (("a1",.6,.6),("a2",1.,1.),("a3",1.15,1.5)):
    f=np.ones((K,K,3)); f*=1+(fin-1)*(m*min(q,1.2)*1.0)[...,None]; f*=1+(moy-1)*(m*q*.9)[...,None]
    for t,k,tt in ((front,.17,(.7,1,1.05)),(lion,.17,(.7,1,1.05)),(oie,.20,(.7,1,1.05)),(poche,.19,(.75,1.05,.95)),(poche2,.12,(.8,1.05,.95)),(sillon,.16,(.7,1,1.05)),(amer,.13,(.7,1,1.05)),(cerne,.17,(.95,1.1,.80))): f*=1-(np.clip(t,0,1)*k*c)[...,None]*np.array(tt)
    # petit reflet sous chaque pli : donne du relief
    for t,dy in ((front,4),(poche,5)): f*=1+(np.clip(np.roll(t,dy,0)-t,0,1)*.05*c)[...,None]
    P=pose(f); a=b*(1+(P-1)*poids[...,None]); L=(a@[.3,.59,.11])[...,None]
    j=(pose(joue[...,None])[...,0]*poids*.30*c)[...,None]; a=a*(1-j)+L*np.array([1.17,.965,.85])*j
    YY,XX=np.mgrid[0:N,0:N]; le=np.exp(-(((XX/262)**2+((YY-1180)/100)**2)**2.5))[...,None]*.30*c; a=a*(1-le)+L*np.array([1.32,.89,.83])*le
    a=a*(1+(g*peau*.013*c)[...,None])
    o=Image.fromarray((np.clip(a,0,1)*255).round().astype("uint8")).convert("RGBA"); o.putalpha(al); o.save(A/f"{nom}.tga")
