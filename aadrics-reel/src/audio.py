"""Builds mix.wav (stereo 44.1k): processed presenter dialogue + synthesized music + SFX, ducked."""
import json, os, subprocess, wave, numpy as np
from plan import CLIPS,U,HERE,VO_SPEED
SR=44100
TL=json.load(open(os.path.join(HERE,"timeline.json")))
TOTAL=TL["total"]; N=int((TOTAL+1.5)*SR)
WORK=os.environ.get("WORK","/tmp/claude-0/s/713296511290/scratchpad/build"); os.makedirs(WORK,exist_ok=True)
rng=np.random.default_rng(7)
def sh(c): subprocess.run(c,shell=True,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def load(p):
    w=wave.open(p); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    return x.reshape(-1,w.getnchannels()).mean(1)
def put(buf,x,t,g=1.0):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    if i>=len(buf): return
    j=min(len(buf),i+len(x)); buf[i:j]+=g*x[:j-i]
# ---------- dialogue
dial=np.zeros(N,np.float32); vo_present=False
for s in TL["scenes"]:
    out=f"{WORK}/d{s['id']}.wav"
    if s["id"]==1:
        vo=os.path.join(HERE,"vo1.mp3")
        if not os.path.exists(vo): print("NOTE: vo1.mp3 missing -> Scene 1 has no voice-over"); continue
        sh(f'ffmpeg -y -i "{vo}" -ac 1 -ar {SR} -af "atempo={VO_SPEED},loudnorm=I=-16:TP=-1.5:LRA=8,afade=t=in:d=0.03" {out}')
        x=load(out); put(dial,x,s["T"]+0.35); vo_present=True; continue
    a,b,sp=s["a"],s["b"],s["speed"]; L=s["L"]
    sh(f'ffmpeg -y -ss {a} -t {b-a} -i "{U+CLIPS[s["clip"]]}" -vn -ac 1 -ar {SR} -af "highpass=f=85,afftdn=nr=12:nf=-38,atempo={sp},loudnorm=I=-16:TP=-1.5:LRA=8,afade=t=in:d=0.04,afade=t=out:st={L-0.2:.2f}:d=0.2" {out}')
    put(dial,load(out),s["T"])
# ---------- helpers
def env(t,a,d,r): # simple attack/decay envelope, array in seconds
    return np.minimum(t/a,1)*np.exp(-np.maximum(t-a,0)/d)*np.minimum(np.maximum((r-t)/0.02,0),1)
def mid(m): return 440*2**((m-69)/12)
def pluck(m,dur=1.2,amp=.5,bright=1.0):
    t=np.arange(int(dur*SR))/SR; f=mid(m)
    y=np.sin(2*np.pi*f*t)+.28*bright*np.sin(2*np.pi*f*2.0*t)*np.exp(-t*7)+.10*bright*np.sin(2*np.pi*f*5.04*t)*np.exp(-t*18)
    return (y*np.exp(-t*4.2)*np.minimum(t/0.004,1)*amp).astype(np.float32)
def tanpura(m,dur=2.6,amp=.25):
    t=np.arange(int(dur*SR))/SR; f=mid(m); y=0
    for h in range(1,9): y=y+np.sin(2*np.pi*f*h*t+h)/h**1.15*(1+0.5*np.sin(2*np.pi*0.7*t*h*0.3))
    return (y*np.exp(-t*1.5)*np.minimum(t/0.01,1)*amp*.5).astype(np.float32)
def padnote(m,dur,amp=.12):
    t=np.arange(int(dur*SR))/SR; f=mid(m); y=0
    for det in (-3,0,3.5):
        ff=f*2**(det/1200); y=y+np.sin(2*np.pi*ff*t)+.35*np.sin(2*np.pi*2*ff*t)+.12*np.sin(2*np.pi*3*ff*t)
    e=np.minimum(t/0.9,1)*np.minimum((dur-t)/1.1,1).clip(0,1)
    return (y*e*amp/3).astype(np.float32)
def noise(dur): return rng.standard_normal(int(dur*SR)).astype(np.float32)
def lp_var(x,fc):  # one-pole lowpass with per-sample cutoff array
    a=1-np.exp(-2*np.pi*fc/SR); y=np.zeros_like(x); s=0.0
    for i in range(len(x)): s+=a[i]*(x[i]-s); y[i]=s
    return y
def whoosh(dur=0.9,amp=.30):
    n=int(dur*SR); t=np.linspace(0,1,n); x=noise(dur)
    fc=250+5200*np.sin(np.pi*t*0.5)**2
    y=lp_var(x,fc); y=y-lp_var(y,np.full(n,300.0))
    e=np.sin(np.pi*t)**2.2
    return (y*e*amp/ (np.abs(y).max()+1e-6)).astype(np.float32)
def pour(dur=1.3,amp=.22):
    n=int(dur*SR); t=np.arange(n)/SR; x=noise(dur)
    y=lp_var(x,np.full(n,3800.0))-lp_var(x,np.full(n,900.0))
    mod=0.55+0.45*np.sin(2*np.pi*(14+3*np.sin(2*np.pi*1.7*t))*t)
    bub=np.zeros(n,np.float32)
    for _ in range(9):
        c=int(rng.uniform(0.1,dur-0.2)*SR);f=rng.uniform(500,1400);k=np.arange(int(0.06*SR))/SR
        bub[c:c+len(k)]+=np.sin(2*np.pi*f*(1+6*k)*k)*np.exp(-k*55)*.5
    e=np.minimum(t/0.15,1)*np.minimum((dur-t)/0.25,1).clip(0,1)
    return (((y/np.abs(y).max())*mod*.7+bub)*e*amp).astype(np.float32)
def zap(dur=0.5,amp=.22):
    n=int(dur*SR); t=np.arange(n)/SR; f=200*np.exp(t*np.log(1100/200)/dur)
    y=np.sin(2*np.pi*np.cumsum(f)/SR)*(0.6+0.4*np.sin(2*np.pi*22*t))
    y+=0.3*np.sin(2*np.pi*np.cumsum(f*2)/SR)
    return (y*np.sin(np.pi*np.clip(t/dur,0,1))**1.5*amp).astype(np.float32)
def chime(m,dur=2.4,amp=.2):
    t=np.arange(int(dur*SR))/SR; f=mid(m)
    y=np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*3)+.2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*6)
    return (y*np.exp(-t*1.8)*np.minimum(t/0.003,1)*amp).astype(np.float32)
