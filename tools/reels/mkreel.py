#!/usr/bin/env python3
"""Instagram trial reels (Will, 26 Dec 2026). 1080x1920, 7 s, slow zoom, silent.
  rude  ASIN...  -> Rude Gifts: T-shirt mockup (img/) crossfades into the design on black or white (art/)
  paper ASIN...  -> Petty Spiteful / Ye Olde Frog: the design printed on paper (tools/paper textures)
Writes reels/<ASIN>.mp4 and reels/<ASIN>.jpg (cover)."""
import sys, os, json, subprocess, tempfile
import numpy as np
from PIL import Image, ImageFilter
R=os.path.dirname(os.path.abspath(__file__))+'/../../'
sys.path.insert(0,R+'tools/paper'); import mkpaper
W,H,FPS,SEC=1080,1920,30,7
os.makedirs(R+'reels',exist_ok=True)
def bgcol(im): a=np.asarray(im.convert('RGB'))[:6,:6].reshape(-1,3).mean(0); return tuple(int(x) for x in a)
def onbg(im,size):
    c=Image.new('RGB',(W,H),bgcol(im)); im=im.convert('RGB').resize((size,size),Image.LANCZOS)
    c.paste(im,((W-size)//2,(H-size)//2-40)); return c
def zoom(frame,path,secs,z0,z1):
    # render a slow zoom with ffmpeg on a 2x frame (smooth)
    big=frame.resize((W*2,H*2),Image.LANCZOS); t=tempfile.mktemp(suffix='.png'); big.save(t)
    n=int(secs*FPS)
    vf=(f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-i',t,'-vf',vf,'-frames:v',str(n),
                    '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',path],check=True)
    os.remove(t)
def cover(im):
    # photo mockup: fill 9:16 with a blurred copy, sharp mockup full width in the middle
    im=im.convert('RGB'); s=H/im.height; b=im.resize((round(im.width*s),H),Image.LANCZOS)
    b=b.crop(((b.width-W)//2,0,(b.width-W)//2+W,H)).filter(ImageFilter.GaussianBlur(30))
    b.paste(im.resize((W,W),Image.LANCZOS),(0,(H-W)//2-40)); return b
def rude(asin):
    D={d['us']:d for d in json.load(open(R+'designs.json'))}
    mock=cover(Image.open(R+D[asin]['i'])); art=onbg(Image.open(R+f'art/{asin}.jpg'),1080)
    a=tempfile.mktemp(suffix='.mp4'); b=tempfile.mktemp(suffix='.mp4')
    zoom(mock,a,4,1.0,1.06); zoom(art,b,4,1.0,1.06)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',a,'-i',b,'-filter_complex',
        'xfade=transition=fade:duration=1:offset=3,format=yuv420p','-c:v','libx264','-preset','veryfast',
        '-crf','20','-movflags','+faststart',R+f'reels/{asin}.mp4'],check=True)
    mock.save(R+f'reels/{asin}.jpg',quality=88); os.remove(a); os.remove(b)
def paper(asin):
    t=tempfile.mktemp(suffix='.jpg'); mkpaper.make(asin,W,H,dest=t,maxw=920,maxh=1300)
    f=Image.open(t); zoom(f,R+f'reels/{asin}.mp4',SEC,1.0,1.08); f.save(R+f'reels/{asin}.jpg',quality=88); os.remove(t)
if __name__=='__main__':
    fn={'rude':rude,'paper':paper}[sys.argv[1]]
    for x in sys.argv[2:]: fn(x); print(x,'ok')
