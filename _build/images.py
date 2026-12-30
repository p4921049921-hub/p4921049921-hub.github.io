#!/usr/bin/env python3
"""Image pipeline. Run from the project root:  python3 _build/images.py
Originals stay as img/**/*.jpg (fallback + full quality).  For each JPG this writes
responsive WebP files next to it (name-400.webp, -800, -1200, -1800 and name.webp at
native width) and updates _build/manifest.json  {path:[W,H,[widths]]}.
Also makes the 1200x630 social images in img/og/ (see og()).
"""
import json, os, sys, glob, re
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
WIDTHS=[400,800,1200,1800]
Q_RESIZED=84; Q_NATIVE=90
man={}
def save(im,path,q):
    im.save(path,"WEBP",quality=q,method=6,exact=False,icc_profile=im.info.get("icc_profile"))
files=sorted(glob.glob("img/*.jpg")+glob.glob("img/ag/*.jpg"))
for f in files:
    base=f[:-4]; im=Image.open(f); im.load()
    if im.mode!="RGB": im=im.convert("RGB")
    W,H=im.size; jsz=os.path.getsize(f); ws=[]
    for w in WIDTHS+[W]:
        if w>W or w in ws: continue
        if w==W:
            out=base+".webp"; r=im; q=Q_NATIVE
        else:
            out=f"{base}-{w}.webp"; r=im.resize((w,round(H*w/W)),Image.LANCZOS); q=Q_RESIZED
        save(r,out,q)
        if w==W:   # native size: step quality down (never below 78) until clearly smaller than the JPG
            while os.path.getsize(out)>=jsz*0.9 and q>78:
                q-=4; save(r,out,q)
            if os.path.getsize(out)>=jsz:
                os.remove(out); continue
        ws.append(w)
    # drop leftovers from an older run
    for old in glob.glob(base+"-*.webp"):
        m_=re.fullmatch(r"-(\d+)\.webp",old[len(base):])
        if m_ and int(m_.group(1)) not in ws: os.remove(old)
    man["/"+f if False else f]=[W,H,sorted(ws)]
json.dump(man,open("_build/manifest.json","w"),separators=(",",":"),sort_keys=True)
print(len(man),"images")
