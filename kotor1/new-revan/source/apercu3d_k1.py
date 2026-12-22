"""Apercu 3D d'une tete KOTOR 1 (en-tete de maillage K1 : 8 octets de moins que K2). apercu3d.py modele.mdl sortie.png texture1 [texture2...]  (une ligne par texture)"""
import struct, sys
import numpy as np
from pathlib import Path
from PIL import Image
def quat(w, x, y, z):
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def lire(mdl):
    d = Path(mdl).read_bytes()[12:]; mx = Path(mdl).with_suffix(".mdx").read_bytes()
    u = lambda o, f: struct.unpack_from("<" + f, d, o); noms = u(184, "III"); out = []
    def nom(i): o = u(u(noms[0] + 4*i, "I")[0], "I") if False else (u(noms[0] + 4*i, "I")[0],); s = d[o[0]:o[0]+32]; return s.split(b"\0")[0].decode("latin1")
    def noeud(o, R, t):
        ty, _, ni, _ = u(o, "HHHH"); p = np.array(u(o+16, "3f")); q = u(o+28, "4f"); t2 = R @ p + t; R2 = R @ quat(*q)
        if ty & 0x20:
            h = o + 80; fo, fc, _ = u(h+8, "III"); tex = d[h+88:h+120].split(b"\0")[0].decode("latin1")
            vs, _, vo, no, _, uo = u(h+252, "IIiiii"); vc = u(h+304, "H")[0]; mo = u(h+324, "I")[0]; rend = d[h+313]
            if fc and vc and tex.upper() != "NULL" and uo >= 0 and vs:
                g = lambda off, n: np.array([struct.unpack_from(f"<{n}f", mx, mo + k*vs + off) for k in range(vc)])
                F = np.array([u(fo + 32*k + 26, "HHH") for k in range(fc)])
                out.append((nom(ni), g(vo, 3) @ R2.T + t2, g(no, 3) @ R2.T, g(uo, 2), F))
        co, cc, _ = u(o+44, "III")
        for k in range(cc): noeud(u(co + 4*k, "I")[0], R2, t2)
    noeud(u(40, "I")[0], np.eye(3), np.zeros(3)); return out
SENS = -1
def rendu(M, tex, ang, T=560, ss=2):
    T *= ss; a = np.radians(ang); Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    img = np.ones((T, T, 3)) * [.36, .30, .25]; zb = np.full((T, T), -1e9); H, W = tex.shape[:2]
    tout = np.concatenate([m[1] for m in M]); c = (tout.min(0) + tout.max(0)) / 2; e = T * .92 / (tout.max(0) - tout.min(0)).max()
    L = np.array([-.45, .75, .5]); L = L / np.linalg.norm(L)
    for passe in (0, 1):
        for n, V, N, U, F in M:
            if ("alpha" in n.lower()) != bool(passe): continue
            P = (V - c) @ Rz.T; Q = N @ Rz.T; X = T/2 - P[:, 0]*e; Y = T/2 - P[:, 2]*e; Z = P[:, 1]
            for f in F:
                x, y = X[f], Y[f]; D = (y[1]-y[2])*(x[0]-x[2]) + (x[2]-x[1])*(y[0]-y[2])
                if abs(D) < 1e-9 or D*SENS <= 0: continue   # faces de dos invisibles, comme dans le jeu
                x0, x1, y0, y1 = max(0, int(x.min())), min(T-1, int(x.max())+1), max(0, int(y.min())), min(T-1, int(y.max())+1)
                if x0 > x1 or y0 > y1: continue
                gy, gx = np.mgrid[y0:y1+1, x0:x1+1]
                b0 = ((y[1]-y[2])*(gx-x[2]) + (x[2]-x[1])*(gy-y[2]))/D; b1 = ((y[2]-y[0])*(gx-x[2]) + (x[0]-x[2])*(gy-y[2]))/D; b2 = 1-b0-b1
                z = b0*Z[f[0]] + b1*Z[f[1]] + b2*Z[f[2]]; ok = (b0 >= -1e-6) & (b1 >= -1e-6) & (b2 >= -1e-6) & (z > zb[y0:y1+1, x0:x1+1])
                if not ok.any(): continue
                B = np.stack([b0, b1, b2], -1)[ok]; uv = B @ U[f]; nn = B @ Q[f]; nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
                fu = (uv[:, 0] % 1)*(W-1); fv = ((1-uv[:, 1]) % 1)*(H-1); iu, iv = fu.astype(int), fv.astype(int); ju, jv = np.minimum(iu+1, W-1), np.minimum(iv+1, H-1); du, dv = (fu-iu)[:, None], (fv-iv)[:, None]
                s = (tex[iv, iu]*(1-du) + tex[iv, ju]*du)*(1-dv) + (tex[jv, iu]*(1-du) + tex[jv, ju]*du)*dv
                garde = s[:, 3] > .4 if passe else np.ones(len(s), bool)
                li = np.clip(.62 + .55*np.clip(nn @ L, 0, 1), 0, 1.15)[:, None]; yy, xx = np.nonzero(ok); yy, xx = yy[garde]+y0, xx[garde]+x0
                img[yy, xx] = np.clip(s[garde, :3]*li[garde], 0, 1); zb[yy, xx] = z[ok][garde]
    return Image.fromarray((img*255).astype("uint8")).resize((T//ss, T//ss), Image.LANCZOS)
if __name__ == "__main__":
    M = lire(sys.argv[1]); A = (0, 35, 90, 150); tx = sys.argv[3:]
    if len(tx) == 1:
        for m in M: print(m[0], len(m[1]), len(m[4]), "uv", m[3].min(0).round(2), m[3].max(0).round(2), "pos", m[1].min(0).round(3), m[1].max(0).round(3))
    o = Image.new("RGB", (560*len(A), 560*len(tx)))
    for j, t in enumerate(tx):
        a = np.asarray(Image.open(t).convert("RGBA")).astype(float)/255
        for k, g in enumerate(A): o.paste(rendu(M, a, g), (560*k, 560*j))
    o.save(sys.argv[2])
