"""Stacked facecam + content editor: parts -> jump cuts, zooms, banner, word captions, cover frame."""
import cv2,json,sys,subprocess,difflib,re,os,numpy as np
LUTS={}
W,H,FPS=1080,1920,30
CAMH,BAND=675,145
J='/home/claude/jobs/'
def words(f):
    out=[]
    for w in json.load(open(J+f+'.json')):
        t=w['w']
        if out and (re.match(r"^['’-]",t) or re.match(r'^[?!:;,.]+$',t) or out[-1]['w'].endswith(("'", "’"))):
            out[-1]['w']+=t if not re.match(r'^[?!]',t) else ' '+t; out[-1]['e']=w['e']
        else: out.append(dict(w))
    return out
def norm(s): return re.sub(r'\W','',s.lower())
def align(ws,txt):
    """corrected text mapped onto recognised word timings"""
    T=re.sub(r'\s+([?!:]+)',r'§\1',txt).split(); A=[norm(w['w']) for w in ws]; B=[norm(t) for t in T]; out=[]
    for op,a,b,c,d in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if c==d: continue
        if op=='insert':
            s=ws[a-1]['e'] if a else ws[0]['s']-.3*(d-c); e=ws[a]['s'] if a<len(ws) else s+.3*(d-c)
            e=max(e,s+.12*(d-c))
        else: s,e=ws[a]['s'],ws[b-1]['e']
        if op=='equal':
            for k in range(d-c): out.append(dict(s=ws[a+k]['s'],e=ws[a+k]['e'],w=T[c+k]))
        else:
            L=[len(t)+1 for t in T[c:d]]; t0=s
            for k,l in enumerate(L):
                t1=t0+(e-s)*l/sum(L); out.append(dict(s=t0,e=t1,w=T[c+k])); t0=t1
    for o in out: o['w']=o['w'].replace('§',' ')
    return out
def t2(t): t=max(0,t); return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
def fit(im,cw,ch):
    h,w=im.shape[:2]; return cv2.resize(im,(cw,ch),interpolation=cv2.INTER_CUBIC if cw>w else cv2.INTER_AREA)
def autocam(f):
    """facecam docked top-right above a white panel (leboncoin layout, zoom varies)"""
    r=f[:,1600:1900].astype(np.float32).mean(2); w=(r.mean(1)>244)&(r.std(1)<12)
    h=next((y for y in range(250,700) if w[y:y+6].all()),385)
    h=520 if h>450 else 385
    cw=h*1.6; return (1920-cw,0,cw,h-4)
def build(spec,out,preview=False,cover=None):
    segs=[];caps=[];t=0.0
    for pi,p in enumerate(spec['parts']):
        ws=[w for w in words(p['f']) if w['e']>p['s']+.02 and w['s']<p['e']-.02]
        if p.get('txt') and ws: ws=align(ws,p['txt'])
        if p.get('txt')=='' : ws=[]
        # jump cuts
        cuts=[];cur=p['s']
        if p.get('jc',True) and ws:
            pts=[p['s']]+[x for w in ws for x in (w['s'],w['e'])]+[p['e']]
            for a,b in zip([p['s']]+[w['e'] for w in ws],[w['s'] for w in ws]+[p['e']]):
                if b-a>p.get('gap',.7): cuts.append((cur,a+.15)); cur=b-.13
        cuts.append((cur,p['e']))
        cuts=[(a,b) for a,b in cuts if b-a>.08]
        for a,b in cuts:
            n=round((b-a)*FPS); segs.append((p,a,n))
            for w in ws:
                if w['s']>=a-.12 and w['s']<b: caps.append((t+max(0,w['s']-a),t+min(b-a,w['e']-a),w['w'],p))
            t+=n/FPS
    dur=t; print(out,'dur',round(dur,1),'segments',len(segs))
    if preview=='dry': print(' '.join(c[2] for c in caps)); return
    # captions
    cap_y=spec.get('cap_y',1330); ac=spec.get('accent','FFD600'); bgr=ac[4:]+ac[2:4]+ac[:2]
    ev=[];i=0;caps.sort(key=lambda c:c[0]);ch=[]
    for c in caps:
        if ch and (ch[-1] and ch[-1][-1][3] is not c[3] or len(ch[-1])>=3 or c[0]-ch[-1][-1][1]>.5 or ch[-1][-1][2].rstrip().endswith(('.','?','!',',')) or sum(len(x[2]) for x in ch[-1])+len(c[2])>19): ch.append([])
        if not ch: ch.append([])
        ch[-1].append(c)
    flat=[c for g in ch for c in g]
    for gi,g in enumerate(ch):
        nxt=ch[gi+1][0][0] if gi+1<len(ch) else dur
        for k,c in enumerate(g):
            e=g[k+1][0] if k+1<len(g) else min(nxt,c[1]+.35)
            if e-c[0]<.02: continue
            tx=' '.join((f'{{\\c&H{bgr}&}}{x[2].upper()}{{\\c&HFFFFFF&}}' if x is c else x[2].upper()) for x in g).replace(',','').replace('"','')
            pop='{\\fscx108\\fscy108\\t(0,80,\\fscx100\\fscy100)}' if k==0 else ''
            y=c[3].get('cap_y',cap_y)
            ev.append(f'Dialogue: 0,{t2(c[0]+1/FPS)},{t2(e+1/FPS)},Cap,,0,0,0,,{{\\an5\\pos({W//2},{y})}}{pop}{tx}')
    b=spec['banner']; bs=spec.get('bsize',62)
    ev.append(f'Dialogue: 1,{t2(.034)},{t2(dur+1)},Ban,,0,0,0,,{{\\an5\\pos({W//2},{CAMH+BAND//2})}}{b}')
    ass=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display Black,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,8,3,5,40,40,0,1
