# cut two-bar loops from the user's tracks: on the beat grid, in the parts where the kick plays every beat, spread
# through the track and as different from each other as possible
import numpy as np, wave, json
from scipy.signal import butter, sosfiltfilt
sr=44100; hop=64
bpm=json.load(open('bpm.json'))
NAMES={1:'HYDROPHONE',2:'FREE LOVE',3:'THE END',4:'SO BEAUTIFUL',5:'DEJA VU',6:'INDRIYA',7:'DARK WHISPR'}
SHORT={1:'HYDRO',2:'FREELV',3:'THEEND',4:'BEAUTI',5:'DEJAVU',6:'INDRIY',7:'DWHISP'}
COUNT={1:2,2:8,3:8,4:8,5:8,6:8,7:8}
def load(f):
    w=wave.open(f); return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
out=[]
for i in range(1,8):
    x=load(f't{i}.wav'); B=bpm[str(i)]; per=60/B
    lo=sosfiltfilt(butter(4,120,'low',fs=sr,output='sos'),x)
    hi=sosfiltfilt(butter(2,4000,'high',fs=sr,output='sos'),x)
    sub=sosfiltfilt(butter(4,70,'low',fs=sr,output='sos'),x); es=np.convolve(np.abs(sub),np.ones(96)/96,'same'); dsub=np.diff(es,prepend=es[0])
    n=len(lo)//hop; env=np.sqrt((lo[:n*hop].reshape(n,hop)**2).mean(1)); on=np.maximum(0,np.diff(env,prepend=env[0]))
    t=np.arange(n)*hop/sr
    phase=np.angle((on*np.exp(2j*np.pi*t/per)).sum())     # where the beats fall
    t0=(-phase/(2*np.pi))*per % per
    beats=np.arange(t0,len(x)/sr-per,per)
    # per beat: is there a kick (low onset right at the beat), loudness, brightness
    kick=[];rms=[];bright=[]
    for b in beats:
        a=int(b*sr/hop); w=on[max(0,a-8):a+12]
        kick.append(w.max() if len(w) else 0)
        s=int(b*sr); seg=x[s:s+int(per*sr)]; hs=hi[s:s+int(per*sr)]
        rms.append(np.sqrt((seg**2).mean()) if len(seg) else 0); bright.append(np.sqrt((hs**2).mean()) if len(hs) else 0)
    kick=np.array(kick); rms=np.array(rms); bright=np.array(bright)
    kth=np.percentile(kick,60)*0.5
    cands=[]
    for s in range(0,len(beats)-8,4):                       # bar starts (every 4 beats)
        if (kick[s:s+8]>kth).all() and rms[s:s+8].mean()>np.percentile(rms,40):
            cands.append(s)
    if not cands: cands=list(range(0,max(1,len(beats)-8),4))
    feats=np.array([[rms[s:s+8].mean(),bright[s:s+8].mean(),beats[s]/beats[-1]] for s in cands])
    f=(feats-feats.mean(0))/(feats.std(0)+1e-9); f[:,2]*=1.5
    chosen=[int(np.argmax(feats[:,0]))]
    while len(chosen)<min(COUNT[i],len(cands)):
        d=np.min([np.linalg.norm(f-f[c],axis=1) for c in chosen],axis=0)
        for c in chosen: d[c]=-1
        # no overlaps
        for c in chosen:
            for j,s in enumerate(cands):
                if abs(s-cands[c])<8: d[j]=-1
        chosen.append(int(np.argmax(d)))
    chosen.sort(key=lambda c:cands[c])
    for k,c in enumerate(chosen):
        s=cands[c]; start=beats[s]
        # the first kick: its onset exactly
        # the loop's own start and tempo: the comb (9 teeth, beats 0..8) that sits best on the sub-bass's onsets
        a0=int(start*sr); p0=per*sr; best=(-1e18,a0,p0)
        offs=np.arange(-int(0.05*sr),int(0.05*sr),11)
        for p in np.linspace(p0*0.99,p0*1.01,41):
            idx=a0+offs[:,None]+np.round(np.arange(9)[None,:]*p).astype(int)
            if idx.max()>=len(dsub) or idx.min()<0: continue
            sc=dsub[idx].sum(1); j=int(np.argmax(sc))
            if sc[j]>best[0]: best=(sc[j],a0+offs[j],p)
        _,st,p=best; st=int(st)-int(0.002*sr)
        L=int(round(8*p)); seg=x[st:st+L].copy(); B_loop=60*sr/p
        f_in=int(0.0015*sr); seg[:f_in]*=np.linspace(0,1,f_in); seg[-f_in*2:]*=np.linspace(1,0,f_in*2)
        seg/=max(1e-6,np.abs(seg).max()/0.89)
        name=f'{SHORT[i]}{k+1}'
        fn=f'loops/t{i}_{k+1}.wav'
        import os; os.makedirs('loops',exist_ok=True)
        ww=wave.open(fn,'wb'); ww.setnchannels(1); ww.setsampwidth(2); ww.setframerate(sr); ww.writeframes((seg*32767).astype('<i2').tobytes()); ww.close()
        out.append(dict(file=fn,bpm=round(B_loop,2),track=NAMES[i],name=f'{SHORT[i]} {k+1}',at=round(st/sr,1)))
    print(i,NAMES[i],B,len(cands),'cands ->',[round(beats[cands[c]]) for c in chosen])
json.dump(out,open('loops.json','w'),indent=1)
print(len(out),'loops')
