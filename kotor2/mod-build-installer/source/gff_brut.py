"""Lecture et retouche « a l'octet » des fichiers GFF (dialogues, objets...) et des modules ERF/MOD.

Contrairement a une relecture/reecriture complete (PyKotor), seuls les champs retouches changent :
tout le reste du fichier est recopie tel quel. Raison : une reecriture complete re-encode chaque
texte, et certains textes d'auteurs (sous-chaine de langue inconnue, encodage exotique) en sortent
abimes (constate le 07/12 : « à » devenu « ? »).

Alcias01200 & Claude, 07/12/2026.
"""
from __future__ import annotations

import struct

TYPES_GFF = (b"DLG ", b"UTC ", b"UTI ", b"UTP ", b"UTD ", b"UTE ", b"UTM ", b"UTS ", b"UTT ",
             b"UTW ", b"GIT ", b"ARE ", b"IFO ", b"JRL ", b"GUI ", b"FAC ", b"PTH ")
# types de ressources ERF -> extension (seulement les GFF utiles ici)
EXT_GFF = {2029: "dlg", 2027: "utc", 2025: "uti", 2044: "utp", 2042: "utd", 2040: "ute",
           2051: "utm", 2035: "uts", 2032: "utt", 2058: "utw", 2023: "git", 2012: "are",
           2014: "ifo", 2056: "jrl"}
_COMPLEXES = (6, 7, 9, 10, 11, 12, 13, 16, 17)   # types dont la valeur est dans les donnees de champ


def est_gff(d: bytes) -> bool:
    return d[:4] in TYPES_GFF and d[4:8] == b"V3.2"


def _taille(t: int, d: bytes, o: int) -> int:
    if t in (6, 7, 9):
        return 8
    if t == 16:
        return 16
    if t == 17:
        return 12
    if t == 11:
        return 1 + d[o]
    return 4 + struct.unpack_from("<I", d, o)[0]      # 10 CExoString, 12 LocString, 13 Void


class Gff:
    """Vue brute d'un GFF : structures, champs, etiquettes ; navigation par chemin."""

    def __init__(self, d: bytes):
        self.d = d
        (self.so, self.sc, self.fo, self.fc, self.lo, self.lc, self.fdo, self.fdc,
         self.fio, self.fic, self.llo, self.llc) = struct.unpack_from("<12I", d, 8)
        self.labels = [d[self.lo + 16 * i:self.lo + 16 * i + 16].rstrip(b"\0").decode("latin-1")
                       for i in range(self.lc)]

    def champ(self, i: int):
        t, li, val = struct.unpack_from("<III", self.d, self.fo + 12 * i)
        return t, self.labels[li], val

    def champs_struct(self, s: int) -> dict[str, int]:
        _, dat, n = struct.unpack_from("<III", self.d, self.so + 12 * s)
        if n == 0:
            return {}
        idx = [dat] if n == 1 else list(struct.unpack_from(f"<{n}I", self.d, self.fio + dat))
        return {self.champ(i)[1]: i for i in idx}

    def liste(self, i: int) -> list[int]:
        _, _, off = self.champ(i)
        n = struct.unpack_from("<I", self.d, self.llo + off)[0]
        return list(struct.unpack_from(f"<{n}I", self.d, self.llo + off + 4))

    def chemin(self, chemin: str) -> int | None:
        """« EntryList/2/RepliesList/1/Active » -> index du champ (None si absent)."""
        s, parts = 0, chemin.split("/")
        k = 0
        while k < len(parts):
            ch = self.champs_struct(s)
            if parts[k] not in ch:
                return None
            i = ch[parts[k]]
            if k == len(parts) - 1:
                return i
            t = self.champ(i)[0]
            if t == 15:                       # liste : l'element suivant est un rang
                elems = self.liste(i)
                r = int(parts[k + 1])
                if r >= len(elems):
                    return None
                s, k = elems[r], k + 2
            elif t == 14:                     # structure
                s, k = self.champ(i)[2], k + 1
            else:
                return None
        return None

    def valeur_brute(self, i: int) -> bytes:
        t, _, val = self.champ(i)
        o = self.fdo + val
        return self.d[o:o + _taille(t, self.d, o)]

    def resref(self, i: int) -> str:
        b = self.valeur_brute(i)
        return b[1:].decode("latin-1")

    def locstrings(self):
        """(index_champ, etiquette, strref, [[id, octets], ...]) pour chaque texte localise."""
        for i in range(self.fc):
            t, lab, val = self.champ(i)
            if t != 12:
                continue
            b = self.valeur_brute(i)
            ref, n = struct.unpack_from("<II", b, 4)
            o, subs = 12, []
            for _ in range(n):
                sid, ln = struct.unpack_from("<II", b, o)
                subs.append([sid, b[o + 8:o + 8 + ln]])
                o += 8 + ln
            yield i, lab, ref, subs