Style: Ban,Inter Display Black,{bs},&H00101010,&H00101010,&H00101010,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+'\n'.join(ev)
    open('/tmp/c.ass','w').write(ass)
    # audio
    au=[]
    cache={}
    for p,a,n in segs:
        if p['f'] not in cache:
            cache[p['f']]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',J+p['f']+'.mp4','-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
        x=cache[p['f']][int(a*48000):int(a*48000)+n*1600].copy()
        if len(x)<n*1600: x=np.pad(x,((0,n*1600-len(x)),(0,0)))
        r=np.linspace(0,1,480)[:,None]; x[:480]*=r; x[-480:]*=r[::-1]; au.append(x)
    au=np.concatenate([np.zeros((1600,2),np.float32)]+au); au.tofile('/tmp/a.f32')
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-f','f32le','-ar','48000','-ac','2','-i','/tmp/a.f32',
      '-vf','ass=/tmp/c.ass','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','/tmp/body.mp4'],stdin=subprocess.PIPE)
    acb=tuple(int(ac[k:k+2],16) for k in (4,2,0))
    ff.stdin.write((cover if cover is not None else np.zeros((H,W,3),np.uint8)).tobytes())
    caps_v={}
    for si,(p,a,n) in enumerate(segs):
        cap=caps_v.setdefault(p['f'],cv2.VideoCapture(J+p['f']+'.mp4'))
        fr=None
        if 'freeze' in p:
            ff_,ft=p['freeze'] if isinstance(p['freeze'],tuple) else (p['f'],p['freeze']); c2=cv2.VideoCapture(J+ff_+'.mp4'); c2.set(cv2.CAP_PROP_POS_MSEC,ft*1000); _,fr=c2.read()
        cap.set(cv2.CAP_PROP_POS_FRAMES,round(a*FPS))
        z=1.0 if si%2==0 else 1.15
        cx,cy,cw,chh=(0,0,480,300) if spec['cam']=='auto' else p.get('cam',spec['cam']); x,y,w,h=p.get('box',spec.get('box',(0,0,10,10)))
        nw,nh=cw/z,chh/z; cx2,cy2=cx+(cw-nw)/2,cy+(chh-nh)*.35
        last=None
        for k in range(n):
            ok,f=cap.read()
            if ok: last=f
            else: f=last
            if 'broll' in p:
                b0,b1,b2=p['broll']; ts=a+k/FPS
                if b0<=ts<b1:
                    bc=caps_v.setdefault('broll',cv2.VideoCapture(J+p['f']+'.mp4')); bc.set(cv2.CAP_PROP_POS_FRAMES,round((b2+ts-b0)*FPS)); ok2,fb=bc.read()
                    if ok2: f=fb
            if (p.get('cam') or spec['cam'])=='auto':
                cx,cy,cw,chh=autocam(f); za=1+(z-1)*.4; nw,nh=cw/za,chh/za; cx2,cy2=cx+(cw-nw)/2,cy+(chh-nh)*.35
            M=np.float32([[W/nw,0,-cx2*W/nw],[0,CAMH/nh,-cy2*CAMH/nh]])
            can=np.zeros((H,W,3),np.uint8)
            can[:CAMH]=cv2.warpAffine(f,M,(W,CAMH),flags=cv2.INTER_CUBIC)
            g=p.get('gamma',spec.get('gamma',1))
            if g!=1: can[:CAMH]=cv2.LUT(can[:CAMH],LUTS.setdefault(g,np.uint8([255*(i/255)**(1/g) for i in range(256)])))
            src=fr if fr is not None else f
            pw,ph=p.get('patch',spec.get('patch',(0,0)))
            if pw>x: src=src.copy(); src[:ph,x:pw]=src[:ph,pw:2*pw-x][:,::-1].copy()
            co=src[y:y+h,x:x+w]; AH=H-CAMH-BAND; hh=min(AH,round(h*W/w))
            co=fit(co,W,hh)
            if 'still' in p: co,hh=p['still'],AH
            if hh<AH:
                bg=cv2.resize(cv2.GaussianBlur(cv2.resize(co,(54,56)),(0,0),5),(W,AH),interpolation=cv2.INTER_LINEAR)
                can[-AH:]=cv2.convertScaleAbs(bg,alpha=.45); can[-AH:-AH+hh]=co
            else: can[-AH:]=co
            can[CAMH:CAMH+BAND]=acb
            ff.stdin.write(can.tobytes())
    ff.stdin.close(); assert ff.wait()==0
    os.replace('/tmp/body.mp4',out)
    return dur
