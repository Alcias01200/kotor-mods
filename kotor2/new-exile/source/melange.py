"""Melange des formes de visage : donne a la tete A (adoucie) une part de la structure du visage C. melange.py part sortie.mdl"""
import struct, sys
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from apercu3d import quat
D = Path(__file__).parent; part = float(sys.argv[1]); cy = -.005
class M:
    def __init__(s, p): s.B = bytearray(Path(p).read_bytes()); s.X = bytearray(Path(p).with_suffix(".mdx").read_bytes()); s.n = []; s.noms = s.u(184, "I")[0]; s.noeud(s.u(40, "I")[0], np.eye(3), np.zeros(3))
    def u(s, o, f): return struct.unpack_from("<"+f, s.B, 12+o)
    def noeud(s, o, R, t):
        R2 = R @ quat(*s.u(o+28, "4f")); t2 = R @ np.array(s.u(o+16, "3f")) + t; nom = bytes(s.B[12+s.u(s.noms+4*s.u(o+4, "H")[0], "I")[0]:][:32]).split(b"\0")[0].decode(); s.n.append((nom, o, R2, t2)); c, k, _ = s.u(o+44, "III"); [s.noeud(s.u(c+4*j, "I")[0], R2, t2) for j in range(k)]
    def maille(s, o, R, t):
        h = o+80; vs, _, vo = s.u(h+252, "IIi"); nv = s.u(h+304, "H")[0]; mo = s.u(h+332, "I")[0]; fo, fc = s.u(h+8, "II")
        return np.array([struct.unpack_from("<3f", s.X, mo+k*vs+vo) for k in range(nv)]) @ R.T + t, np.array([s.u(fo+32*k+26, "HHH") for k in range(fc)])
A = M(D/"tete_B/m1.mdl"); Cc = M(D/"origine/pfhc05.mdl"); TH = np.radians(np.arange(-110, 111, 3)); ZZ = np.arange(-.004, .225, .003)
def carte(m):
    P, F = next(m.maille(o, R, t) for n, o, R, t in m.n if n.lower() == "head"); a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; e1, e2 = b-a, c-a; out = np.full((len(ZZ), len(TH)), np.nan)
    for i, z in enumerate(ZZ):
        for j, th in enumerate(TH):
            di = np.array([np.sin(th), np.cos(th), 0]); og = np.array([0, cy, z]); pv = np.cross(di, e2); de = (e1*pv).sum(1); ok = np.abs(de) > 1e-12; iv = np.where(ok, 1/np.where(ok, de, 1), 0); tv = og-a; uu = (tv*pv).sum(1)*iv; q = np.cross(tv, e1); vv = (q @ di)*iv; tt = (e2*q).sum(1)*iv; k = ok & (uu >= -1e-6) & (vv >= -1e-6) & (uu+vv <= 1+1e-6) & (tt > .01)
            if k.any(): out[i, j] = tt[k].max()
    return out
ra, rc = carte(A), carte(Cc); df = rc-ra; ok = np.isfinite(df); df = np.where(ok, df, 0); df = (df+df[:, ::-1])/2; ok = (ok & ok[:, ::-1]).astype(float)
def lisse(a, s): k = np.exp(-np.arange(-8, 9)**2/(2*s*s)); k /= k.sum(); a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 8, "edge"), k, "valid"), 0, a); return np.apply_along_axis(lambda v: np.convolve(np.pad(v, 8, "edge"), k, "valid"), 1, a)
ds = lisse(df*ok, 1.5)/np.maximum(lisse(ok, 1.5), .05)
if part == .5:
    for z in (.02, .035, .05, .065, .08, .095, .11, .125, .14, .155, .17, .185): i = int(round((z+.004)/.003)); print("z", z, "C-A (mm)", [round(1000*ds[i, j], 1) for j in (36, 41, 46, 51, 56, 61, 66)], "A", [round(1000*ra[i, j], 0) for j in (36, 46, 56, 66)])
s0 = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); mx = [0.]
def forme(p):
    x, y, z = p; yy = y-cy; r = np.hypot(x, yy); th = np.degrees(np.arctan2(x, yy))
    if r < 1e-6 or abs(th) > 100: return p
    fi, fj = np.clip((z+.004)/.003, 0, len(ZZ)-1.001), np.clip((th+110)/3, 0, len(TH)-1.001); i, j = int(fi), int(fj); a, b = fi-i, fj-j; v = ds[i, j]*(1-a)*(1-b)+ds[i+1, j]*a*(1-b)+ds[i, j+1]*(1-a)*b+ds[i+1, j+1]*a*b
    m = s0((z-.028)/.022)*s0((.205-z)/.035)*s0((82-abs(th))/22); oe = max(np.exp(-((x-e*.028)/.020)**2-((z-.141)/.013)**2) for e in (-1, 1)); m *= 1-.92*oe; m *= 1-.95*np.exp(-(th/13)**4-((z-.112)/.024)**4)      # yeux et nez de la tete A gardes
    v = np.clip(v, -.009, .009)*m*part; mx[0] = max(mx[0], abs(v)); q = p.copy(); q[0] += v*x/r; q[1] += v*yy/r; b = np.exp(-((z-.0765)/.0135)**4)*s0((.040-abs(x))/.016)*s0((y-.045)/.02); q[0] += x*.20*part*b; q[2] += (z-.0765)*.14*part*np.exp(-((z-.0765)/.011)**4)*s0((.034-abs(x))/.012)*s0((y-.072)/.01); q[1] -= .0016*part*b*min(1, abs(x)/.02); return q      # bouche plus large et plus pleine, comme le C
for n, o, R, t in A.n:
    if not A.u(o, "H")[0] & 0x20: continue
    h = o+80; tex = bytes(A.B[12+h+88:12+h+120]).split(b"\0")[0]; vs, _, vo = A.u(h+252, "IIi"); nv = A.u(h+304, "H")[0]; mo, va = A.u(h+332, "II")
    if tex.upper() == b"NULL" or n in ("eyeLA", "eyeRA"): continue
    for k in range(nv):
        a = mo+k*vs+vo; v = np.array(struct.unpack_from("<3f", A.X, a)); w = R @ v + t; r = v + R.T @ (forme(w)-w); struct.pack_into("<3f", A.X, a, *r)
        if 0 < va and va+12*nv <= len(A.B)-12 and np.allclose(A.u(va+12*k, "3f"), v, atol=1e-5): struct.pack_into("<3f", A.B, 12+va+12*k, *r)
Path(sys.argv[2]).write_bytes(A.B); Path(sys.argv[2]).with_suffix(".mdx").write_bytes(A.X); print("part", part, "deplacement max mm", round(mx[0]*1000, 1))