# ---------- music
BPM=96; beat=60/BPM; bar=4*beat
CH=[([50,57,62,66],[62,66,69,74,78]),([45,57,61,64],[61,64,69,73,76]),([47,59,62,66],[62,66,71,74,78]),([43,55,62,67],[62,67,71,74,79])]  # D A Bm G
music=np.zeros(N,np.float32); nb=int((TOTAL+1.5)/bar)+1
for b in range(nb):
    t0=b*bar; ch=CH[b%4]; last=(t0+bar>TL["end"]["T"])
    ch=CH[0] if t0>=TL["end"]["T"]-0.2 else ch
    for m in ch[0][1:]: put(music,padnote(m,bar+0.8,.10),t0)
    for k,r in enumerate((ch[0][0],ch[0][0]+7)): put(music,tanpura(r+0),t0+k*2*beat,.9)
    # kalimba arpeggio, eighth notes
    pat=[0,2,1,3,2,1,3,4]
    for k,pi in enumerate(pat):
        if rng.random()<0.12: continue
        put(music,pluck(ch[1][pi%5]+12*(1 if pi==4 else 0)-0,1.0,.36*(0.8+0.4*rng.random())),t0+k*beat/2+rng.normal(0,0.004))
    for k in range(4): # soft bass + thump
        put(music,pluck(ch[0][0]-12+ (0 if k%2==0 else 7),0.7,.34,0.2),t0+k*beat,1.0)
    for k in range(8): # shaker
        n_=noise(0.07); n_=(n_-lp_var(n_,np.full(len(n_),4500.0)))*np.exp(-np.arange(len(n_))/SR*60)*(0.05 if k%2 else 0.03)
        put(music,n_.astype(np.float32),t0+k*beat/2+0.01)
