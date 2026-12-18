"""Remplace la queue de cheval par des cheveux laches. cheveux.py entree.mdl sortie.mdl"""
import struct, sys
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from apercu3d import quat
B = bytearray(Path(sys.argv[1]).read_bytes()); X = bytearray(Path(sys.argv[1]).with_suffix(".mdx").read_bytes())
u = lambda o, f: struct.unpack_from("<"+f, B, 12+o); w = lambda o, f, *v: struct.pack_into("<"+f, B, 12+o, *v)
noms = u(184, "I")[0]; N = {}
def noeud(o, R, t):
    R2 = R @ quat(*u(o+28, "4f")); t2 = R @ np.array(u(o+16, "3f")) + t; i = u(o+4, "H")[0]
    s = bytes(B[12+u(noms+4*i, "I")[0]:][:32]).split(b"\0")[0].decode(); N[s] = (o, R2, t2); c, k, _ = u(o+44, "III")
    for j in range(k): noeud(u(c+4*j, "I")[0], R2, t2)
noeud(u(40, "I")[0], np.eye(3), np.zeros(3))
# --- nappe : lignes (z, demi-largeur, y arriere) ; pointes plus longues au milieu du dos
Zr = np.array([.232, .205, .175, .145, .115, .085, .055, .025, -.005, -.035]); La = np.array([.052, .068, .079, .083, .083, .082, .081, .081, .080, .076]); Ar = np.array([-.108, -.117, -.122, -.1235, -.123, -.121, -.119, -.119, -.121, -.124])
C = 17; ph = np.radians(np.linspace(-88, 88, C)); rng = np.random.default_rng(7); P = np.zeros((len(Zr), C, 3)); UV = np.zeros((len(Zr), C, 2)); cy = -.034
bas = .018 - .075*np.cos(ph)**.8 + np.where(np.arange(C) % 2, .011, -.006) + rng.normal(0, .003, C)
for r in range(len(Zr)):
    f = r/(len(Zr)-1); haut = .241 - .090*np.abs(np.sin(ph))**2.2; z = haut + (bas-haut)*f; onde = .0022*np.sin(ph*9 + r*.5)*min(1, r/3)
    serre = 1 - .10*np.exp(-r/1.2); la = np.interp(-z, -Zr, La)*serre; ar = np.interp(-z, -Zr, Ar); b = cy-ar+onde
    P[r] = np.stack([(la+onde)*np.sin(ph), cy - b*np.cos(ph), z], -1)
    k = np.abs((np.arange(C)/5 + .35) % 2 - 1); UV[r] = np.stack([.880 + .085*k, np.full(C, .600 - .480*f)], -1)
# quatre bandes cote a cote, chacune avec la meme largeur de texture (pas de miroir, donc pas de V)
col = [c for s in range(4) for c in range(4*s, 4*s+5)]; P = P[:, col]; ph = ph[col]; v0 = UV[:, :1, 1]; UV = np.stack([np.tile(.880 + .085*np.tile(np.arange(5)/4, 4), (len(Zr), 1)), np.repeat(v0, 20, 1)], -1); C = 20
Fa = []
for r in range(len(Zr)-1):
    for c in range(C-1):
        if c % 5 == 4: continue
        a, b, c2, e = r*C+c, r*C+c+1, (r+1)*C+c, (r+1)*C+c+1; Fa += [(a, b, c2), (b, e, c2)]
