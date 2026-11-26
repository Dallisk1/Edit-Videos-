import subprocess, json, os, glob
U='/root/.claude/uploads/b5732f5b-d807-597a-8941-282bd96f7fae'
S='/tmp/claude-0/-home-user-Edit-Videos-/b5732f5b-d807-597a-8941-282bd96f7fae/scratchpad'
W=f'{S}/work'; PAC=f'{S}/fonts/Pacifico.ttf'; QS=f'{S}/fonts/Quicksand.ttf'; DJ='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
order=['8810','8813','8815','8816','8822','8850','8854','8862','8866','8867','8871','8882','8883','8895','8897']
files={o:glob.glob(f'{U}/*IMG_{o}.mov')[0] for o in order}
caps={'8810':('a cute little day out','vlog'),'8813':('brunch first',None),'8822':('sip sip',None),
      '8850':('then... shopping',None),'8862':('shoe heaven',None),'8866':('a little sparkle',None),'8871':('bubbles, please',None),'8882':('sweet treat break',None),
      '8895':('something pretty',None),'8897':('xoxo',None)}
PINK='0xff7eb6'
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
def esc(t): return t.replace("'", "’").replace(':','\\:')
def text(t,fs,y,start=0.15,font=PAC,color='white'):
    a=f"if(lt(t,{start}),0,min(1,(t-{start})/0.35))"
    return (f"drawtext=fontfile={font}:text='{esc(t)}':fontsize={fs}:fontcolor={color}:x=(w-tw)/2:y='{y}-(1-{a})*20'"
            f":shadowcolor={PINK}@0.85:shadowx=4:shadowy=4:alpha='{a}'")
grade=("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.4:desat=0,"
       "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
       "fps=30,eq=saturation=1.1:brightness=0.025,colorbalance=rs=0.04:bs=0.03:rm=0.03:bm=0.02:rh=0.03,"
       "curves=all='0/0.05 0.5/0.52 1/0.97',split[a][b];[b]gblur=sigma=25[bb];[a][bb]blend=all_mode=screen:all_opacity=0.16,"
       "vignette=PI/5")
durs=[]
ONLY=os.environ.get('ONLY')
for i,o in enumerate(order):
    if ONLY and o!=ONLY: continue
    f=files[o]; d=dur(f); out=f'{W}/c{i:02d}.mp4'
    vf=grade
    if o in caps:
        t,sub=caps[o]
        if i==0:
            vf+=','+text(t,96,'h*0.70',0.3)
            vf+=','+text('♡',80,'h*0.70+130',0.6,DJ)
            vf+=','+text('a girly little vlog',44,'h*0.70-80',0.0,QS)
            for k,(x,y,ph) in enumerate([(120,300,0),(900,420,1.2),(200,1500,.6),(860,1350,1.8),(540,220,.9)]):
                vf+=(f",drawtext=fontfile={DJ}:text='✦':fontsize={40+10*(k%2)}:fontcolor=white:x={x}:y={y}"
                     f":alpha='0.25+0.75*abs(sin(2.2*t+{ph}))':shadowcolor={PINK}@0.7:shadowx=2:shadowy=2")
        elif o=='8897':
            vf+=','+text('treat yourself, always',64,'h*0.74',0.3)
            vf+=','+text('xoxo ♡',54,'h*0.74+110',0.8,DJ)
        else:
            vf+=','+text(t,84,'h*0.74',0.35)
    if o=='8883': vf=vf.replace("'treat yourself'","'treat yourself'")
    cmd=['ffmpeg','-v','error','-y','-i',f,'-filter_complex',f'[0:v]{vf}[v];[0:a]aresample=48000,aformat=channel_layouts=stereo[a]',
         '-map','[v]','-map','[a]','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000',out]
    subprocess.run(cmd,check=True); print('done',o,d,flush=True)
json.dump([dur(f'{W}/c{i:02d}.mp4') for i in range(len(order))],open(f'{W}/durs.json','w'))
