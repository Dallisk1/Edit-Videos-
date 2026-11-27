# Step 2: typewriter captions (Dancing Script), xfade transitions, click SFX on each transition, end card.
import json, subprocess, sys, wave
import numpy as np
S='/tmp/claude-0/-home-user-Edit-Videos-/b5732f5b-d807-597a-8941-282bd96f7fae/scratchpad'; W=S+'/work'
sys.path.insert(0,S)
from typewriter import typed, DS, DJ, PINK
from PIL import ImageFont
order=['8810','8813','8815','8816','8822','8850','8854','8862','8866','8867','8871','8882','8883','8895','8897']
d=json.load(open(W+'/gdurs.json')); n=len(d); T=0.5; END=2.8; SR=48000
trans=['zoomin','slideleft','circleopen','fadewhite','radial','slideup','zoomin','squeezeh','circleopen','slideright','fadewhite','diagtl','zoomin','circleopen','fadewhite']
caps={'8813':'brunch first','8822':'sip sip','8850':'then... shopping','8862':'shoe heaven','8866':'a little sparkle',
      '8871':'bubbles, please','8882':'sweet treat break','8895':'something pretty'}
def fit(text,fs,maxw=980):
    while ImageFont.truetype(DS,fs).getlength(text)>maxw: fs-=4
    return fs
def heart(x,y,t0,fs=80,color='white'):
    return (f"drawtext=fontfile={DJ}:text='♡':fontsize={fs}:fontcolor={color}:x={x}:y={y}"
            f":shadowcolor={PINK}@0.85:shadowx=3:shadowy=3:alpha='min(1,max(0,(t-{t0:.3f})/0.25))'")
def sparkles(pts,speed=2.2):
    return [f"drawtext=fontfile={DJ}:text='✦':fontsize={40+10*(k%2)}:fontcolor=white:x={x}:y={y}"
            f":alpha='0.25+0.75*abs(sin({speed}*t+{ph}))':shadowcolor={PINK}@0.7:shadowx=2:shadowy=2" for k,(x,y,ph) in enumerate(pts)]
def captions(i,o,dd):
    Y=int(1920*0.74)
    if i==0:
        a,_,_=typed('a girly little vlog',56,int(1920*0.68),0.15,0.55,cursor=False,maxdt=0.03)
        fs=fit('A Mini Houston Trip',112)
        b,te,_=typed('A Mini Houston Trip',fs,int(1920*0.68)+70,0.6,1.6)
        return a+b+[heart(500,int(1920*0.68)+230,te+0.1)]+sparkles([(120,300,0),(900,420,1.2),(200,1500,.6),(860,1350,1.8),(540,220,.9)])
    if o=='8897':
        a,te,_=typed('treat yourself, always',fit('treat yourself, always',92),Y,0.35,1.25,cursor=False)
        b,te2,xe=typed('xoxo',80,Y+120,te+0.05,te+0.4)
        return a+b+[heart(xe+18,Y+138,te2,60)]
    if o in caps:
        t=caps[o]; return typed(t,fit(t,104),Y,0.35,dd-T-0.2)[0]
    return []
fc=[]; inputs=[]
for i,o in enumerate(order):
    inputs+=['-i',f'{W}/g{i:02d}.mov']
    vf=','.join(['settb=1/30','setpts=PTS-STARTPTS']+captions(i,o,d[i]))
    fc.append(f"[{i}:v]{vf}[v{i}];[{i}:a]asetpts=PTS-STARTPTS[a{i}]")
# end card
e1,te,xe=typed('thanks for watching',fit('thanks for watching',110),int(1920*0.44),0.5,1.5,color='0xe8418f',shadow='white')
endv=",".join([f"color=c=0xffd6e7:s=1080x1920:r=30:d={END},format=yuv420p,settb=1/30"]+e1+
              [heart(490,int(1920*0.44)+170,te+0.15,110,'0xff5fa2')]+sparkles([(160,500,0),(880,620,1.1),(260,1300,.5),(820,1250,1.7)],2.4))
fc.append(f"{endv}[vend]"); fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{END}[aend]")
cur,acur,length='v0','a0',d[0]; offs=[]
for j,(v,av,dd) in enumerate(zip([f'v{i}' for i in range(1,n)]+['vend'],[f'a{i}' for i in range(1,n)]+['aend'],d[1:]+[END])):
    off=length-T; offs.append(off)
    fc.append(f"[{cur}][{v}]xfade=transition={trans[j]}:duration={T}:offset={off:.3f}[x{j}]")
    fc.append(f"[{acur}][{av}]acrossfade=d={T}[y{j}]")
    cur,acur,length=f'x{j}',f'y{j}',off+dd
# click SFX track: crisp camera-style click placed just as each transition starts
def click():
    t=np.arange(int(SR*0.09))/SR; rng=np.random.default_rng(7)
    noise=rng.standard_normal(len(t)); hp=np.diff(noise,prepend=0)
    a=hp*np.exp(-t*140)*0.8 + np.sin(2*np.pi*2600*t)*np.exp(-t*90)*0.35
    t2=t-0.035; b=np.where(t2>0, np.diff(rng.standard_normal(len(t)),prepend=0)*np.exp(-np.clip(t2,0,None)*170)*0.55,0)
    return a+b
c=click(); trk=np.zeros(int(SR*(length+0.5)))
for off in offs:
    s=int((off+0.04)*SR); trk[s:s+len(c)]+=c
trk=trk/np.abs(trk).max()*0.55
wv=wave.open(W+'/clicks.wav','wb'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
wv.writeframes((trk*32767).astype('<i2').tobytes()); wv.close()
inputs+=['-i',W+'/clicks.wav']
fc.append(f"[{n}:a]aformat=channel_layouts=stereo,aresample=48000[ck];[{acur}][ck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]")
fc.append(f"[{cur}]format=yuv420p[vout]")
open(W+'/filter.txt','w').write(';'.join(fc))
cmd=['ffmpeg','-v','error','-y']+inputs+['-filter_complex_script',W+'/filter.txt','-map','[vout]','-map','[aout]',
     '-c:v','libx264','-preset','slow','-crf','19','-profile:v','high','-pix_fmt','yuv420p','-movflags','+faststart',
     '-c:a','aac','-b:a','192k','-t',f'{length:.3f}','/home/user/Edit-Videos-/cute_girly_vlog.mp4']
subprocess.run(cmd,check=True); print('length',length,'transitions at',[round(x,2) for x in offs])
