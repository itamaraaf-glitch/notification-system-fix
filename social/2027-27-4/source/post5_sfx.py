import numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000;T=15.0;N=int(SR*T);rng=np.random.default_rng(3);t=np.arange(N)/SR
L=np.zeros(N);R=np.zeros(N)
def add(x,st,g=1,pan=0):
    i=int(st*SR);x=x[:max(0,N-i)]*g;L[i:i+len(x)]+=x*np.sqrt((1-pan)/2);R[i:i+len(x)]+=x*np.sqrt((1+pan)/2)
def sos(k,f,o=2):return butter(o,f,k,fs=SR,output='sos')
lp=lambda x,f,o=2:sosfilt(sos('low',f,o),x);hp=lambda x,f,o=2:sosfilt(sos('high',f,o),x);bp=lambda x,a,b:sosfilt(sos('band',[a,b]),x)
def env(n,a,d):tt=np.arange(n)/SR;return np.minimum(tt/a if a else 1,1)*np.exp(-tt/d)
def stepf(g=1):
    n=int(.35*SR);tt=np.arange(n)/SR
    thud=np.sin(2*np.pi*(70+60*np.exp(-tt/.02))*tt)*env(n,.001,.05)
    scuff=bp(rng.standard_normal(n),900,5000)*env(n,.002,.03)*.5+bp(rng.standard_normal(n),2500,8000)*env(n,.03,.025)*np.clip((tt-.03)*40,0,1)*.2
    return (thud*.9+scuff)*g
def impact(g=1,d=1.2):
    n=int(3*SR);tt=np.arange(n)/SR;sub=np.sin(2*np.pi*np.cumsum(34+70*np.exp(-tt/.09))/SR)*env(n,.002,d)
    return np.tanh(sub*1.5+lp(rng.standard_normal(n),1500)*env(n,0,.3)*.6)*g
def riser(d,f0,f1):
    n=int(d*SR);x=np.linspace(0,1,n);f=f0*(f1/f0)**(x**1.5);ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)*.3+np.sin(ph*1.5)*.15+hp(rng.standard_normal(n),3000)*.35*x)*x**2
def glitch(d=.7):
    n=int(d*SR);out=np.zeros(n);i=0
    while i<n:
        L_=int(rng.uniform(.01,.05)*SR);f=rng.choice([800,1600,3200,240,5000]);seg=np.arange(min(L_,n-i))/SR
        out[i:i+len(seg)]=(np.sign(np.sin(2*np.pi*f*seg))*.25 if rng.random()<.6 else rng.standard_normal(len(seg))*.3)*(rng.random()>.25)
        i+=L_
    return hp(out,300)*np.linspace(1,.3,n)
def shimmer(d=2.0,base=880):
    n=int(d*SR);tt=np.arange(n)/SR;x=sum(np.sin(2*np.pi*base*m*tt+m)*a for m,a in((1,1),(1.5,.6),(2,.5),(3,.25)))
    return x*np.minimum(tt/.6,1)*np.exp(-tt/1.2)*.12
def saw(f):return 2*((t*f)%1)-1
# ambience: city/train rumble + air
amb=lp(rng.standard_normal(N),180,4)*3.0+bp(rng.standard_normal(N),400,1200)*.15
amb*=np.clip(t/1.2,0,1)*(1-0.6*np.clip((t-9)/2,0,1))
# rumble pulses (passing carriages)
amb*=1+.35*np.sin(2*np.pi*1.6*t)
L+=amb*.5;R+=amb*.5
# pad: minor until 9.4, then lifted major
def chord(fs,s0,s1,fi,fo):
    x=np.zeros(N)
    for f in fs:x+=saw(f)+saw(f*1.005)+saw(f*.995)
    m=np.clip((t-s0)/fi,0,1)*np.clip((s1-t)/fo,0,1);return lp(x,1100)*m*.03
padA=chord([110,130.81,164.81,220],0,9.6,2.5,.5)
padB=chord([110,138.59,164.81,246.94,329.63],9.4,15.2,.08,3)*1.3
L+=padA+padB;R+=padA+padB
# heartbeat-like low pulse building tension 4.6 -> 9.4
for b in np.arange(4.6,9.3,.75):
    add(impact(.32,.18),b);add(impact(.2,.15),b+.18)
# footsteps synced to the stride
k=1
while k/1.8<14.8:
    st=k/1.8;add(stepf(.8*(0.6 if st>9.4 else 1)*(1 if k%2 else .85)),st,1,.15*(-1)**k);k+=1
# year flip: glitch + flash impact
add(glitch(.7),1.7,.7);add(impact(.9),2.05);add(shimmer(2.2,1318),2.05,.8)
# text reveal swells
for st in (2.4,4.6,5.9):add(shimmer(1.6,880 if st!=5.9 else 1046),st,.6,.2)
# scan sweep
n=int(2.2*SR);x=np.linspace(0,1,n);sw=bp(rng.standard_normal(n),200+2400*x.mean(),6000);
f=300*(12**x);ph=2*np.pi*np.cumsum(f)/SR;add((np.sin(ph)*.12+hp(rng.standard_normal(n),4000)*.08)*np.sin(np.pi*x),4.0,1,-.3)
# build + drop
add(riser(1.0,120,2000),8.4,.9);add(impact(1.3,1.8),9.4);add(shimmer(4,1760),9.4,1.0)
add(hp(rng.standard_normal(int(.8*SR)),3000)*env(int(.8*SR),0,.5)*.3,9.4)
# reverb
def rev(x,dec=2.2,mix=.25):
    n=int(dec*2*SR);ir=lp(rng.standard_normal(n),4500)*np.exp(-np.arange(n)/SR/(dec/3));ir/=np.sqrt((ir**2).sum());return x+fftconvolve(x,ir)[:len(x)]*mix
L=rev(L);R=rev(R)
fade=np.clip(t/0.6,0,1)*np.clip((15-t)/1.5,0,1);L*=fade;R*=fade
m=np.stack([L,R],1);m=np.tanh(m/np.percentile(np.abs(m),99.95)*.9)*.9
with wave.open('p5_sfx.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
print('ok')
