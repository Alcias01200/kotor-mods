"""Retouches fines apres l'essai en jeu : retire la meche pointue du front (hairalpha) et recule les globes des yeux de RECUL m (le globe percait la paupiere inferieure). finitions.py entree.mdl sortie.mdl"""
import struct, sys
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from apercu3d import quat
RECUL = .0010
B = bytearray(Path(sys.argv[1]).read_bytes()); X = bytearray(Path(sys.argv[1]).with_suffix(".mdx").read_bytes())
u = lambda o, f: struct.unpack_from("<"+f, B, 12+o); w = lambda o, f, *v: struct.pack_into("<"+f, B, 12+o, *v); noms = u(184, "I")[0]; N = {}
def noeud(o, R, t):
    R2 = R @ quat(*u(o+28, "4f")); t2 = R @ np.array(u(o+16, "3f")) + t; N[bytes(B[12+u(noms+4*u(o+4, "H")[0], "I")[0]:][:32]).split(b"\0")[0].decode()] = (o, R2, t2); c, k, _ = u(o+44, "III"); [noeud(u(c+4*j, "I")[0], R2, t2) for j in range(k)]
noeud(u(40, "I")[0], np.eye(3), np.zeros(3))
def bloc(b):
    while (len(B)-12) % 4: B.extend(b"\0")
    p = len(B)-12; B.extend(b); return p
o, R, t = N["hairalpha"]; h = o+80; vs, _, vo = u(h+252, "IIi"); mo = u(h+332, "I")[0]; fo, fc = u(h+8, "II"); P = np.array([struct.unpack_from("<3f", X, mo+k*vs+vo) for k in range(u(h+304, "H")[0])]) @ R.T + t
meche = lambda k: (lambda Q: Q[:, 1].min() > .07 and (Q[:, 0] < -.010).sum() >= 2 and Q[:, 0].max() < .001 and Q[:, 2].max() < .212)(P[list(u(fo+32*k+26, "HHH"))])
ote = [k for k in range(fc) if meche(k) and "sans_meche" in sys.argv];      # Alcias01200 prefere garder la meche (18/12, 22 h 42)
reste = [k for k in range(fc) if k not in ote]; re = {v: i for i, v in enumerate(reste)}; G = [bytes(B[12+fo+32*k:12+fo+32*k+32]) for k in reste]
pf = bloc(b"".join(g[:20] + struct.pack("<3H", *[re.get(x, 65535) for x in struct.unpack_from("<3H", g, 20)]) + g[26:] for g in G)); pi = bloc(b"".join(g[26:32] for g in G)); w(h+8, "III", pf, len(G), len(G)); w(u(h+176, "I")[0], "I", 3*len(G)); w(u(h+188, "I")[0], "I", pi)
for n in ("eyeLA", "eyeRA"):
    o, R, t = N[n]; h = o+80; vs, _, vo = u(h+252, "IIi"); nv = u(h+304, "H")[0]; mo, va = u(h+332, "II"); d = R.T @ np.array([0, -RECUL, 0]); c = 0
    for k in range(nv):
        v = np.array(struct.unpack_from("<3f", X, mo+k*vs+vo)); struct.pack_into("<3f", X, mo+k*vs+vo, *(v+d))
        if 0 < va and va+12*nv <= len(B)-12 and np.allclose(u(va+12*k, "3f"), v, atol=1e-5): w(va+12*k, "3f", *(v+d)); c += 1
    print(n, "sommets", nv, "copies", c, "noeud", t.round(4))
struct.pack_into("<III", B, 0, struct.unpack_from("<I", B, 0)[0], len(B)-12, len(X)); Path(sys.argv[2]).write_bytes(B); Path(sys.argv[2]).with_suffix(".mdx").write_bytes(X); print("faces de la meche retirees", ote, "restent", len(G))
