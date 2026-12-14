"""Base lo-fi chill propia (sin derechos): acordes tipo Rhodes, bajo, kick, caja suave y hi-hat.
Uso: python3 musica_chill.py salida.wav segundos"""
import sys, wave, numpy as np
SR=44100; BPM=84; beat=60/BPM
dur=float(sys.argv[2]); n=int(SR*(dur+1))
out=np.zeros((n,2))
rng=np.random.default_rng(7)
def nota(m): return 440*2**((m-69)/12)
def rhodes(f,l):
    t=np.arange(int(SR*l))/SR
    env=np.exp(-t*1.8)*(1-np.exp(-t*60))
    x=np.sin(2*np.pi*f*t+0.9*np.exp(-t*3)*np.sin(2*np.pi*f*t))+0.25*np.sin(2*np.pi*2*f*t)*np.exp(-t*4)
    return x*env*(1+0.15*np.sin(2*np.pi*4.5*t))
def put(x,t0,g,pan=0.5):
    i=int(t0*SR); x=x[:max(0,n-i)]
    out[i:i+len(x),0]+=x*g*(1-pan); out[i:i+len(x),1]+=x*g*pan
# Fmaj7 - Em7 - Dm7 - Cmaj7 (luminoso, mayor)
acordes=[[53,57,60,64],[52,55,59,62],[50,53,57,60],[48,52,55,59]]
bajos=[41,40,38,36]
compas=4*beat; t=0; k=0
while t<dur+1:
    a=acordes[k%4]
    for j,m in enumerate(a):
        put(rhodes(nota(m+12),compas*1.1),t+j*0.012,0.11,0.35+0.1*j)
    put(rhodes(nota(a[-1]+24),beat*1.5),t+2.5*beat,0.05,0.7)
    tb=np.arange(int(SR*compas*0.9))/SR
    put(np.sin(2*np.pi*nota(bajos[k%4])*tb)*np.exp(-tb*0.9)*(1-np.exp(-tb*80)),t,0.22)
    for b in range(4):
        tb2=t+b*beat
        tk=np.arange(int(SR*0.35))/SR
        if b in (0,2) or (b==3 and k%2): put(np.sin(2*np.pi*(50+90*np.exp(-tk*30))*tk)*np.exp(-tk*9),tb2 if b!=3 else tb2+beat/2,0.45)
        if b in (1,3):
            ts=np.arange(int(SR*0.25))/SR
            put(rng.standard_normal(len(ts))*np.exp(-ts*22)*0.5,tb2,0.12)
        for h in (0,0.5):
            th=np.arange(int(SR*0.05))/SR
            x=np.diff(rng.standard_normal(len(th)+1))*np.exp(-th*90)
            put(x,tb2+h*beat+(0.03 if h else 0),0.035,0.65)
    t+=compas; k+=1
# filtro paso bajo suave (calidez) y fundidos
from numpy.fft import rfft, irfft
for c in range(2):
    F=rfft(out[:,c]); fr=np.fft.rfftfreq(n,1/SR); F/=np.sqrt(1+(fr/4500)**4); out[:,c]=irfft(F,n)
out=out[:int(SR*dur)]
fi=int(SR*1.0); fo=int(SR*2.5)
out[:fi]*=np.linspace(0,1,fi)[:,None]; out[-fo:]*=np.linspace(1,0,fo)[:,None]
out/=np.abs(out).max()*1.12
with wave.open(sys.argv[1],'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out*32767).astype(np.int16).tobytes())
