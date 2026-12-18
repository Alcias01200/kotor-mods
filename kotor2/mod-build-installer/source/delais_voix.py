"""Repliques coupees : duree imposee (Delay) plus courte que la voix jouee.

Le jeu passe a la suite au bout de la duree imposee et coupe la voix. Avec Delay = -1, il suit
la duree du son. Reprend l'outil « audit_delais_voix » (76 repliques
francaises, validees dans le jeu de Alcias01200 le 12/12/2026).

Alcias01200 & Claude, 17/12/2026.
"""
from __future__ import annotations

import struct
from pathlib import Path

import gff_brut as gb

MARGE = 0.15                 # secondes de tolerance (silence final)
SUIVRE = 0xFFFFFFFF          # Delay = -1 : la replique dure le temps de la voix
_DEBITS = {1: (32, 8), 2: (40, 16), 3: (48, 24), 4: (56, 32), 5: (64, 40), 6: (80, 48), 7: (96, 56),
           8: (112, 64), 9: (128, 80), 10: (160, 96), 11: (192, 112), 12: (224, 128), 13: (256, 144),
           14: (320, 160)}   # kbit/s (MPEG1, MPEG2/2.5), couche III
_FREQ = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}


def _duree_mp3(d: bytes, i: int):
    total, trames = 0.0, 0
    while 0 <= i and i + 4 <= len(d):
        b1, b2 = d[i + 1], d[i + 2]
        ver, couche, ib, ifr = (b1 >> 3) & 3, (b1 >> 1) & 3, b2 >> 4, (b2 >> 2) & 3
        if d[i] != 0xFF or b1 & 0xE0 != 0xE0 or ver == 1 or couche != 1 or ib not in _DEBITS or ifr == 3:
            i = d.find(b"\xff", i + 1)
            continue
        hz, m1 = _FREQ[ver][ifr], ver == 3
        total += (1152 if m1 else 576) / hz
        trames += 1
        i += (144 if m1 else 72) * _DEBITS[ib][0 if m1 else 1] * 1000 // hz + (b2 >> 1 & 1)
    return total if trames else None


def duree_son(d: bytes):
    """Duree en secondes d'un son du jeu : WAV veritable, ou MP3 derriere un faux en-tete WAV."""
    debut = 470 if d[:4] != b"RIFF" and d[470:474] == b"RIFF" else 0
    if d[debut:debut + 4] != b"RIFF":
        return _duree_mp3(d, 0)
    i, fmt = debut + 12, None
    while i + 8 <= len(d):
        nom, taille = d[i:i + 4], struct.unpack_from("<I", d, i + 4)[0]
        if nom == b"fmt ":
            fmt = struct.unpack_from("<HHIIHH", d, i + 8)
        if nom == b"data":
            if fmt and fmt[0] == 1 and fmt[3] and taille and i + 8 + taille <= len(d) and d[i + 8:i + 10] != b"\xff\xfb":
                return taille / fmt[3]
            return _duree_mp3(d, i + 8)
        i += 8 + taille + (taille & 1)
    return _duree_mp3(d, debut + 12)


def _sous_dossier(jeu: Path, nom: str):
    return next((p for p in jeu.iterdir() if p.is_dir() and p.name.lower() == nom), None)


def _index_sons(jeu: Path) -> dict[str, Path]:
    sons = {}
    for nom in ("streamsounds", "streamvoice", "override"):      # le dernier l'emporte
        base = _sous_dossier(jeu, nom)
        for p in (base.iterdir() if nom == "override" else base.rglob("*")) if base else ():
            if p.suffix.lower() in (".wav", ".mp3"):
                sons[p.stem.lower()] = p
    return sons


def _voix_tlk(jeu: Path) -> list[str]:
    f = jeu / "dialog.tlk"
    d = f.read_bytes() if f.is_file() else b""
    if d[:8] != b"TLK V3.0":
        return []
    return [d[24 + 40 * i:40 + 40 * i].split(b"\0")[0].decode("latin-1").strip().lower()
            for i in range(struct.unpack_from("<I", d, 12)[0])]


def corriger(jeu: Path, ecrire: bool = True) -> list[tuple]:
    """[(fichier, dialogue, replique, delai, duree, voix)] ; met Delay a -1 pour chacune si « ecrire »."""
    sons, voix_tlk, durees, trouves = _index_sons(jeu), _voix_tlk(jeu), {}, []

    def duree(vo):
        if vo not in durees:
            try:
                durees[vo] = duree_son(sons[vo].read_bytes())
            except (OSError, struct.error, IndexError):
                durees[vo] = None
        return durees[vo]

    def dialogue(b, fichier, nom):
        g, simples = gb.Gff(b), {}
        racine = g.champs_struct(0)
        for liste, lettre in (("EntryList", "E"), ("ReplyList", "R")):
            for n, s in enumerate(g.liste(racine[liste]) if liste in racine else ()):
                ch = g.champs_struct(s)
                if "Delay" not in ch:
                    continue
                delai = g.champ(ch["Delay"])[2]
                if delai in (SUIVRE, 0):
                    continue
                vo = next((v for v in (g.resref(ch[c]).strip().lower() for c in ("VO_ResRef", "Sound") if c in ch) if v), "")
                if not vo and "Text" in ch:
                    ref = struct.unpack_from("<I", g.valeur_brute(ch["Text"]), 4)[0]
                    vo = voix_tlk[ref] if ref < len(voix_tlk) else ""
                if vo not in sons:
                    continue
                du = duree(vo)
                if du is not None and du > delai + MARGE:
                    simples[ch["Delay"]] = SUIVRE
                    trouves.append((fichier.name, nom, f"{lettre}{n}", delai, round(du, 1), vo))
        return gb.ecrire_simples(b, simples) if simples else None

    pris = set()
    over, mods = _sous_dossier(jeu, "override"), _sous_dossier(jeu, "modules")
    for p in sorted(over.iterdir()) if over else ():
        if p.suffix.lower() == ".dlg":
            pris.add(p.stem.lower())
            b = p.read_bytes()
            nb = dialogue(b, p, p.stem.lower()) if gb.est_gff(b) else None
            if nb and ecrire:
                p.write_bytes(nb)
    for p in sorted(mods.iterdir()) if mods else ():
        if p.suffix.lower() != ".mod":
            continue
        d = p.read_bytes()
        res, change = gb.erf_ressources(d), False
        donnees = [x for _, _, x in res]
        for k, (nom, t, b) in enumerate(res):
            # un dialogue aussi present dans Override n'est pas lu par le jeu : laisse tel quel
            if gb.EXT_GFF.get(t) == "dlg" and nom.lower() not in pris and gb.est_gff(b):
                nb = dialogue(b, p, nom.lower())
                if nb:
                    donnees[k], change = nb, True
        if change and ecrire:
            p.write_bytes(gb.erf_reecrire(d, donnees))
    return trouves
