import glob,os,subprocess,struct,sys,re
sys.path.insert(0,'/home/claude/work/tools')
from erf import ERF
def mp3(d):
    k=d.find(b'\xff\xfb'); k2=d.find(b'\xff\xf3')
    ks=[x for x in (k,k2) if x>=0]; return d[min(ks):] if ks else d
def speech(path):
    open('/tmp/v.mp3','wb').write(mp3(open(path,'rb').read()))
    r=subprocess.run(['ffmpeg','-v','info','-i','/tmp/v.mp3','-af','silencedetect=n=-35dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
    dur=float(re.findall(r'time=(\d+):(\d+):([\d.]+)',r)[-1][2]) if re.findall(r'time=',r) else None
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',r)]
    en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)]
    first=en[0] if st and st[0]<0.05 and en else 0.0
    # speech end = last silence_start if it reaches the end (no matching end after it)
    last=st[-1] if len(st)>len(en) else dur
    return dur,first,last
def lipinfo(b):
    L,c=struct.unpack('<fI',b[8:16]); k=[struct.unpack('<fB',b[16+i*5:21+i*5]) for i in range(c)]
    return L,k
if __name__=='__main__':
    lipmod,wavdir=sys.argv[1],sys.argv[2]
    lips={n:b for n,t,_,b in ERF(open(lipmod,'rb').read()).res}
    for w in sorted(glob.glob(wavdir+'/*.wav')):
        n=os.path.basename(w)[:-4].lower(); b=lips.get(n)
        dur,s0,s1=speech(w)
        if not b: print(n,'NO LIP',round(s1,2)); continue
        L,k=lipinfo(b)
        flag='  <<<' if abs(L-s1)>1.0 else ''
        print(f"{n:18s} voix {s0:5.2f}-{s1:5.2f}s  lip {L:5.2f}s  écart {L-s1:+5.2f}{flag}")