# intro nature ambience (soft rustle + two gentle chirps) and end swell
amb=noise(5.0); amb=lp_var(amb,np.full(len(amb),2400.0))-lp_var(amb,np.full(len(amb),500.0)); 
amb*=np.minimum(np.arange(len(amb))/SR/1.5,1)*np.minimum((5-np.arange(len(amb))/SR)/1.8,1).clip(0,1)*0.05
put(music,amb.astype(np.float32),0.0)
def chirp(f0,dur=.22,amp=.06):
    t=np.arange(int(dur*SR))/SR; ph=2*np.pi*(f0*t+300*np.sin(2*np.pi*18*t)/ (2*np.pi*18))
    return (np.sin(ph)*np.sin(np.pi*t/dur)**2*amp).astype(np.float32)
for tt,f in ((0.9,3400),(1.25,3900),(3.1,3100)): put(music,chirp(f),tt)
Tend=TL["end"]["T"]
sfx=np.zeros(N,np.float32)
for s in TL["scenes"][:-1]:  # whoosh centred on each transition
    nxt=s["T"]+s["L"]-0.5; put(sfx,whoosh(),nxt-0.15)
put(sfx,whoosh(1.1,.34),Tend-0.5-0.15)
s2=TL["scenes"][1]; put(sfx,zap(),s2["T"]+0.02)
s6=TL["scenes"][5]; put(sfx,pour(1.0),s6["T"]+0.0)
# final musical lift: riser + chime arpeggio at end card
n=int(2.2*SR);t=np.arange(n)/SR; ris=lp_var(noise(2.2),200+3500*(t/2.2)**2)*(t/2.2)**2*.35
put(sfx,(ris/np.abs(ris).max()*.18).astype(np.float32),Tend-1.6)
for k,m in enumerate((74,78,81,86,90)): put(sfx,chime(m,2.8,.16),Tend+0.0+k*0.16)
swell=padnote(62,TOTAL-Tend+1.4,.16)+padnote(66,TOTAL-Tend+1.4,.12)+padnote(69,TOTAL-Tend+1.4,.12)+padnote(74,TOTAL-Tend+1.4,.1)
put(music,swell,Tend-0.2)
# reverb (decaying noise IR) on music+sfx
def reverb(x,wet=.22,rt=0.45):
    ir=noise(1.3)*np.exp(-np.arange(int(1.3*SR))/SR/rt); ir[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR))
    nfft=1<<int(np.ceil(np.log2(len(x)+len(ir)))); y=np.fft.irfft(np.fft.rfft(x,nfft)*np.fft.rfft(ir/np.abs(ir).sum(),nfft),nfft)[:len(x)]
    return x*(1-wet)+y.astype(np.float32)*wet*3
music=reverb(music,.3); sfx=reverb(sfx,.15)
# music fade in / out; global gentle highpass via simple diff leak
tt=np.arange(N)/SR
music*=np.minimum(tt/1.2,1)*np.clip((TOTAL+0.6-tt)/2.6,0,1)
# ---------- ducking keyed on dialogue
w=int(0.05*SR); rms=np.sqrt(np.convolve(dial**2,np.ones(w)/w,'same')); gate=(rms>0.012).astype(np.float32)
a_=1-np.exp(-1/(0.04*SR)); r_=1-np.exp(-1/(0.45*SR)); e=np.zeros(N,np.float32); s_=0.0
gate_d=gate[::50]; 
for i in range(0,N,50):
    g=gate[i]; k=a_*50 if g>s_ else r_*50; s_+=min(k,1)*(g-s_); e[i:i+50]=s_
duck=1-0.62*e
m_gain=0.42; s_gain=0.9
mix=dial*1.0+music*m_gain*duck+sfx*s_gain*(1-0.8*e)
mix=np.tanh(mix*1.0)  # soft safety
# stereo: slight widening on music via delay
L=mix.copy(); R=mix.copy(); d=int(0.012*SR); R[d:]+=0.0; 
pad=music*m_gain*duck; R[d:]=mix[d:]-pad[d:]+pad[:-d]
st=np.stack([L,R],1)[:int(TOTAL*SR+0.5*SR)]
pk=np.abs(st).max(); st=st/pk*0.9
with wave.open(f"{WORK}/mix.wav","wb") as wv:
    wv.setnchannels(2);wv.setsampwidth(2);wv.setframerate(SR);wv.writeframes((st*32767).astype(np.int16).tobytes())
print("mix.wav ok", len(st)/SR, "vo1:",vo_present)
