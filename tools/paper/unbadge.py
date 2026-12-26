#!/usr/bin/env python3
"""Petty Spiteful mockups without the Rude Gifts badge (Will, 26 Dec 2026: "take the rude-gifts off").
Usage: python3 tools/paper/unbadge.py ASIN...  reads the img/ mockup from designs.json, covers the round badge
(bottom-left, x 17-190, y 603-776 of 800) with a mirrored patch of the concrete from the bottom-right, writes ps-mock/<ASIN>.jpg."""
import sys, os, json
from PIL import Image, ImageFilter, ImageDraw
R=os.path.dirname(os.path.abspath(__file__))+'/../../'
D={d['us']:d for d in json.load(open(R+'designs.json'))}
for a in sys.argv[1:]:
    im=Image.open(R+D[a]['i']).convert('RGB'); W,H=im.size; k=W/800
    S=round(220*k); y0=round(580*k)
    patch=im.crop((W-S,y0,W,y0+S)).transpose(Image.FLIP_LEFT_RIGHT)
    m=Image.new('L',(S,S),0); ImageDraw.Draw(m).rectangle((0,0,S-round(14*k),S-round(6*k)),fill=255); m=m.filter(ImageFilter.GaussianBlur(5))
    im.paste(patch,(0,y0),m); im.save(R+f'ps-mock/{a}.jpg',quality=90); print(a)
