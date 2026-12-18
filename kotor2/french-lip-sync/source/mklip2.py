import sys,os,json,struct,subprocess
RH='/home/claude/rhub/Rhubarb-Lip-Sync-1.13.0-Linux/rhubarb'
MAP={'X':0,'A':11,'B':2,'C':1,'D':3,'E':4,'F':5,'G':8,'H':14}
def audio(d):
    if d[:4]==b'RIFF' and d[50:54]==b'data' and struct.unpack('<I',d[54:58])[0]==0: return d[58:]
    return d
def make(src,out,tmp):
    open(tmp+'.in','wb').write(audio(open(src,'rb').read()))
    subprocess.run(['ffmpeg','-v','error','-y','-i',tmp+'.in','-ac','1','-ar','16000','-c:a','pcm_s16le',tmp+'.wav'],check=True)
    dur=(os.path.getsize(tmp+'.wav')-44)/32000
    r=subprocess.run([RH,'-q','-r','phonetic','-f','tsv',tmp+'.wav'],capture_output=True,text=True,check=True).stdout
    keys=[]
    for line in r.strip().splitlines():
        t,s=line.split('\t'); t=min(float(t),dur); sh=MAP[s.strip()]
        if keys and keys[-1][1]==sh: continue
        if keys and abs(keys[-1][0]-t)<1e-4: keys[-1]=(t,sh); continue
        keys.append((t,sh))
    if not keys or keys[0][0]>0: keys.insert(0,(0.0,0))
    if keys[-1][0]<dur: keys.append((dur,0))
    else: keys[-1]=(dur,0)
    open(out,'wb').write(b'LIP V1.0'+struct.pack('<fI',dur,len(keys))+b''.join(struct.pack('<fB',t,s) for t,s in keys))
files=json.load(open(sys.argv[1])); outdir=sys.argv[2]; sh,nsh=int(sys.argv[3]),int(sys.argv[4]); os.makedirs(outdir,exist_ok=True)
tmp=f'/tmp/claude-0/-home-claude/1a5da6ef-f663-5a84-9a3a-fac138b9a884/scratchpad/w{sh}'
for i,f in enumerate(files):
    if i%nsh!=sh: continue
    out=os.path.join(outdir,os.path.basename(f)[:-4].lower()+'.lip')
    if os.path.exists(out): continue
    try: make(f,out,tmp)
    except Exception as e: print('ERR',f,e,flush=True)
print('FIN',sh,flush=True)
