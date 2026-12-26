import json,random,math,re
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from mkpin import R,W,H,PINK,fit,wrap,F
import os
KA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'kalam-latin-700-normal.woff2')
HOOK={
 'rude':["Perfect For Your Rudest Friend","Gift For Someone With No Filter","For People Who Say It Out Loud","Rude But Honest","Not For The Easily Offended","The Gift They Deserve"],
 'feral':["Wild Vibes Only","Feral And Proud","For Your Trash Panda Bestie","Unhinged Energy","Gift For The Feral One","Chaos Creature Approved"],
 'absurd':["Weird Humor Lovers Only","For Your Weirdest Friend","Chaotic Gift Idea","Makes Zero Sense, Love It","Gift For Meme Lovers","Absurdly Perfect Gift"],
 'puns':["Perfect For Pun Lovers","Dad Joke Approved","Gift For The Punny One","Groan-Worthy Gift Idea","For Your Favourite Dad","Pun Intended"],
 'sarcastic':["Perfect For Dry Humor Lovers","Sarcasm Fluent","Gift For The Sarcastic One","For Introverts Everywhere","Mildly Annoyed Energy","Said With An Eye Roll"],
}
def brush(d,box,col,rnd):
    x0,y0,x1,y1=box
    y=y0
    while y<y1:
        w=rnd.randint(10,22)
        l=x0+rnd.randint(-25,25)+ (rnd.randint(0,60) if rnd.random()<0.2 else 0)
        r=x1+rnd.randint(-25,25)- (rnd.randint(0,60) if rnd.random()<0.2 else 0)
        d.line([(l,y),(r,y+rnd.randint(-3,3))],fill=col,width=w)
        if rnd.random()<0.5: d.ellipse([r-w/2,y-w/2,r+w/2,y+w/2],fill=col)
        y+=w*0.55
    for i in range(14):
        x=rnd.choice([x0-30,x1+30])+rnd.randint(-15,15); yy=rnd.randint(int(y0),int(y1))
        d.line([(x,yy),(x+rnd.choice([-1,1])*rnd.randint(15,40),yy+rnd.randint(-4,4))],fill=col,width=rnd.randint(4,9))
def blob(im,rnd,dark):
    lay=Image.new('L',im.size,0); d=ImageDraw.Draw(lay)
    left=rnd.random()<0.5
    pts=[]
    for k in range(0,41):
        t=k/40; x=t*W
        y=H-60-260*(1-t if left else t)**1.6+18*math.sin(t*9)
        pts.append((x,y))
    pts+= [(W,H),(0,H)]
    d.polygon(pts,fill=255); lay=lay.filter(ImageFilter.GaussianBlur(3))
    im.paste(Image.new('RGB',im.size,PINK),(0,0),lay)
def ticks(d,rnd,boxes):
    for (cx,cy,dirn) in boxes:
        for k in range(3):
            ang=math.radians(dirn-40+k*40+rnd.randint(-8,8)); r1,r2=18,52
            d.line([(cx+r1*math.cos(ang),cy+r1*math.sin(ang)),(cx+r2*math.cos(ang),cy+r2*math.sin(ang))],fill=PINK,width=10)
def pinC(dz,out,mode,seed):
    rnd=random.Random(seed)
    if mode=='art':
        a=Image.open(R+'art/'+dz['us']+'.jpg').convert('RGB'); bg=a.getpixel((5,5))
    else:
        a=Image.open(R+dz['i']).convert('RGB'); bg=(255,255,255)
    dark=sum(bg)<380
    im=Image.new('RGB',(W,H),bg)
    blob(im,rnd,dark)
    if mode=='art':
        a=a.resize((920,920)); im.paste(a,((W-920)//2,450))
    else:
        a=a.resize((900,900)); m=Image.new('L',a.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,900,900],44,fill=255)
        sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).rounded_rectangle([58,478,958,1378],44,fill=90); sh=sh.filter(ImageFilter.GaussianBlur(14))
        im.paste((0,0,0),(0,0),sh); im.paste(a,(50,465),m)
    hook=rnd.choice(HOOK.get(dz['c'],HOOK['rude']))
    d=ImageDraw.Draw(im); words=hook.split(); s=120
    while True:
        f=ImageFont.truetype(KA,s); lines=wrap(d,words,f,700)
        if max(d.textlength(l,font=f) for l in lines)<=700 and len(lines)<=3: break
        s-=6
    n=len(lines); mw=700
    while mw>300 and len(wrap(d,words,f,mw-10))==n: mw-=10
    lines=wrap(d,words,f,mw)
    tw=max(d.textlength(l,font=f) for l in lines); lh=s*1.02; th=len(lines)*lh
    ban=Image.new('RGBA',(W,500),(0,0,0,0)); bd=ImageDraw.Draw(ban)
    bx0=(W-tw)/2-70; bx1=(W+tw)/2+70; by0=40; by1=by0+th+70
    brush(bd,(bx0,by0,bx1,by1),PINK+(255,),rnd)
    y=by0+28
    for l in lines:
        bb=bd.textbbox((0,0),l,font=f); bd.text(((W-(bb[2]-bb[0]))/2-bb[0],y-bb[1]+s*0.05),l,font=f,fill='white'); y+=lh
    uw=tw*0.55; uy=by1-22
    bd.line([(W/2-uw/2,uy+4),(W/2+uw/2,uy-6)],fill='white',width=8)
    ban=ban.rotate(rnd.uniform(-4,4),resample=Image.BICUBIC,center=(W/2,(by0+by1)/2))
    im.paste(ban,(0,10),ban)
    d=ImageDraw.Draw(im); ticks(d,rnd,[(bx0-20,by1+40,135),(bx1+20,by0+20,-45)])
    fs=ImageFont.truetype(F,38); t=os.environ.get('PIN_DOMAIN','rude-gifts.com')
    d.text(((W-d.textlength(t,font=fs))/2,H-62),t,font=fs,fill='white')
    im.save(out,quality=88)
def pinD(dz,out,mode):  # no text
    if mode=='art':
        a=Image.open(R+'art/'+dz['us']+'.jpg').convert('RGB'); bg=a.getpixel((5,5))
        im=Image.new('RGB',(W,H),bg); im.paste(a.resize((1000,1000)),(0,230))
        d=ImageDraw.Draw(im); fs=ImageFont.truetype(F,38); t=os.environ.get('PIN_DOMAIN','rude-gifts.com')
        d.text(((W-d.textlength(t,font=fs))/2,H-80),t,font=fs,fill=PINK)
    else:
        a=Image.open(R+dz['i']).convert('RGB')
        a=a.resize((1000,1000)); top=a.crop((0,0,1000,40)).resize((1,1)).getpixel((0,0)); bot=a.crop((300,960,1000,1000)).resize((1,1)).getpixel((0,0))
        im=Image.new('RGB',(W,H),top); ImageDraw.Draw(im).rectangle([0,750,W,H],fill=bot)
        g=Image.linear_gradient('L').resize((W,1000)); im.paste(Image.new('RGB',(W,1000),bot),(0,250),g)
        im.paste(a,(0,250))
    im.save(out,quality=88)
