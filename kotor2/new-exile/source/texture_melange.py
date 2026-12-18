"""Texture du melange : memes peintures que la tete B, avec le modele du visage C (creux sous la pommette, machoire dessinee, levres un peu plus soutenues)."""
import numpy as np
from pathlib import Path
from PIL import Image
D = Path(r"D:\CerveauIA\travaux\portrait_exilee"); Y, X = np.mgrid[0:2048, 0:2048]; w = np.asarray(Image.open(D/"tete_B/masque_cheveux.png")).astype(float)/255
def ell(cx, cy, l, e, ang): a = np.radians(ang); dx, dy = X-cx, Y-cy; return np.exp(-((dx*np.cos(a)+dy*np.sin(a))/l)**2-((-dx*np.sin(a)+dy*np.cos(a))/e)**2)
creux = ell(650, 930, 260, 85, -42); pom = ell(560, 760, 190, 70, -35); mach = ell(520, 1370, 330, 75, -28)
# bouche : la ligne peinte est remontee sur la fente du modele (y = 1157 au centre, 1163 a x = 190, 1170 a x = 371)
ligne = np.interp(X[0], [0, 120, 250, 320, 400], [1168, 1182, 1199, 1199, 1199]); fente = np.interp(X[0], [0, 143, 190, 371, 400], [1157, 1156, 1163, 1170, 1170]); dep = (ligne-fente)[None]*np.exp(-((Y-fente[None])/95.)**4)*np.clip((470-X)/120, 0, 1); YS = np.clip(Y+dep, 0, 2046); Y0 = YS.astype(int); FY = (YS-Y0)[..., None]
ombre = np.exp(-((Y-fente[None])/7.)**2)*np.clip((X-150)/60, 0, 1)*np.clip((385-X)/60, 0, 1)
for s, o, f in (("v9", "v9", 1.), ("obscur_fort_1", "d1", .9), ("obscur_fort_2", "d2", .6), ("obscur_fort_3", "d3", .5)):
    t = Image.open(D/f"tete_B/{s}.tga"); a = np.asarray(t.convert("RGB")).astype(float)/255; a = a[Y0, X]*(1-FY)+a[Y0+1, X]*FY; a = a*(1-ombre[..., None]*np.array([.22, .28, .28])); k = f*(1-w)
    a = a*(1-(creux*k*.20)[..., None]*np.array([.75, 1., 1.05]))*(1-(mach*k*.14)[..., None]*np.array([.8, 1., 1.]))*(1+(pom*k*.05)[..., None]); i = Image.fromarray((np.clip(a, 0, 1)*255).astype("uint8")).convert("RGBA"); i.putalpha(t.split()[3]); i.save(D/f"tete_M/{o}.tga")
