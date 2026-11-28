# "The Dream Academie Planner" edit: hard cuts on a ~1.5s rhythm, typed title, click on each cut.
import subprocess, glob, sys, wave, numpy as np
U='/root/.claude/uploads/b5732f5b-d807-597a-8941-282bd96f7fae'
S='/tmp/claude-0/-home-user-Edit-Videos-/b5732f5b-d807-597a-8941-282bd96f7fae/scratchpad'; V=S+'/v2'
sys.path.insert(0,S); from typewriter import typed
PF=S+'/fonts/PlayfairItalic.ttf'; SR=48000
def src(key): return glob.glob(f'{U}/*{key}*.mov')[0]
TM=("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.4:desat=0,"
    "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
IMG_GRADE="colorbalance=rs=-0.02:gs=0.02:bs=-0.04:rm=-0.04:gm=0.03:bm=-0.06:gh=0.01:bh=-0.03,eq=contrast=1.05:saturation=0.95"
SR_GRADE="colorbalance=rm=0.02:bm=-0.03:rh=0.02:bh=-0.02,eq=contrast=1.08:saturation=1.1:brightness=0.02"
# (source, kind, in, dur, crop-center-x for landscape)
segs=[('IMG_9361','land',0.2,2.0,0.64),('IMG_9363','port',0.4,2.4,0),('IMG_9364','port',0.3,1.5,0),
      ('IMG_9365','port',0.3,1.6,0),('IMG_9366','port',0.3,1.4,0),('IMG_9367','port',0.4,1.6,0),
      ('IMG_9370','port',0.3,1.6,0),  # IMG_9368/9369 removed: repeated the same sticker sheet
      # planner part: screen-recording pieces in the order they were sent (1 -> 6)
      ('ed653cea','sr',1.6,2.0,0),('ed653cea','sr',6.6,1.6,0),
      ('caf23626','sr',0.5,1.6,0),('caf23626','sr',5.0,2.0,0),('caf23626','sr',8.0,1.6,0),
      ('ad48ba19','sr',3.5,1.8,0),('ad48ba19','sr',9.2,1.8,0),
      ('7981b36a','sr',6.2,1.8,0),
      ('e839ca11','sr',0.2,3.3,0),
      ('2c54f32f','sr',0.6,2.6,0)]
lst=[]; total=0; cuts=[]
for k,(key,kind,t0,d,cx) in enumerate(segs):
    out=f'{V}/seg/s{k:02d}.mp4'
    if kind=='port':
        vf=f"{TM},{IMG_GRADE},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
    elif kind=='land':
        # fill the whole frame like the other clips: 9:16 window out of the sideways shot
        x=int(3840*cx-607); x=max(0,min(3840-1215,x))
        vf=f"{TM},{IMG_GRADE},crop=1215:2160:{x}:0,scale=1080:1920"
    else:
        # full (zoomed-out) frame; iPhone AssistiveTouch button blurred away (only that small patch is processed)
        vf=(f"crop=1180:2096:0:230,split[full][p];[p]crop=260:260:933:437,removelogo={V}/mask_small.png[fix];"
            f"[full][fix]overlay=933:437,{SR_GRADE},scale=1080:1920:flags=lanczos")
    import os
    if not os.path.exists(out): subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t0),'-t',str(d),'-i',src(key),'-filter_complex',f'[0:v]{vf},fps=30,setsar=1,format=yuv420p[v]',
                    '-map','[v]','-an','-c:v','libx264','-preset','medium','-crf','16',out],check=True)
    lst.append(f"file '{out}'"); 
    if k>0: cuts.append(total)
    total+=round(d*30)/30
open(V+'/list.txt','w').write('\n'.join(lst))
# clicks
t=np.arange(int(SR*0.09))/SR; rng=np.random.default_rng(7)
c=np.diff(rng.standard_normal(len(t)),prepend=0)*np.exp(-t*140)*0.8+np.sin(2*np.pi*2600*t)*np.exp(-t*90)*0.35
t2=t-0.035; c+=np.where(t2>0,np.diff(rng.standard_normal(len(t)),prepend=0)*np.exp(-np.clip(t2,0,None)*170)*0.55,0)
trk=np.zeros(int(SR*(total+0.5)))
for x in cuts: s=int(x*SR); trk[s:s+len(c)]+=c
trk=trk/np.abs(trk).max()*0.5
w=wave.open(V+'/clicks.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((trk*32767).astype('<i2').tobytes()); w.close()
# title: typed in two lines, soft pink, then fades away
TC='0xf9c9dc'; SH='0x5a2840'
l1,te1,_=typed('The Dream Academie',96,430,0.3,1.7,font=PF,color=TC,shadow=SH)
l2,te2,_=typed('Planner',96,560,te1+0.1,te1+0.7,font=PF,color=TC,shadow=SH)
l1=l1[:-1]  # drop line-1 final blinking cursor so only line 2's cursor blinks
title=[f.replace("@0.85","@0.35").replace("shadowx=4:shadowy=4","shadowx=3:shadowy=4:borderw=3:bordercolor=0x9e4f72@0.75") for f in l1+l2]
# cursor of line 1 should vanish once line 2 starts
fade_at=4.2
vf=",".join(title)
fc=(f"[0:v]{vf}[t];[0:v][t]blend=all_expr='if(lt(T,{fade_at}),B,if(lt(T,{fade_at+0.5}),A+(B-A)*(1-(T-{fade_at})/0.5),A))'[tv];"
    f"[tv]fade=t=out:st={total-0.6:.2f}:d=0.6[vout];anullsrc=r=48000:cl=stereo[aout]")
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',V+'/list.txt','-filter_complex',fc,
                '-map','[vout]','-map','[aout]','-c:v','libx264','-preset','slow','-crf','19','-profile:v','high','-pix_fmt','yuv420p',
                '-movflags','+faststart','-c:a','aac','-b:a','192k','-t',f'{total:.3f}','/home/user/Edit-Videos-/dream_academie_planner.mp4'],check=True)
print('total',total,'cuts',[round(x,2) for x in cuts])
