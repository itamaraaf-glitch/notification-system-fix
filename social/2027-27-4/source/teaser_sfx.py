import numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; T=15.0; N=int(SR*T); rng=np.random.default_rng(7)
L=np.zeros(N); Rr=np.zeros(N)
def add(sig,t,g=1.0,pan=0.0):
    i=int(t*SR); s=sig[:max(0,N-i)]*g
    L[i:i+len(s)]+=s*np.sqrt((1-pan)/2); Rr[i:i+len(s)]+=s*np.sqrt((1+pan)/2)
def env(n,a,d):  # attack, exp decay (s)
    t=np.arange(n)/SR; return np.minimum(t/a if a>0 else 1,1)*np.exp(-t/d)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def kick(g=1):
    n=int(.5*SR);t=np.arange(n)/SR;f=45+120*np.exp(-t/.035);ph=2*np.pi*np.cumsum(f)/SR
    return np.tanh(2.2*np.sin(ph)*env(n,.001,.22))*g + lp(rng.standard_normal(n),3000)*env(n,0,.006)*.4
def hat(open_=False):
    n=int((.25 if open_ else .06)*SR);return hp(rng.standard_normal(n),7000)*env(n,0,.08 if open_ else .018)*.35
def clap():
    n=int(.3*SR);x=bp(rng.standard_normal(n),900,4000);e=np.zeros(n)
    for o in (0,.011,.022):e+=np.roll(env(n,0,.012),int(o*SR))
    return x*(e+env(n,0,.12)*.6)*.5
def whoosh(dur,rev=False):
    n=int(dur*SR);x=rng.standard_normal(n);t=np.linspace(0,1,n)
    out=np.zeros(n);seg=n//24
    for k in range(24):  # stepped sweeping band
        f=300*(30**(k/23));s=slice(k*seg,(k+1)*seg if k<23 else n);out[s]=bp(x,f*.7,min(f*1.4,20000))[s]
    e=t**2.2; out=out*e
    return out[::-1] if rev else out
def impact(g=1):
    n=int(2.2*SR);t=np.arange(n)/SR;f=38+60*np.exp(-t/.08)
    sub=np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.002,.7)
    nz=lp(rng.standard_normal(n),1800)*env(n,0,.25)*.5
    return np.tanh((sub*1.4+nz))*g
def riser(dur,f0=200,f1=1800):
    n=int(dur*SR);t=np.linspace(0,1,n);f=f0*(f1/f0)**(t**1.6);ph=2*np.pi*np.cumsum(f)/SR
    tone=(np.sin(ph)+.5*np.sin(ph*1.5)+.3*np.sin(ph*2.01));nz=hp(rng.standard_normal(n),2000)*t
    return (tone*.25+nz*.35)*t**2
def click():
    n=int(.04*SR);return bp(rng.standard_normal(n),2000,7000)*env(n,0,.004)*.9+np.sin(2*np.pi*180*np.arange(n)/SR)*env(n,0,.01)*.4
def beep(f,d=.11):
    n=int(d*SR);t=np.arange(n)/SR;x=np.sign(np.sin(2*np.pi*f*t))*.25+np.sin(2*np.pi*f*2*t)*.1
    return lp(x,5000)*np.minimum(1,np.minimum(t/.003,(d-t)/.01))
def tick(f=2400):
    n=int(.025*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*f*t)*env(n,0,.005)*.5
def ding():
    n=int(1.4*SR);t=np.arange(n)/SR;return sum(np.sin(2*np.pi*f*t)*a for f,a in((1318,1),(2637,.4),(1975,.3)))*env(n,.002,.35)*.3
def zap():
    n=int(.25*SR);t=np.arange(n)/SR;f=2500*np.exp(-t/.05)+80;return np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*env(n,0,.08)*.25
