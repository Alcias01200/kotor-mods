"""Fabrique une voix de dialogue KOTOR (en-tete factice de 58 octets + MP3 mono 32 kHz, 48 kbit/s) a partir
d'un WAV PCM 16 bits mono, avec l'encodeur MP3 fourni par Windows (Media Foundation). Sans lui : None."""
import ctypes as C
import io
import math
import os
import struct
import tempfile
import uuid
import wave

ENTETE = bytes.fromhex("524946463200000057415645666d74201200000001000100225600002256000001000800000066616374"
                       "04000000000000006461746100000000")
TAUX, DEBIT = 32000, 6000          # 6000 octets/s = 48 kbit/s, comme les voix d'origine


def _g(s):
    return (C.c_char * 16).from_buffer_copy(uuid.UUID(s).bytes_le)


_FIN = "-0000-0010-8000-00aa00389b71"
AUDIO, MP3, PCM = _g("73647561" + _FIN), _g("00000055" + _FIN), _g("00000001" + _FIN)
MAJEUR, SOUS = _g("48eba18e-f8c9-4687-bf11-0a74c9f96a8f"), _g("f7e34c9a-42e8-4714-b74b-cb29d72c35e5")
CANAUX, HZ = _g("37e48bf5-645e-4c5b-89de-ada9e29b696a"), _g("5faeeae7-0290-4c31-9e8a-c534f68d9dba")
OCTETS_S, BLOC = _g("1aab75c8-cfef-451c-ab95-ac034b8e1731"), _g("322de230-9eeb-43bd-ab7a-ff412251541d")
BITS, ITYPE = _g("f2deb57f-40fa-4764-aa33-ed4f2d1ff669"), _g("44ae0fa8-ea31-4109-8d2e-4cae4997c555")


def _ok(hr):
    if hr < 0:
        raise OSError(f"Media Foundation 0x{hr & 0xFFFFFFFF:08X}")


def _m(obj, rang, *args, types=()):
    """Appelle la methode n° rang d'un objet COM."""
    table = C.cast(obj, C.POINTER(C.POINTER(C.c_void_p))).contents
    return C.WINFUNCTYPE(C.c_long, C.c_void_p, *types)(table[rang])(obj, *args)


