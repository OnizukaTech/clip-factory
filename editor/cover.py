import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from specs import COV,S
from specs6 import COV6,S6
from build import autocam
COV={**COV,**COV6};S={**S,**S6}
F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf';G='/usr/share/fonts/opentype/inter/Inter-Medium.otf'
Y=(255,214,0)
def cover(k):
    (f,t),tag,L=COV[k]; c=cv2.VideoCapture(f'/home/claude/jobs/{f}.mp4'); c.set(cv2.CAP_PROP_POS_MSEC,t*1000); _,im=c.read()
    x,y,w,h=map(int,autocam(im) if S[k]['cam']=='auto' else S[k]['cam']); im=im[y:y+h,x:x+w]
    if S[k]['cam']=='auto': # duo shot: keep both faces, wide band on top
        H2=int(1080*h/w); a=cv2.resize(im,(1080,H2),interpolation=cv2.INTER_LANCZOS4); can=np.full((1920,1080,3),(12,11,11),np.float32); y0=330; m=np.minimum(np.clip(np.arange(H2)/60,0,1),np.clip((H2-np.arange(H2))/160,0,1))[:,None,None]; can[y0:y0+H2]=a*m+can[y0:y0+H2]*(1-m); return finish(can,tag,L)
    fc=cv2.CascadeClassifier(CAS) if CAS else None
    cx=w/2
    if fc is not None:
        r=fc.detectMultiScale(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),1.1,4,minSize=(60,60))
        if len(r): q=max(r,key=lambda r:r[2]); cx=q[0]+q[2]/2
    cw=int(h*1080/1200); x0=int(np.clip(cx-cw/2,0,w-cw)); a=cv2.resize(im[:,x0:x0+cw],(1080,1200),interpolation=cv2.INTER_LANCZOS4)
    g=S[k].get('gamma',1)
    if g!=1 : a=cv2.LUT(a,np.uint8([255*(i/255)**(1/g) for i in range(256)]))
    can=np.full((1920,1080,3),(12,11,11),np.float32); m=np.clip((1180-np.arange(1200))/380,0,1)[:,None,None]
    can[:1200]=a*m+can[:1200]*(1-m)
    return finish(can,tag,L)
def finish(can,tag,L):
    p=Image.fromarray(cv2.cvtColor(can.astype(np.uint8),cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(p)
    ft=ImageFont.truetype(F,34); tw=d.textlength(tag,ft); d.rounded_rectangle((56,1090,56+tw+52,1156),33,fill=Y); d.text((82,1123),tag,(15,15,15),ft,anchor='lm')
    sz=128
    while max(ImageFont.truetype(F,sz).getlength(l.replace('*','')) for l in L)>960: sz-=2
    ft=ImageFont.truetype(F,sz); yy=1190
    for l in L:
        xx=56;hl=False
        for w_ in l.split(' '):
            on=w_.startswith('*') or hl; hl=on
            d.text((xx,yy),w_.lstrip('*'),Y if on else (255,255,255),ft); xx+=d.textlength(w_.lstrip('*')+' ',ft)
        yy+=int(sz*1.06)
    d.rounded_rectangle((56,yy+36,176,yy+48),6,fill=Y); d.text((56,yy+74),'@monsieuronizuka',(150,150,150),ImageFont.truetype(G,36))
    return cv2.cvtColor(np.array(p),cv2.COLOR_RGB2BGR)
import glob,os
CAS=next(iter(glob.glob('/usr/**/haarcascade_frontalface_default.xml',recursive=True)),None)
if __name__=='__main__':
    cs=[cv2.resize(cover(k),(405,720),interpolation=cv2.INTER_AREA) for k in COV]; cv2.imwrite('/tmp/cov.png',np.hstack(cs)); print(CAS)
