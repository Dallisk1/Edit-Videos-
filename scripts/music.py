import numpy as np, wave, sys
sr=48000; dur=float(sys.argv[1]); out=sys.argv[2]
bpm=96; beat=60/bpm
N=int(sr*(dur+1)); mix=np.zeros((N,2))
def note(f): return 440*2**((f-69)/12)
def add(sig,t,pan=0.5,g=1.0):
    i=int(t*sr); j=min(N,i+len(sig))
    if i>=N: return
    s=sig[:j-i]*g; mix[i:j,0]+=s*(1-pan)*2**.5*.7; mix[i:j,1]+=s*pan*2**.5*.7
def bell(m,l=1.6):
    t=np.arange(int(sr*l))/sr; f=note(m)
    s=np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*6)+.15*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*9)
    return s*np.exp(-t*3.2)*np.minimum(1,t*400)
def pad(ms,l):
    t=np.arange(int(sr*l))/sr; s=sum(np.sin(2*np.pi*note(m)*t)+.5*np.sin(2*np.pi*note(m)*1.003*t) for m in ms)
    env=np.minimum(1,t/0.4)*np.minimum(1,(l-t)/0.5); return s*env/len(ms)
def bass(m,l):
    t=np.arange(int(sr*l))/sr; return np.sin(2*np.pi*note(m)*t)*np.exp(-t*2.5)*np.minimum(1,t*200)
def shaker(l=.08):
    t=np.arange(int(sr*l))/sr; return np.random.randn(len(t))*np.exp(-t*60)
def kick():
    t=np.arange(int(sr*.25))/sr; return np.sin(2*np.pi*(50+90*np.exp(-t*30))*t)*np.exp(-t*12)
# F - Dm - Bb - C in F major (bright, sweet)
chords=[[65,69,72],[62,65,69],[58,62,65],[60,64,67]]
roots=[41,38,34,36]
mel=[[77,76,77,81,79,77,76,72],[74,72,74,77,76,74,72,69],[70,72,74,77,74,72,70,69],[72,74,76,79,76,74,72,76]]
bar=4*beat; t=0; k=0
while t<dur:
    c=k%4
    add(pad([m-12 for m in chords[c]]+chords[c],bar+.3),t,.5,.10)
    add(bass(roots[c],bar),t,.5,.35)
    add(bass(roots[c],bar),t+2*beat,.5,.22)
    for i,m in enumerate(mel[c]):
        if k%8>=4 and i%2==1: m+=12 if m<80 else 0
        add(bell(m),t+i*beat/2,.35+.3*(i%2),.22)
    for i in range(8):
        add(shaker(),t+i*beat/2+beat/4*(i%2==0)*0,.7,.05 if i%2 else .025)
    if k>=1:
        for b in range(4): add(kick(),t+b*beat,.5,.28 if b%2==0 else .12)
    t+=bar; k+=1
# simple reverb-ish: feedback delays
for d,g in [(0.137,.25),(0.211,.18),(0.293,.12)]:
    n=int(d*sr); mix[n:,0]+=mix[:-n,1]*g; mix[n:,1]+=mix[:-n,0]*g
mix=mix[:int(sr*dur)]
fade=int(sr*2.5); mix[-fade:]*=np.linspace(1,0,fade)[:,None]; mix[:int(sr*.3)]*=np.linspace(0,1,int(sr*.3))[:,None]
mix/=np.abs(mix).max()/0.8
w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix*32767).astype('<i2').tobytes()); w.close()
