import numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000;T=14.0;N=int(SR*T);rng=np.random.default_rng(5);t=np.arange(N)/SR
w=wave.open('orig.wav');o=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(float)/32768
o=o/ (np.sqrt((o**2).mean())+1e-9)*0.12   # normalise bed to fixed RMS
L=np.zeros(N);R=np.zeros(N);n=min(N,len(o));
duck=np.clip((8.9-t[:n])/0.4,0,1);L[:n]+=o[:n,0]*duck;R[:n]+=o[:n,1]*duck
def add(x,st,g=1,pan=0):
    i=int(st*SR);x=x[:max(0,N-i)]*g;L[i:i+len(x)]+=x*np.sqrt((1-pan)/2);R[i:i+len(x)]+=x*np.sqrt((1+pan)/2)
so=lambda k,f,o=2:butter(o,f,k,fs=SR,output='sos');lp=lambda x,f:sosfilt(so('low',f),x);hp=lambda x,f:sosfilt(so('high',f),x);bp=lambda x,a,b:sosfilt(so('band',[a,b]),x)
def env(n,a,d):tt=np.arange(n)/SR;return np.minimum(tt/a if a else 1,1)*np.exp(-tt/d)
def impact(g=1,d=.8):
    n=int(3*SR);tt=np.arange(n)/SR;sub=np.sin(2*np.pi*np.cumsum(34+80*np.exp(-tt/.08))/SR)*env(n,.002,d)
    return np.tanh(sub*1.5+lp(rng.standard_normal(n),1600)*env(n,0,.28)*.6)*g
def riser(d,f0,f1):
    n=int(d*SR);x=np.linspace(0,1,n);f=f0*(f1/f0)**(x**1.5);ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)*.3+np.sin(ph*1.5)*.15+hp(rng.standard_normal(n),3000)*.35*x)*x**2
def whoosh(d,rev=False):
    n=int(d*SR);x=rng.standard_normal(n);out=np.zeros(n);seg=n//20
    for k in range(20):f=300*(25**(k/19));s=slice(k*seg,(k+1)*seg if k<19 else n);out[s]=bp(x,f*.7,min(f*1.4,20000))[s]
    out*=np.linspace(0,1,n)**2;return out[::-1] if rev else out
def shimmer(d,base):
    n=int(d*SR);tt=np.arange(n)/SR;x=sum(np.sin(2*np.pi*base*m*tt+m)*a for m,a in((1,1),(1.5,.6),(2,.5),(3,.25)));return x*np.minimum(tt/.4,1)*np.exp(-tt/1.3)*.12
def zap():
    n=int(.25*SR);tt=np.arange(n)/SR;f=2500*np.exp(-tt/.05)+80;return np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*env(n,0,.08)*.22
def saw(f):return 2*((t*f)%1)-1
# caption swishes
for st in (1.55,4.65):add(whoosh(.45,True)*.5,st,.5,.3)
# riser + whoosh into the whip zoom, impact on the cut
add(riser(1.2,140,2200),7.4,.8);add(whoosh(.4),8.2,.6);add(impact(1.1),8.6)
# tunnel: pulsing drone, zap at year flip
m=(t>=8.6)&(t<9.8);dr=lp(saw(55)+saw(55.4),300)*.25*m*(0.6+0.4*np.sin(2*np.pi*6*t));L+=dr;R+=dr
add(zap(),9.2,1);add(riser(.6,400,3000),9.2,.5)
# end card hit + lifted chord + shimmer
add(impact(1.4,1.6),9.8);add(shimmer(4,1318),9.8,1.0)
pad=sum(saw(f)+saw(f*1.005) for f in (110,138.59,164.81,220,329.63));pad=lp(pad,1400)*.035*np.clip((t-9.8)/.05,0,1)*np.exp(-np.clip(t-9.8,0,None)/2.5)*(t>=9.8)
L+=pad;R+=pad
def rev(x,dec=1.8,mix=.22):
    n=int(dec*2*SR);ir=lp(rng.standard_normal(n),4500)*np.exp(-np.arange(n)/SR/(dec/3));ir/=np.sqrt((ir**2).sum());return x+fftconvolve(x,ir)[:len(x)]*mix
L=rev(L);R=rev(R);fade=np.clip((14-t)/1.2,0,1);L*=fade;R*=fade
mm=np.stack([L,R],1);mm=np.tanh(mm/np.percentile(np.abs(mm),99.95)*.9)*.9
with wave.open('tt_sfx.wav','wb') as w2:
    w2.setnchannels(2);w2.setsampwidth(2);w2.setframerate(SR);w2.writeframes((mm*32767).astype('<i2').tobytes())
print('ok')