V = P.reshape(-1, 3); T = UV.reshape(-1, 2); Fa = np.array(Fa)
n = np.cross(V[Fa[:, 1]]-V[Fa[:, 0]], V[Fa[:, 2]]-V[Fa[:, 0]]); ex = V[Fa].mean(1) - [0, cy, 0]; ex[:, 2] = 0
if (n*ex).sum() < 0: Fa = Fa[:, ::-1]; n = -n
Nv = np.zeros_like(V); [np.add.at(Nv, Fa[:, k], n) for k in range(3)]; Nv /= np.linalg.norm(Nv, axis=1, keepdims=True)
lisse = np.stack([np.tile(np.sin(ph), len(Zr)), -np.tile(np.cos(ph), len(Zr)), np.full(len(V), .05)], -1); Nv = lisse; Nv /= np.linalg.norm(Nv, axis=1, keepdims=True)     # lumiere plus douce
m = len(V); V = np.concatenate([V, V - Nv*.0012]); T = np.concatenate([T, T]); Nv = np.concatenate([Nv, -Nv]); Fa = np.concatenate([Fa, Fa[:, ::-1]+m])     # envers visible de face
# --- ecriture dans le noeud Ponytail (blocs ajoutes en fin de fichier)
o, R, t = N["Ponytail"]; h = o+80; vs, fl, vo, no, co, uo = u(h+252, "IIiiii"); mo = u(h+332, "I")[0]; f0 = u(h+8, "I")[0]; mat = u(f0+16, "I")[0]
print("drapeaux mdx", hex(fl), "pas", vs, "decalages", u(h+260, "11i"), "comptes", u(u(h+176, "I")[0], "I"), "faces", u(h+12, "I"), "taille mdx entete", u(176, "I"), struct.unpack_from("<III", B, 0), len(B), len(X))
modele = bytes(X[mo:mo+vs]); L = (V-t) @ R; NL = Nv @ R
while len(X) % 16: X += b"\0"
nm = len(X)
for k in range(len(V)):
    q = bytearray(modele); struct.pack_into("<3f", q, vo, *L[k]); struct.pack_into("<3f", q, no, *NL[k]); struct.pack_into("<2f", q, uo, *T[k]); X += q
X += modele
while len(X) % 16: X += b"\0"
def bloc(b):
    while (len(B)-12) % 4: B.extend(b"\0")
    p = len(B)-12; B.extend(b); return p
fb = b""
for f in Fa:
    nn = np.cross(L[f[1]]-L[f[0]], L[f[2]]-L[f[0]]); nn /= np.linalg.norm(nn)+1e-12; fb += struct.pack("<4fI3H3H", *nn, -float(nn @ L[f[0]]), mat, 65535, 65535, 65535, *map(int, f))
pf = bloc(fb); pi = bloc(Fa.astype("<u2").tobytes()); pv = bloc(L.astype("<f4").tobytes())
w(h+8, "III", pf, len(Fa), len(Fa)); w(u(h+176, "I")[0], "I", len(Fa)*3); w(u(h+188, "I")[0], "I", pi); w(h+304, "H", len(V)); w(h+332, "II", nm, pv)
mi, ma = L.min(0), L.max(0); ce = L.mean(0); w(h+20, "3f", *mi); w(h+32, "3f", *ma); w(h+44, "f", float(np.linalg.norm(L-ce, axis=1).max())); w(h+48, "3f", *ce)
# --- anciennes pointes (hairalpha, piece souple) : on retire leurs faces, car le jeu garde une autre copie des sommets
o, R, t = N["hairalpha"]; h = o+80; vs, _, vo = u(h+252, "IIi"); mo = u(h+332, "I")[0]; fo, fc = u(h+8, "II")
arr = lambda k: (R @ np.array(struct.unpack_from("<3f", X, mo+k*vs+vo)) + t)[1] < -.08
garde = [bytes(B[12+fo+32*k:12+fo+32*k+32]) for k in range(fc) if not all(arr(i) for i in u(fo+32*k+26, "HHH"))]; nb = fc-len(garde)
re = {}; vieux = [k for k in range(fc) if not all(arr(i) for i in u(fo+32*k+26, "HHH"))]; re = {v: i for i, v in enumerate(vieux)}
fb = b"".join(g[:20] + struct.pack("<3H", *[re.get(x, 65535) for x in struct.unpack_from("<3H", g, 20)]) + g[26:] for g in garde)
pf = bloc(fb); pi = bloc(b"".join(g[26:32] for g in garde)); w(h+8, "III", pf, len(garde), len(garde)); w(u(h+176, "I")[0], "I", 3*len(garde)); w(u(h+188, "I")[0], "I", pi)
struct.pack_into("<III", B, 0, struct.unpack_from("<I", B, 0)[0], len(B)-12, len(X))
if u(176, "I")[0]: w(176, "I", len(X))
Path(sys.argv[2]).write_bytes(B); Path(sys.argv[2]).with_suffix(".mdx").write_bytes(X); print("sommets", len(V), "faces", len(Fa), "faces retirees", nb)
