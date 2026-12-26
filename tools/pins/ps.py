#!/usr/bin/env python3
"""Petty Spiteful pins (26 Dec 2026): no Rude Gifts anywhere. Usage: python3 tools/pins/ps.py ASIN...
Writes ps-pins/<slug>-1.jpg (name pin), -2.jpg (BlogToPin look), -3.jpg (paper image, no text).
Uses ps-mock/<ASIN>.jpg (make with tools/paper/unbadge.py) and ps-social/<ASIN>.jpg (tools/paper/mkpaper.py)."""
import os, sys, json, re, shutil
os.environ['PIN_DOMAIN']='pettyspiteful.com'
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mkpin import pinA,pinB,R
from style import pinC
def slug(s):
    s=s.lower().replace("&","and").replace("*","u").replace("'","")
    return re.sub(r"[^a-z0-9]+","-",s).strip("-")[:70]
D={d['us']:d for d in json.load(open(R+'designs.json'))}
for i,a in enumerate(sys.argv[1:]):
    d=dict(D[a]); d['i']=f'ps-mock/{a}.jpg'; s=slug(d['t']); m=i%2==0
    (pinA if m else pinB)(d,R+f'ps-pins/{s}-1.jpg')
    pinC(d,R+f'ps-pins/{s}-2.jpg','art' if m else 'mock',i+7)
    shutil.copy(R+f'ps-social/{a}.jpg',R+f'ps-pins/{s}-3.jpg')
    print(s)
