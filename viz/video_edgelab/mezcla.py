import json,numpy as np,soundfile as sf,pyloudnorm as ln
from pedalboard import Pedalboard,Reverb,Compressor,HighpassFilter,LowpassFilter,PeakFilter,HighShelfFilter,LowShelfFilter,Limiter,Gain
from scipy.signal import resample_poly
SR=48000;J=json.load(open("tl.json"));E,V=J["E"],J["V"];TOT=int((E["fin"]+.6)*SR)
def lee(f):
    x,s=sf.read(f,dtype="float32",always_2d=True)
    if s!=SR: from math import gcd;q=gcd(SR,s);x=resample_poly(x,SR//q,s//q,axis=0).astype("float32")
    if x.shape[1]==1: x=np.repeat(x,2,1)
    return x
def aj(x): y=np.zeros((TOT,2),"float32");m=min(TOT,len(x));y[:m]=x[:m];return y
P=lambda x,*b:Pedalboard(list(b))(x.T,SR).T
M=ln.Meter(SR);niv=lambda x,l:x*10**((l-M.integrated_loudness(x))/20)
# voz: cada línea al mismo nivel, después cadena común
voz=np.zeros((TOT,2),"float32")
for i,v in V.items():
    x=lee(v["arch"]);x=x[int(v.get("ini",0)*SR):] if v.get("ini") else x
    l=ln.Meter(SR,block_size=min(.4,len(x)/SR*.9)).integrated_loudness(x);x=x*10**((-20-l)/20);k=int(.008*SR);x[:k]*=np.linspace(0,1,k)[:,None];x[-k:]*=np.linspace(1,0,k)[:,None];a=int(v["t"]*SR);voz[a:a+len(x)]+=x[:TOT-a]
voz=P(voz,HighpassFilter(70),PeakFilter(3400,1.2,.8),HighShelfFilter(9000,1.5),Compressor(-20,2,12,180))
voz=niv(voz,-17.5);voz+=P(voz,HighpassFilter(300),Reverb(room_size=.22,damping=.6,wet_level=1,dry_level=0,width=1))*.03
# música: grupos con su sala
G=dict(rit=(4,.05),bajo=(-1,.04),cuerdas=(-3,.22),color=(0,.16),frente=(-2,.18));mus=np.zeros((TOT,2),"float32")
for k,(db,s) in G.items():
    x=aj(lee(f"aud/{k}.wav"))*10**(db/20)
    if k=="cuerdas": x=P(x,PeakFilter(400,-2,1),HighShelfFilter(6000,2))
    if k=="bajo": x=P(x,LowShelfFilter(90,3),Compressor(-22,3,8,120))
    if k=="rit": x=P(x,Compressor(-20,3,4,80),HighShelfFilter(7000,2))
    mus+=x+P(x,HighpassFilter(220),Reverb(room_size=.72,damping=.45,wet_level=1,dry_level=0,width=1))*s
# parada de cinta en «mentira», y silencios dramáticos
def freno(x,t,d=.55):
    a=int(t*SR);n=int(d*SR);u=np.arange(n)/n;pos=np.cumsum((1-u)**1.6);s=x[a:a+n].copy();idx=np.clip(a-int(.15*SR)+pos,0,TOT-2);i=idx.astype(int);f=(idx-i)[:,None];x[a:a+n]=(x[i]*(1-f)+x[i+1]*f)*((1-u)**.6)[:,None]
    b=int((E["b0"]-.05)*SR);x[a+n:b]*=np.linspace(.0,.0,b-a-n)[:,None]
def calla(x,t0,t1,f0=.05,f1=.02,piso=0.):
    t=np.arange(TOT)/SR;g=np.interp(t,[t0,t0+f0,max(t0+f0,t1-f1),t1],[1,piso,piso,1]);x*=g[:,None]
freno(mus,E["a2"]-.06);calla(mus,E["cae"],E["c0"]-.02,.05);calla(mus,E["smash"]-.14,E["smash"]-.01,.03,.005,.1);calla(mus,E["clang"]-.16,E["clang"]-.01,.03,.005,.05)
calla(mus,E["cierra"]-.1,E["f0"]-.02,.05,.01);calla(mus,E["bonk"]+.55,E["j0"],.12,.01);calla(mus,E["distintas"]+.95,E["h0"],.3,.01);calla(mus,E["cierre"]-.02,E["chan1"]-.02,.05,.01)
mus=niv(mus,-17.5);mus=P(mus,Compressor(-14,1.6,20,160))
fx=aj(sf.read("aud/fx_seco.wav",dtype="float32")[0])+P(aj(sf.read("aud/fx_sala.wav",dtype="float32")[0]),HighpassFilter(140),Reverb(room_size=.78,damping=.5,wet_level=1,dry_level=0,width=1))*.9
calla(fx,E["cierre"]+.6,E["chan1"]-.03,.12,.01)
# la música se agacha bajo la voz (con anticipo), y se le abre lugar en los medios
e=np.abs(voz).max(1);h=int(.02*SR);b=e[:TOT//h*h].reshape(-1,h).max(1);on=(b>.02).astype(float);k=int(.10/.02)
on=np.array([on[max(0,i-14):i+k+1].max() for i in range(len(on))]);y=np.zeros(len(on));c=0
for i,o in enumerate(on): c+=(o-c)*(.30 if o>c else .075);y[i]=c
d=np.interp(np.arange(TOT),np.arange(len(y))*h,y)[:,None].astype("float32")
medio=P(mus,PeakFilter(1500,-5,.6),PeakFilter(3200,-4,.8));mus=(mus*(1-d)+medio*d)*10**(-9*d/20);fx=fx*10**(-7.5*d/20)
def sube(x,t0,t1,db):
    t=np.arange(TOT)/SR;x*=(10**(np.interp(t,[t0-.01,t0,t1,t1+.4],[0,db,db,0])/20))[:,None].astype("float32")
sube(mus,E["chan1"]-.01,E["fin"],4.5);sube(mus,E["clang"]-.01,E["clang"]+.5,5);sube(mus,E["cuenta"]-.01,E["cuenta"]+.4,3);sube(mus,E["juntas"]-.2,E["juntas"]+.1,3)
for k,db in(("smash",5),("clang",6),("bonk",5),("cierra",3)): sube(fx,E[k]-.01,E[k]+.35,db)
from scipy.ndimage import maximum_filter1d,uniform_filter1d
def limita(x,techo=10**(-1.3/20)):
    """anticipo de 4 ms, soltado suave: baja sólo donde el pico pasa el techo"""
    p=resample_poly(np.abs(resample_poly(x,2,1,axis=0)).max(1),1,1);p=p[:len(p)//2*2].reshape(-1,2).max(1)[:len(x)]
    g=np.minimum(1,techo/np.maximum(p,1e-9));n=int(.004*SR);g=1-maximum_filter1d(1-g,2*n+1)
    r=1-g;h=48;c=r[:len(r)//h*h].reshape(-1,h).max(1);k=np.exp(-h/SR/.09);y=0
    for i in range(len(c)): y=max(c[i],y*k);c[i]=y
    r=np.maximum(r,np.interp(np.arange(len(r)),np.arange(len(c))*h+h/2,c));g=1-maximum_filter1d(r,2*n+1);g=uniform_filter1d(g,2*n+1);return np.clip(x*g[:,None],-techo,techo).astype("float32")
def mastering(x):
    x=P(x,HighpassFilter(28),Compressor(-14,1.35,25,200))
    for _ in range(4): x=niv(x,-14);y=limita(x);x=x*10**((-14-M.integrated_loudness(y))/20)
    return limita(x)
mix=mastering(voz+mus*.95+fx*1.25);n=int(.5*SR);mix[-n:]*=np.linspace(1,0,n)[:,None]
sf.write("aud/mezcla.wav",mix,SR,subtype="PCM_24")
rms=lambda x,a,b:20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9)
print("LUFS",round(M.integrated_loudness(mix),2),"pico",round(20*np.log10(np.abs(mix).max()),2))
for i,v in V.items(): a,b_=v["t"],v["t"]+v["dur"];print(f"{i} voz {rms(voz,a,b_):.1f} mus {rms(mus*.95,a,b_):.1f} fx {rms(fx*1.25,a,b_):.1f}  margen {rms(voz,a,b_)-10*np.log10(10**(rms(mus*.95,a,b_)/10)+10**(rms(fx*1.25,a,b_)/10)):.1f}")
sf.write("aud/voz.wav",voz,SR);sf.write("aud/mus.wav",mus,SR)
