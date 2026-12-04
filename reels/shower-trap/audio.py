import numpy as np, wave
SR=48000; T=32.77; N=int(SR*T); t=np.arange(N)/SR
def note(m): return 440*2**((m-69)/12)
bpm=96; beat=60/bpm; bar=4*beat
chords=[[57,60,64,67,71],[53,57,60,64,67],[48,55,59,64,67],[55,59,62,66,69]]
pad=np.zeros(N); pl=np.zeros(N); bass=np.zeros(N); kick=np.zeros(N)
nb=int(T/bar)+1
for b in range(nb):
    ch=chords[b%4]; s=int(b*bar*SR); e=min(N,int((b+1)*bar*SR)+SR//2)
    tt=np.arange(e-s)/SR; env=np.minimum(1,tt/0.6)*np.exp(-np.maximum(0,tt-bar)/0.3)
    for m in ch:
        f=note(m); pad[s:e]+=env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt+0.5)+0.15*np.sin(2*np.pi*f*1.003*tt))/len(ch)
    fb=note(ch[0]-12); bass[s:e]+=env*np.sin(2*np.pi*fb*tt)*0.6
    for k in range(8):  # 8th note arpeggio
        ss=int((b*bar+k*beat/2)*SR)
        if ss>=N: break
        L=min(N-ss,int(0.6*SR)); tk=np.arange(L)/SR
        f=note(ch[[0,2,4,2,1,3,4,3][k]]+12)
        pl[ss:ss+L]+=np.exp(-tk*7)*(np.sin(2*np.pi*f*tk)+0.4*np.sin(2*np.pi*2*f*tk))*(0.9 if k%2==0 else 0.6)
    for k in range(4):
        ss=int((b*bar+k*beat)*SR)
        if ss>=N: break
        L=min(N-ss,int(0.25*SR)); tk=np.arange(L)/SR
        kick[ss:ss+L]+=np.sin(2*np.pi*(50+90*np.exp(-tk*30))*tk)*np.exp(-tk*14)
mus=0.55*pad+0.22*pl+0.35*bass
hook_end=2.87
kick*= (t>hook_end)   # beat drops after the hook
mus=mus+0.45*kick
# whooshes at scene changes
rng=np.random.default_rng(1)
starts=[2.87+2.25*i for i in range(13)]
for st in starts:
    s=int((st-0.25)*SR); L=int(0.5*SR); tk=np.arange(L)/SR
    nz=rng.standard_normal(L); nz=np.convolve(nz,np.ones(30)/30,'same')
    mus[s:s+L]+=nz*np.sin(np.pi*tk/0.5)**2*0.5
# duck under voice during hook, fade in/out
gain=np.where(t<hook_end,0.18,0.5); gain=np.convolve(gain,np.ones(4800)/4800,'same')
gain*=np.minimum(1,t/0.3)*np.minimum(1,(T-t)/1.5)
mus=mus*gain; mus/=np.abs(mus).max()/0.5
w=wave.open('music.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mus*32767).astype(np.int16).tobytes()); w.close()
