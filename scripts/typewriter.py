from PIL import ImageFont
S='/tmp/claude-0/-home-user-Edit-Videos-/b5732f5b-d807-597a-8941-282bd96f7fae/scratchpad'
DS=S+'/fonts/DancingScript.ttf'; DJ='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
PINK='0xff7eb6'
def esc(t): return t.replace("'", "’").replace(':','\\:').replace(',','\\,')
def typed(text,fs,y,start,end_by,font=DS,color='white',shadow=PINK,cursor=True,maxdt=0.07):
    """Typewriter reveal: one drawtext per prefix, left edge fixed so text stays put while typing."""
    f=ImageFont.truetype(font,fs); full=f.getlength(text); x0=int((1080-full)/2)
    n=len(text); dt=max(0.02,min(maxdt,(end_by-start)/max(n,1)))
    out=[]
    for k in range(1,n+1):
        if text[k-1]==' ' and k<n: continue
        t0=start+(k-1)*dt
        nxt=k+1
        while nxt<=n and text[nxt-1]==' ': nxt+=1
        t1=start+(nxt-1)*dt if nxt<=n else None
        en=f"gte(t,{t0:.3f})" if t1 is None else f"between(t,{t0:.3f},{t1-0.0001:.4f})"
        out.append(f"drawtext=fontfile={font}:text='{esc(text[:k])}':fontsize={fs}:fontcolor={color}:x={x0}:y={y}"
                   f":shadowcolor={shadow}@0.85:shadowx=4:shadowy=4:enable='{en}'")
    if cursor:
        # blinking cursor that follows the text while typing, then blinks a few times and vanishes
        tend=start+n*dt
        for k in range(0,n+1):
            t0=start+k*dt if k>0 else start-0.25; t1=start+(k+1)*dt if k<n else tend+0.9
            cx=x0+int(f.getlength(text[:k]))+6
            blink="" if k<n else "*lt(mod(t-%.3f,0.3),0.15)"%tend
            out.append(f"drawtext=fontfile={DJ}:text='|':fontsize={int(fs*0.8)}:fontcolor={color}@0.9:x={cx}:y={y}+{int(fs*0.25)}"
                       f":enable='between(t,{t0:.3f},{t1:.3f}){blink}'")
    return out, start+n*dt, x0+int(full)
