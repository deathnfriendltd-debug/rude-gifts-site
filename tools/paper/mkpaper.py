#!/usr/bin/env python3
"""Petty Spiteful social images (Will, 24 Dec 2026): the design art on one of 12 paper textures.
Usage: python3 tools/paper/mkpaper.py ASIN [ASIN...]   (reads art/<ASIN>.jpg, writes ps-social/<ASIN>.jpg, 1080x1350)
White-background art is multiplied onto the paper (ink on paper); dark-background art is keyed out first."""
import sys, os, hashlib
import numpy as np
from PIL import Image, ImageFilter
R=os.path.dirname(os.path.abspath(__file__))+'/../../'
W,H=1080,1350
def paper(asin,W=W,H=H):
    n=int(hashlib.md5(asin.encode()).hexdigest(),16)%12+1
    p=Image.open(R+f'tools/paper/paper_{n:02d}.jpg').convert('RGB')
    s=max(W/p.width,H/p.height); p=p.resize((round(p.width*s)+1,round(p.height*s)+1),Image.LANCZOS)
    return p.crop(((p.width-W)//2,(p.height-H)//2,(p.width-W)//2+W,(p.height-H)//2+H)), n
def make(asin,W=W,H=H,dest=None,maxw=900,maxh=1150):
    art=Image.open(R+f'art/{asin}.jpg').convert('RGB')
    a=np.asarray(art).astype(np.float32)
    bg=a[:8,:8].reshape(-1,3).mean(0)
    # crop to the art (pixels clearly different from the background)
    d=np.abs(a-bg).max(2); ys,xs=np.where(d>30)
    a=a[ys.min():ys.max()+1, xs.min():xs.max()+1]; d=d[ys.min():ys.max()+1, xs.min():xs.max()+1]
    h,w=a.shape[:2]; s=min(maxw/w,maxh/h)
    art=Image.fromarray(a.astype(np.uint8)).resize((round(w*s),round(h*s)),Image.LANCZOS)
    dm=Image.fromarray(np.clip(d*4,0,255).astype(np.uint8)).resize(art.size,Image.LANCZOS)
    pap,n=paper(asin,W,H); out=np.asarray(pap).astype(np.float32)
    ox,oy=(W-art.width)//2,(H-art.height)//2-20
    A=np.asarray(art).astype(np.float32); region=out[oy:oy+art.height, ox:ox+art.width]
    if bg.mean()>200:   # white background: multiply = ink printed on the paper
        region[:]=region*A/255.0
    else:               # dark background: key it out, then lay the art on
        m=(np.asarray(dm).astype(np.float32)/255.0)[...,None]
        region[:]=region*(1-m)+ (region*A/255.0*0.25 + A*0.75)*m
    Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(dest or R+f'ps-social/{asin}.jpg',quality=88)
    return n
if __name__=='__main__':
    for x in sys.argv[1:]: print(x,'paper',make(x))
