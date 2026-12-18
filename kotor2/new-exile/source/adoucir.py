"""Adoucit la forme de la tete (positions des sommets seulement). adoucir.py entree.mdl sortie.mdl"""
import struct, sys
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from apercu3d import quat
B = bytearray(Path(sys.argv[1]).read_bytes()); X = bytearray(Path(sys.argv[1]).with_suffix(".mdx").read_bytes()); u = lambda o, f: struct.unpack_from("<"+f, B, 12+o)
G = lambda p, c, s: np.exp(-(((p-c)/s)**2).sum()/2)
def forme(p):
    x, y, z = p; q = p.copy(); av = 1/(1+np.exp(-(y-.015)/.012))
    q[0] -= x*.11*np.exp(-((z-.045)/.030)**2/2)*av                                  # machoire plus fine
    n = G(p, np.array([0, .108, .115]), np.array([.016, .014, .014])); q[1] -= .0050*n; q[0] -= x*.14*n   # nez plus discret
    for s in (-1, 1): q[2] += .0026*G(p, np.array([s*.021, .088, .077]), np.array([.007, .02, .006]))     # coins de la bouche releves
    q[1] -= .0016*G(p, np.array([0, .098, .077]), np.array([.018, .02, .010])); return q                    # levres un peu moins avancees
mx = [0.]; nb = [0, 0]
def noeud(o, R, t):
    ty = u(o, "H")[0]; R2 = R @ quat(*u(o+28, "4f")); t2 = R @ np.array(u(o+16, "3f")) + t
    if ty & 0x20:
        h = o+80; tex = bytes(B[12+h+88:12+h+120]).split(b"\0")[0]; vs, _, vo = u(h+252, "IIi"); vc = u(h+304, "H")[0]; mo, va = u(h+332, "II")
        if vc and vs and tex.upper() != b"NULL":
            for k in range(vc):
                a = mo+k*vs+vo; v = np.array(struct.unpack_from("<3f", X, a)); w = R2 @ v + t2; e = R2.T @ (forme(w)-w); mx[0] = max(mx[0], np.linalg.norm(e)); r = v+e
                struct.pack_into("<3f", X, a, *r); nb[0] += 1
                if 0 < va and va+12*vc <= len(B)-12 and np.allclose(u(va+12*k, "3f"), v, atol=1e-5): struct.pack_into("<3f", B, 12+va+12*k, *r); nb[1] += 1
    co, cc, _ = u(o+44, "III")
    for k in range(cc): noeud(u(co+4*k, "I")[0], R2, t2)
noeud(u(40, "I")[0], np.eye(3), np.zeros(3)); print("sommets", nb, "deplacement max (mm)", round(mx[0]*1000, 1))
Path(sys.argv[2]).write_bytes(B); Path(sys.argv[2]).with_suffix(".mdx").write_bytes(X)