BEAT=.6
# --- bass + pad (A minor), sidechained
t=np.arange(N)/SR
def saw(f):return 2*((t*f)%1)-1
bass_notes=[(1.2,55),(3.6,55),(4.8,43.65),(6.0,49),(7.2,55),(8.4,41.2),(9.6,55)]
bass=np.zeros(N)
for i,(st,f) in enumerate(bass_notes):
    en=bass_notes[i+1][0] if i+1<len(bass_notes) else 10.55
    m=(t>=st)&(t<en);bass[m]+=(np.sin(2*np.pi*f*t[m])+.35*saw(f*2)[m])
bass=lp(bass,400)
pad=np.zeros(N)
for f in (220,261.63,329.63,440*1.0):
    pad+=saw(f)+saw(f*1.004)
pad=lp(pad,1400)*.05
padenv=np.clip((t-1.2)/3,0,1)*(t<10.55) + np.clip((t-10.8)/.05,0,1)*np.exp(-np.clip(t-10.8,0,None)/2.2)*(t>=10.8)*1.6
# sidechain pump
sc=np.ones(N)
for b in np.arange(1.2,10.5,BEAT):
    i=int(b*SR);k=min(N-i,int(BEAT*SR));sc[i:i+k]=1-.75*np.exp(-np.arange(k)/SR/.09)
music=bass*.32*sc+pad*padenv*sc
L+=music;Rr+=music
# lift: low drone intro
n=int(1.2*SR);add(lp(rng.standard_normal(n),200)*np.linspace(0,.4,n),0)
# drums
for i,b in enumerate(np.arange(1.2,10.5,BEAT)):
    add(kick(),b,.9)
    if b>=2.4: add(hat(),b+BEAT/2,.8,.3); add(hat(),b+BEAT/4,.35,-.3); add(hat(),b+3*BEAT/4,.35,-.3)
    if b>=3.6 and i%2==1: add(clap(),b,.7)
# transitions: whoosh into each cut + impact on key cuts
CUTS=[1.2,2.4,3.6,4.8,6.0,7.2,8.4,9.6,10.8]
for c in CUTS:
    add(whoosh(.35),c-.35,.45,-.4 if int(c*10)%2 else .4)
for c,g in ((1.2,.9),(4.8,.7),(9.6,.6)): add(impact(g),c)
# scene 0 typing
for tc in (.325,.5,.675,.85): add(click(),tc,.9)
add(riser(.7,150,1200),.5,.5)
# scene 4 alert beeps
for k in range(3): add(beep(1046),5.42+k*.16,.55); 
# scene 5 counter ticks accelerate then ding
ts=6.0+.9*(1-(1-np.linspace(0,1,26))**2)
for i,tc in enumerate(ts): add(tick(2000+i*30),tc,.6,(-1)**i*.3)
add(ding(),6.92,.8)
# scene 6 driftguard: warble calming
n=int(1.2*SR);tt=np.arange(n)/SR;w=np.sin(2*np.pi*(300+200*np.sin(2*np.pi*7*tt)*(1-np.clip(tt/1.05,0,1)))*tt)*np.exp(-tt/1.1)*.15
add(w,7.2)
# scene 7 score fill sweep
add(riser(1.0,400,1600)*.6,7.45,.35)
# tunnel: big riser, zap at year switch, silence gap, giant hit
add(riser(1.1,120,2400),9.5,.9)
add(zap(),10.2,.9)
add(impact(1.3),10.8)
n=int(.6*SR);add(hp(rng.standard_normal(n),3000)*env(n,0,.4)*.3,10.8)
# reverb
def rev(x,dec=1.6,mix=.22):
    n=int(dec*2*SR);ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR/(dec/3));ir=lp(ir,5000);ir/=np.sqrt((ir**2).sum())
    return x+fftconvolve(x,ir)[:len(x)]*mix
L=rev(L);Rr=rev(Rr[::-1])[::-1]*0+rev(Rr)
# master: fade out tail, limiter
fade=np.clip((15-t)/1.2,0,1);L*=fade;Rr*=fade
m=np.stack([L,Rr],1);m=np.tanh(m/np.percentile(np.abs(m),99.9)*1.1)*.89
with wave.open('teaser_sfx.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
print('ok',np.abs(m).max())
