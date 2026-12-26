import os
import json,sys,re,textwrap
from PIL import Image,ImageDraw,ImageFont,ImageStat
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))+'/'
import os
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'anton-latin-400-normal.woff2')
PINK=(249,0,156)
W,H=1000,1500
def wrap(draw,words,f,maxw):
    lines=[];cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if draw.textlength(t,font=f)<=maxw or not cur: cur=t
        else: lines.append(cur);cur=w
    lines.append(cur);return lines
def fit(draw,text,maxw,maxh,start=170):
    s=start;words=text.split()
    while s>40:
        f=ImageFont.truetype(F,s);lines=wrap(draw,words,f,maxw)
        if max(draw.textlength(l,font=f) for l in lines)<=maxw and len(lines)*s*1.08<=maxh: return f,lines,s
        s-=4
    return f,lines,s
def head(d,img,text,top,maxh,col):
    f,lines,s=fit(d,text.upper(),W-110,maxh)
    y=top+(maxh-len(lines)*s*1.08)/2
    for l in lines:
        d.text(((W-d.textlength(l,font=f))/2,y),l,font=f,fill=col); y+=s*1.08
def foot(d,bg):
    d.rectangle([0,H-130,W,H],fill=PINK)
    f=ImageFont.truetype(F,52)
    t="SHOP IT ON AMAZON  ·  "+os.environ.get("PIN_DOMAIN","rude-gifts.com").upper()
    d.text(((W-d.textlength(t,font=f))/2,H-102),t,font=f,fill=(255,255,255))
def pinA(dz,out):
    im=Image.new('RGB',(W,H),(255,245,220)); d=ImageDraw.Draw(im)
    head(d,im,dz['t'],40,330,(17,17,17))
    m=Image.open(R+dz['i']).convert('RGB'); m=m.resize((960,int(m.height*960/m.width)))
    y=390; m=m.crop((0,0,960,min(m.height,H-130-y-20)))
    im.paste(m,(20,y)); foot(d,None); im.save(out,quality=88)
def pinB(dz,out):
    a=Image.open(R+'art/'+dz['us']+'.jpg').convert('RGB')
    bg=a.getpixel((5,5)); dark=sum(bg)<380
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
    head(d,im,dz['t'],40,330,(255,255,255) if dark else (17,17,17))
    a=a.resize((1000,1000)); im.paste(a,(0,370)); foot(d,bg); im.save(out,quality=88)
if __name__=='__main__':
    D={d['us']:d for d in json.load(open(R+'designs.json'))}
    for us in sys.argv[1:]:
        pinA(D[us],f'{us}-a.jpg'); pinB(D[us],f'{us}-b.jpg')
