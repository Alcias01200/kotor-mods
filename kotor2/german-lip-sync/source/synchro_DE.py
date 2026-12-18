# Synchronisation labiale allemande - KOTOR II (Alcias01200 & Claude)
# Calcule les .lip a partir des voix allemandes du jeu (StreamVoice),
# meme methode que la VF : Rhubarb 1.13 mode phonetic + table des bouches.
import os, sys, struct, subprocess, zipfile, hashlib, time, glob
from concurrent.futures import ThreadPoolExecutor

ICI = os.path.dirname(os.path.abspath(__file__))
VOIX = r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II_DE\StreamVoice"
FFDIR = r"C:\outils\ffmpeg"
SORTIE = os.path.join(os.path.dirname(ICI), "lip_DE")
TMP = os.path.join(os.environ.get("TEMP", ICI), "synchro_DE_tmp")
SHA_RH = "4cce6399d3733ffa3a58c0f048cd2bfd521da9a33cd1eda954de7e439f702acd"
MAP = {'X':0,'A':11,'B':2,'C':1,'D':3,'E':4,'F':5,'G':8,'H':14}
SANS_FENETRE = 0x08000000

def preparer_rhubarb():
    exe = os.path.join(ICI, "rhubarb", "rhubarb.exe")
    if os.path.isfile(exe): return exe
    parts = sorted(glob.glob(os.path.join(ICI, "rhubarb_win.zip.part*")))
    data = b"".join(open(p, "rb").read() for p in parts)
    if hashlib.sha256(data).hexdigest() != SHA_RH:
        sys.exit("ERREUR : morceaux de Rhubarb incomplets ou abimes.")
    zp = os.path.join(ICI, "rhubarb_win.zip"); open(zp, "wb").write(data)
    zipfile.ZipFile(zp).extractall(ICI); os.remove(zp)
    for p in parts: os.remove(p)
    return exe

def trouver_ffmpeg():
    for r, d, f in os.walk(FFDIR):
        if "ffmpeg.exe" in f: return os.path.join(r, "ffmpeg.exe")
    sys.exit("ERREUR : ffmpeg.exe introuvable dans " + FFDIR)

def audio(d):
    if d[:4]==b'RIFF' and d[50:54]==b'data' and struct.unpack('<I',d[54:58])[0]==0: return d[58:]
    return d

def lip_ok(p):
    # vrai si le .lip existe et contient au moins un mouvement de bouche (plus de 2 cles)
    if not os.path.isfile(p): return False
    d = open(p, 'rb').read()
    if d[:8] != b'LIP V1.0' or len(d) < 16: return False
    dur, n = struct.unpack('<fI', d[8:16])
    return len(d) == 16 + 5*n and n > 2

def faire(args):
    src, out, n = args
    tmp = os.path.join(TMP, "w%d" % n)
    open(tmp+'.in','wb').write(audio(open(src,'rb').read()))
    subprocess.run([FF,'-v','error','-y','-i',tmp+'.in','-ac','1','-ar','16000','-c:a','pcm_s16le',tmp+'.wav'],
                   check=True, creationflags=SANS_FENETRE)
    dur = (os.path.getsize(tmp+'.wav')-44)/32000
    r = subprocess.run([RH,'--threads','1','-r','phonetic','-f','tsv',tmp+'.wav'], capture_output=True, text=True,
                       check=True, creationflags=SANS_FENETRE).stdout
    lignes = [l for l in r.strip().splitlines() if '\t' in l]
    if not lignes: raise RuntimeError('Rhubarb ne renvoie rien')
    keys = []
    for line in lignes:
        t, s = line.split('\t'); t = min(float(t), dur); sh = MAP[s.strip()]
        if keys and keys[-1][1]==sh: continue
        if keys and abs(keys[-1][0]-t)<1e-4: keys[-1]=(t,sh); continue
        keys.append((t,sh))
    if not keys or keys[0][0]>0: keys.insert(0,(0.0,0))
    if keys[-1][0]<dur: keys.append((dur,0))
    else: keys[-1]=(dur,0)
    open(out+'.tmp','wb').write(b'LIP V1.0'+struct.pack('<fI',dur,len(keys))+b''.join(struct.pack('<fB',t,s) for t,s in keys))
    os.replace(out+'.tmp', out)
    return dur

if __name__ == "__main__":
    t0 = time.time()
    RH = preparer_rhubarb(); FF = trouver_ffmpeg()
    os.makedirs(SORTIE, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    noms = [l.strip().lower() for l in open(os.path.join(ICI,"liste_lip.txt")) if l.strip()]
    wavs = {}
    for r, d, f in os.walk(VOIX):
        for n in f:
            if n.lower().endswith(".wav"): wavs[n[:-4].lower()] = os.path.join(r, n)
    manque, travail = [], []
    for n in noms:
        stem = n[:-4]
        if stem not in wavs: manque.append(n); continue
        out = os.path.join(SORTIE, n)
        if not lip_ok(out): travail.append((wavs[stem], out))
    nb = max(2, (os.cpu_count() or 4))
    print("Voix allemandes trouvees : %d / %d   (deja faits : %d)" % (len(noms)-len(manque), len(noms), len(noms)-len(manque)-len(travail)))
    print("Calcul de %d fichiers sur %d coeurs. Ne fermez pas cette fenetre." % (len(travail), nb))
    erreurs = []
    lots = [[] for _ in range(nb)]
    for i, w in enumerate(travail): lots[i % nb].append(w)
    def lot(k):
        for src, out in lots[k]:
            try: faire((src, out, k))
            except Exception as e: erreurs.append("%s : %s" % (os.path.basename(src), e))
            fait[0] += 1
            if fait[0] % 250 == 0:
                el = time.time()-t0
                print("  %d / %d   (%d min ecoulees, reste environ %d min)" % (fait[0], len(travail), el//60, el/fait[0]*(len(travail)-fait[0])//60), flush=True)
    fait = [0]
    with ThreadPoolExecutor(nb) as ex: list(ex.map(lot, range(nb)))
    # controle final
    ok, mauvais = 0, []
    for n in noms:
        p = os.path.join(SORTIE, n)
        if not os.path.isfile(p): continue
        d = open(p,'rb').read()
        if lip_ok(p): ok += 1
        else: mauvais.append(n)
    rap = os.path.join(ICI, "rapport_synchro_DE.txt")
    with open(rap, "w", encoding="utf-8") as f:
        f.write("Liste : %d\nVoix trouvees : %d\nManquantes : %d\nLip valides (non vides) : %d\nLip invalides ou vides : %d\nErreurs : %d\nCoeurs : %d\nDuree : %.1f min\n"
                % (len(noms), len(noms)-len(manque), len(manque), ok, len(mauvais), len(erreurs), nb, (time.time()-t0)/60))
        f.write("\n[Manquantes]\n" + "\n".join(manque) + "\n[Invalides]\n" + "\n".join(mauvais) + "\n[Erreurs]\n" + "\n".join(erreurs) + "\n")
    print("\nTERMINE. Lip valides : %d / %d. Rapport : %s" % (ok, len(noms), rap))
