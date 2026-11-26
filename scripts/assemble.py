import json, subprocess
S='/tmp/claude-0/-home-user-Edit-Videos-/b5732f5b-d807-597a-8941-282bd96f7fae/scratchpad'; W=S+'/work'
d=json.load(open(W+'/durs.json')); n=len(d); T=0.3
PAC=S+'/fonts/Pacifico.ttf'; QS=S+'/fonts/Quicksand.ttf'; DJ='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
END=2.6
trans=['fade','smoothleft','circleopen','fade','smoothup','fadewhite','smoothleft','circleopen','fade','smoothright','dissolve','smoothleft','circleopen','fade']
inputs=[]
for i in range(n): inputs+=['-i',f'{W}/c{i:02d}.mp4']
# end card
a="min(1,max(0,(t-0.4)/0.4))"
endv=(f"color=c=0xffd6e7:s=1080x1920:r=30:d={END},format=yuv420p,"
      f"drawtext=fontfile={PAC}:text='thanks for watching':fontsize=92:fontcolor=white:x=(w-tw)/2:y='h*0.45-(1-{a})*20':alpha='{a}':shadowcolor=0xff5fa2:shadowx=4:shadowy=4,"
      f"drawtext=fontfile={DJ}:text='♡':fontsize=110:fontcolor=0xff5fa2:x=(w-tw)/2:y=h*0.45+150:alpha='min(1,max(0,(t-0.8)/0.4))'")
for k,(x,y,ph) in enumerate([(160,500,0),(880,620,1.1),(260,1300,.5),(820,1250,1.7)]):
    endv+=f",drawtext=fontfile={DJ}:text='✦':fontsize={44+12*(k%2)}:fontcolor=white:x={x}:y={y}:alpha='0.3+0.7*abs(sin(2.4*t+{ph}))'"
fc=[f"{endv}[vend]", f"anullsrc=r=48000:cl=stereo,atrim=0:{END}[aend]"]
for i in range(n): fc.append(f"[{i}:v]settb=1/30,setpts=PTS-STARTPTS[v{i}];[{i}:a]volume=0.35,asetpts=PTS-STARTPTS[a{i}]")
cur='v0'; acur='a0'; off=0; length=d[0]
clips=[f'v{i}' for i in range(1,n)]+['vend']; acl=[f'a{i}' for i in range(1,n)]+['aend']; ds=d[1:]+[END]
tr=trans+['fadewhite']
for j,(v,av,dd) in enumerate(zip(clips,acl,ds)):
    off=length-T
    fc.append(f"[{cur}][{v}]xfade=transition={tr[j]}:duration={T}:offset={off:.3f}[x{j}]")
    fc.append(f"[{acur}][{av}]acrossfade=d={T}[y{j}]")
    cur=f'x{j}'; acur=f'y{j}'; length=off+dd
fc.append(f"[{n}:a]volume=0.9[m];[{acur}][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]")
fc.append(f"[{cur}]format=yuv420p[vout]")
subprocess.run(['python3',S+'/music.py',f'{length:.3f}',W+'/music.wav'],check=True)
cmd=['ffmpeg','-v','error','-y']+inputs+['-i',W+'/music.wav','-filter_complex',';'.join(fc),'-map','[vout]','-map','[aout]',
     '-c:v','libx264','-preset','slow','-crf','19','-profile:v','high','-pix_fmt','yuv420p','-movflags','+faststart',
     '-c:a','aac','-b:a','192k','-t',f'{length:.3f}','/home/user/Edit-Videos-/cute_girly_vlog.mp4']
subprocess.run(cmd,check=True); print('length',length)