def locstring_brut(ref: int, subs) -> bytes:
    corps = struct.pack("<II", ref & 0xFFFFFFFF, len(subs)) + b"".join(
        struct.pack("<II", s, len(t)) + t for s, t in subs)
    return struct.pack("<I", len(corps)) + corps


def resref_brut(nom: str) -> bytes:
    b = nom.encode("latin-1")
    if len(b) > 16:
        raise ValueError(f"ResRef trop long : {nom}")
    return bytes([len(b)]) + b


def reecrire(d: bytes, nouveaux: dict[int, bytes]) -> bytes:
    """Remplace la valeur brute des champs complexes {index_champ: octets} ; le reste a l'identique."""
    g = Gff(d)
    champs = bytearray(d[g.fo:g.fo + 12 * g.fc])
    ordre = sorted((struct.unpack_from("<I", champs, 12 * i + 8)[0], i)
                   for i in range(g.fc) if struct.unpack_from("<I", champs, 12 * i)[0] in _COMPLEXES)
    donnees, deja = bytearray(), {}
    for val, i in ordre:
        if val in deja and i not in nouveaux:
            struct.pack_into("<I", champs, 12 * i + 8, deja[val])
            continue
        t = struct.unpack_from("<I", champs, 12 * i)[0]
        o = g.fdo + val
        bloc = nouveaux.get(i, d[o:o + _taille(t, d, o)])
        if i not in nouveaux:
            deja[val] = len(donnees)
        struct.pack_into("<I", champs, 12 * i + 8, len(donnees))
        donnees += bloc
    blocs = [("s", g.so, d[g.so:g.so + 12 * g.sc]), ("f", g.fo, bytes(champs)),
             ("l", g.lo, d[g.lo:g.lo + 16 * g.lc]), ("d", g.fdo, bytes(donnees)),
             ("fi", g.fio, d[g.fio:g.fio + g.fic]), ("li", g.llo, d[g.llo:g.llo + g.llc])]
    blocs.sort(key=lambda x: x[1])
    sortie, pos, offs = bytearray(d[:8] + bytes(48)), 56, {}
    for k, _, b in blocs:
        offs[k] = pos
        sortie += b
        pos += len(b)
    struct.pack_into("<12I", sortie, 8, offs["s"], g.sc, offs["f"], g.fc, offs["l"], g.lc,
                     offs["d"], len(donnees), offs["fi"], g.fic, offs["li"], g.llc)
    return bytes(sortie)


def ecrire_simples(d: bytes, valeurs: dict[int, int]) -> bytes:
    """Remplace la valeur des champs entiers (DWORD, INT) ranges dans le champ lui-meme."""
    b, fo = bytearray(d), struct.unpack_from("<I", d, 16)[0]
    for i, v in valeurs.items():
        struct.pack_into("<I", b, fo + 12 * i + 8, v & 0xFFFFFFFF)
    return bytes(b)


# -- modules ERF / MOD -------------------------------------------------------
def erf_ressources(d: bytes):
    """[(nom, type, octets)] dans l'ordre de la table des cles."""
    n, off_cles, off_res = struct.unpack_from("<I", d, 16)[0], *struct.unpack_from("<II", d, 24)
    sortie = []
    for i in range(n):
        nom = d[off_cles + 24 * i:off_cles + 24 * i + 16].rstrip(b"\0").decode("latin-1")
        typ = struct.unpack_from("<H", d, off_cles + 24 * i + 20)[0]
        o, s = struct.unpack_from("<II", d, off_res + 8 * i)
        sortie.append((nom, typ, d[o:o + s]))
    return sortie


def erf_reecrire(d: bytes, donnees: list[bytes]) -> bytes:
    """Meme en-tete, memes cles ; donnees des ressources remplacees (dans l'ordre des cles)."""
    n, off_res = struct.unpack_from("<I", d, 16)[0], struct.unpack_from("<I", d, 28)[0]
    tete = bytearray(d[:off_res + 8 * n])
    premier = min((struct.unpack_from("<I", d, off_res + 8 * i)[0] for i in range(n)), default=len(tete))
    tete += d[len(tete):premier]          # bourrage d'origine conserve
    corps = bytearray()
    for i, b in enumerate(donnees):
        struct.pack_into("<II", tete, off_res + 8 * i, len(tete) + len(corps), len(b))
        corps += b
    return bytes(tete + corps)
