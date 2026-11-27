# Step 1: tone-map iPhone HDR, crop to 1080x1920@30, apply soft pink grade. No text.
import subprocess, glob, json
U='/root/.claude/uploads/b5732f5b-d807-597a-8941-282bd96f7fae'
S='/tmp/claude-0/-home-user-Edit-Videos-/b5732f5b-d807-597a-8941-282bd96f7fae/scratchpad'; W=S+'/work'
order=['8810','8813','8815','8816','8822','8850','8854','8862','8866','8867','8871','8882','8883','8895','8897']
grade=("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.4:desat=0,"
       "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
       "fps=30,eq=saturation=1.1:brightness=0.025,colorbalance=rs=0.04:bs=0.03:rm=0.03:bm=0.02:rh=0.03,"
       "curves=all='0/0.05 0.5/0.52 1/0.97',split[a][b];[b]gblur=sigma=25[bb];[a][bb]blend=all_mode=screen:all_opacity=0.16,"
       "vignette=PI/5")
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
for i,o in enumerate(order):
    f=glob.glob(f'{U}/*IMG_{o}.mov')[0]
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-filter_complex',f'[0:v]{grade}[v];[0:a]aresample=48000,aformat=channel_layouts=stereo[a]',
        '-map','[v]','-map','[a]','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-c:a','pcm_s16le',f'{W}/g{i:02d}.mov'],check=True)
    print('graded',o,flush=True)
json.dump([dur(f'{W}/g{i:02d}.mov') for i in range(len(order))],open(W+'/gdurs.json','w'))