def _vers_32k(pcm, hz):
    """Reechantillonnage par sinus cardinal fenetre (Hann)."""
    if hz == TAUX:
        return pcm
    coupe, demi, n = min(1.0, TAUX / hz) * 0.95, 24, len(pcm)
    sortie = []
    for k in range(n * TAUX // hz):
        x = k * hz / TAUX
        c, s, p = int(x), 0.0, 0.0
        for i in range(max(0, c - demi + 1), min(n, c + demi + 1)):
            d = x - i
            a = math.pi * coupe * d
            f = (math.sin(a) / a if a else 1.0) * (0.5 + 0.5 * math.cos(math.pi * d / (demi + 1)))
            s, p = s + pcm[i] * f, p + f
        sortie.append(max(-32768, min(32767, round(s / p))) if p else 0)
    return sortie


def _encoder(echantillons, chemin):
    plat, mf, rw = C.windll.mfplat, C.windll.mf, C.windll.mfreadwrite
    V, U, Q = C.c_void_p, C.c_uint32, C.c_longlong
    init = C.windll.ole32.CoInitializeEx(None, 0) >= 0
    objets = []

    def neuf(f, *a):
        p = V()
        _ok(f(*a, C.byref(p)))
        objets.append(p)
        return p
    for f, t in ((mf.MFTranscodeGetAudioOutputAvailableTypes, (V, U, V, V)), (plat.MFCreateMediaType, (V,)),
                 (rw.MFCreateSinkWriterFromURL, (C.c_wchar_p, V, V, V)), (plat.MFCreateSample, (V,)),
                 (plat.MFCreateMemoryBuffer, (U, V))):
        f.restype, f.argtypes = C.c_long, t
    try:
        _ok(plat.MFStartup(U(0x00020070), U(0)))
        try:
            types = neuf(mf.MFTranscodeGetAudioOutputAvailableTypes, MP3, 0x3F, None)
            nb, choisi = U(), None
            _ok(_m(types, 3, C.byref(nb), types=(V,)))

            def u32(t, cle):
                v = U()
                _m(t, 7, cle, C.byref(v), types=(V, V))
                return v.value
            for i in range(nb.value):
                brut, t = V(), V()
                _ok(_m(types, 4, i, C.byref(brut), types=(U, V)))
                objets.append(brut)
                _ok(_m(brut, 0, ITYPE, C.byref(t), types=(V, V)))
                objets.append(t)
                if (u32(t, CANAUX), u32(t, HZ), u32(t, OCTETS_S)) == (1, TAUX, DEBIT):
                    choisi = t
            if choisi is None:
                raise OSError("format MP3 voulu absent")
            entree = neuf(plat.MFCreateMediaType)
            _ok(_m(entree, 24, MAJEUR, AUDIO, types=(V, V)))
            _ok(_m(entree, 24, SOUS, PCM, types=(V, V)))
            for cle, v in ((CANAUX, 1), (HZ, TAUX), (OCTETS_S, TAUX * 2), (BLOC, 2), (BITS, 16)):
                _ok(_m(entree, 21, cle, v, types=(V, U)))
            sortie = neuf(rw.MFCreateSinkWriterFromURL, chemin, None, None)
            flux = U()
            _ok(_m(sortie, 3, choisi, C.byref(flux), types=(V, V)))
            _ok(_m(sortie, 4, flux, entree, None, types=(U, V, V)))
            _ok(_m(sortie, 5))
            for d in range(0, len(echantillons), TAUX // 2):
                lot = echantillons[d:d + TAUX // 2]
                b = struct.pack(f"<{len(lot)}h", *lot)
                tampon, ech, p = neuf(plat.MFCreateMemoryBuffer, len(b)), neuf(plat.MFCreateSample), V()
                _ok(_m(tampon, 3, C.byref(p), None, None, types=(V, V, V)))
                C.memmove(p, b, len(b))
                _ok(_m(tampon, 4))
                _ok(_m(tampon, 6, len(b), types=(U,)))
                _ok(_m(ech, 42, tampon, types=(V,)))
                _ok(_m(ech, 36, d * 10_000_000 // TAUX, types=(Q,)))
                _ok(_m(ech, 38, len(lot) * 10_000_000 // TAUX, types=(Q,)))
                _ok(_m(sortie, 6, flux, ech, types=(U, V)))
            _ok(_m(sortie, 11))
        finally:
            for o in reversed(objets):
                if o:
                    _m(o, 2)
            plat.MFShutdown()
    finally:
        if init:
            C.windll.ole32.CoUninitialize()


def _trames(b):
    """Garde les seules trames MP3 mono 32 kHz 48 kbit/s (216 octets), sans etiquette ID3 ni trame Xing."""
    i = 0
    if b[:3] == b"ID3":
        i = 10 + (b[6] << 21 | b[7] << 14 | b[8] << 7 | b[9])
    r = []
    while i + 4 <= len(b) and b[i] == 0xFF and b[i + 1] & 0xFE == 0xFA and b[i + 2] & 0xFC == 0x38 and b[i + 3] >> 6 == 3:
        n = 216 + (b[i + 2] >> 1 & 1)
        t = b[i:i + n]
        if len(t) == n and b"Xing" not in t[:40] and b"Info" not in t[:40]:
            r.append(t)
        i += n
    return b"".join(r)


def voix_dialogue(wav: bytes):
    """Octets de la voix prete pour StreamVoice, ou None si elle ne peut pas etre fabriquee."""
    dossier = tempfile.mkdtemp(prefix="voix_")
    f = os.path.join(dossier, "voix.mp3")
    try:
        with wave.open(io.BytesIO(wav)) as w:
            if w.getnchannels() != 1 or w.getsampwidth() != 2:
                return None
            hz, b = w.getframerate(), w.readframes(w.getnframes())
        pcm = _vers_32k(struct.unpack(f"<{len(b) // 2}h", b), hz)
        _encoder(pcm, f)
        with open(f, "rb") as h:
            mp3 = _trames(h.read())
        # 1152 echantillons par trame : on refuse un resultat tronque
        if len(mp3) // 216 * 1152 < len(pcm) * 0.95:
            return None
        return ENTETE + mp3
    except Exception:
        return None
    finally:
        try:
            if os.path.isfile(f):
                os.remove(f)
            os.rmdir(dossier)
        except OSError:
            pass
