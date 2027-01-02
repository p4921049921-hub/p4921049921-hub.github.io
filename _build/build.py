#!/usr/bin/env python3
"""Static site build for https://chichenhuang.com (GitHub Pages).

Run from anywhere:   python3 _build/build.py
Needs: Python 3, Pillow, Playwright (Chromium).  See WEBSITE_GUIDELINES.md.

What it does
 1. (optional) python3 _build/images.py  -> WebP sizes + _build/manifest.json   (run separately when images change)
 2. assets/app.js  = manifest + data.js + app.js
 3. renders every route in headless Chromium (app.js builds the HTML), and saves real static pages:
      /  /works/  /works/<slug>/  /about/  /writing/  /writing/<slug>/  /404.html
    each with its own <title>, description, canonical, Open Graph / Twitter tags and JSON-LD
 4. img/og/<slug>.jpg (1200x630 social images), sitemap.xml, robots.txt, CNAME, .nojekyll
"""
import os, re, json, sys, html, hashlib, threading, datetime, http.server, socketserver, functools
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B=os.path.join(ROOT,"_build")
os.chdir(ROOT)
SITE="https://chichenhuang.com"
NAME="Chi-Chen Huang 黃琦蓁"
EMAIL="hello@chichenhuang.com"
THREADS="https://www.threads.com/@t.n_tttttt"
TODAY=datetime.date.today().isoformat()
FONTS="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@700&family=Newsreader:opsz,wght@6..72,300;6..72,400;6..72,500&family=Noto+Sans:wght@300;400;500&family=Noto+Sans+TC:wght@300&family=Noto+Serif+TC:wght@400;500&display=swap"
# FROZEN: numbers used by the very first single-page preview (#work-N) -> slug. Only for old-link redirects.
LEGACY=["double-happiness","forest-at-play","good-things","coexistence","learning-to-write","sketchbook","the-book-of-earth","animal-guide"]

def rd(p): return open(p,encoding="utf-8").read()
def wr(p,s):
    os.makedirs(os.path.dirname(p) or ".",exist_ok=True)
    open(p,"w",encoding="utf-8").write(s)

# ---------- 2. bundle ----------
man=rd(f"{B}/manifest.json")
bundle=f"const IM={man};\n"+rd(f"{B}/data.js")+"\n"+rd(f"{B}/app.js")
wr("assets/app.js",bundle)
V=hashlib.md5(bundle.encode()).hexdigest()[:8]
IM=json.loads(man)
CSS=rd(f"{B}/site.css").strip()

# ---------- 3. render ----------
from playwright.sync_api import sync_playwright
DEV=f"""<!DOCTYPE html><html><head><meta charset="utf-8"></head><body><main id="main"></main><script src="/assets/app.js"></script></body></html>"""
wr("__dev.html",DEV)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(("127.0.0.1",0),functools.partial(Q,directory=ROOT))
PORT=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
def render(pw_page,r,slug=None):
    q=f"?r={r}"+(f"&slug={slug}" if slug else "")
    pw_page.goto(f"http://127.0.0.1:{PORT}/__dev.html{q}",wait_until="load")
    return pw_page.evaluate("document.getElementById('main').innerHTML")

LICENSING_MAIN=(
 '<article class="about" lang="en"><h1>Image Licensing</h1>'
 '<p>All images on this website, including photographs of artworks, installation views and documentation, are © Chi-Chen Huang. All rights reserved, unless a different credit or rights holder is stated in the caption or on the page.</p>'
 '<p>Artworks, exhibitions and texts by other artists that appear in the Writing section remain the property of those artists and their institutions. Photographs credited to others remain the property of their photographers.</p>'
 '<p>No image may be copied, reproduced, published, modified or used commercially without prior written permission.</p>'
 '<p>To request a license for editorial, exhibition, publication or other use, please write to <a href="mailto:hello@chichenhuang.com">hello@chichenhuang.com</a> (see the contact details on the <a href="/about/">About</a> page).</p></article>')
pages={}   # url -> dict(route, slug, main)
with sync_playwright() as p:
    br=p.chromium.launch(); pg=br.new_page()
    pg.add_init_script("window.__PRERENDER=1")
    pg.goto(f"http://127.0.0.1:{PORT}/__dev.html?r=home",wait_until="load")
    D=pg.evaluate("({works:works,about:about,texts:texts,zhOf:zhOf,series:seriesList2,seriesOf:works.map(seriesOf),writingYears:writingYears})")
    works,texts,zhOf=D["works"],D["texts"],D["zhOf"]
    sername={s["id"]:s["label"] for s in D["series"]}
    routes=[("/","home",None),("/works/","works",None),("/about/","about",None),("/writing/","writing",None)]
    routes+=[(f"/works/{w['slug']}/","work",w["slug"]) for w in works]
    routes+=[(f"/writing/{t['slug']}/","text",t["slug"]) for t in texts]
    for url,r,slug in routes:
        pages[url]=dict(route=r,slug=slug,main=render(pg,r,slug))
    pages["/404.html"]=dict(route="404",slug=None,main=render(pg,"404"))
    pages["/licensing/"]=dict(route="licensing",slug=None,main=LICENSING_MAIN)
    br.close()
srv.shutdown(); os.remove("__dev.html")
os.makedirs("img/og",exist_ok=True)

# ---------- helpers ----------
def strip(s): return html.unescape(re.sub(r"<[^>]+>","",s)).strip()
def trim(s,n):
    s=re.sub(r"\s+"," ",s).strip()
    if len(s)<=n: return s
    c=s[:n-1]; c=c[:c.rfind(" ")] if " " in c else c
    return c.rstrip(" ,;:.")+"…"
def esc(s): return html.escape(s,quote=True)
def absimg(src): return f"{SITE}/{src}"
LICENSE_URL=f"{SITE}/licensing/"          # rights statement page (built below)
ACQUIRE_URL=f"{SITE}/about/"              # About page: contact hello@chichenhuang.com
OWN_NOTICE="© Chi-Chen Huang. All rights reserved."
CREATOR={"@type":"Person","@id":f"{SITE}/#artist","name":"Chi-Chen Huang","alternateName":["黃琦蓁","Chi Chen Huang"],"url":SITE+"/"}
def altfor(w,d=None):
    """Same string as altOf() in app.js (keep in sync; verified against the built HTML at the end of the build)."""
    zh=zhOf.get(w["title"])
    return f"{w['title']}{' '+zh if zh else ''}{' ('+w['info']+')' if w.get('info') else ''} by Chi-Chen Huang (黃琦蓁)"+(f" — {d}" if d else "")
def thumb400(src):
    base=src[:-4]; return f"{SITE}/{base}-400.webp" if os.path.exists(f"{base}-400.webp") else absimg(src)
def imgobj(src,cap=None,notice=None,about=None):
    """ImageObject with rights data. Default = Chi-Chen Huang's own image. For images that show other
    artists' work or third-party photos pass an explicit `notice` (see data.js figure.copyright)."""
    W,H,_=IM[src]
    o={"@type":"ImageObject","@id":absimg(src)+"#image","url":absimg(src),"contentUrl":absimg(src),"encodingFormat":"image/jpeg","width":W,"height":H,"thumbnailUrl":thumb400(src)}
    if cap: o["caption"]=cap; o["name"]=cap; o["description"]=cap
    if about: o["about"]={"@id":about}; o["isPartOf"]={"@id":about}
    o["copyrightNotice"]=notice or OWN_NOTICE
    if not notice: o["copyrightHolder"]=dict(CREATOR); o["creator"]=dict(CREATOR); o["creditText"]="Chi-Chen Huang"
    o["license"]=LICENSE_URL
    o["acquireLicensePage"]=ACQUIRE_URL
    return o
def workimgs(w):
    L=[]
    for s in ([w["cover"]] if w.get("cover") else [])+w["imgs"]+([w["photo"]] if w.get("photo") else []):
        if s not in L: L.append(s)
    return L
PERSON={"@type":"Person","@id":f"{SITE}/#artist","name":"Chi-Chen Huang","alternateName":["黃琦蓁","Chi Chen Huang","Chichen Huang","Huang Chi-Chen"],
 "givenName":"Chi-Chen","familyName":"Huang","jobTitle":"Visual artist","url":SITE+"/",
 "description":"Chi-Chen Huang (黃琦蓁, b. 1996, Taiwan) is a visual artist whose practice moves between fiber, image-making, objects, installation, and books.",
 "birthDate":"1996","nationality":{"@type":"Country","name":"Taiwan"},
 "knowsAbout":["Contemporary art","Fiber art","Installation art","Artists' books","Drawing","Sewing"],
 "email":EMAIL,"sameAs":[THREADS],"mainEntityOfPage":f"{SITE}/about/",
 "alumniOf":[{"@type":"CollegeOrUniversity","name":"Taipei National University of the Arts","alternateName":"國立臺北藝術大學"},{"@type":"CollegeOrUniversity","name":"National Taiwan University of Arts","alternateName":"國立臺灣藝術大學"}],
 "workLocation":{"@type":"Place","name":"Taipei, Taiwan"}}
PREF={"@id":f"{SITE}/#artist"}
def crumbs(items):
    return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":SITE+u} for i,(n,u) in enumerate(items)]}
def size_dim(sz):
    m=re.fullmatch(r"([\d.]+) × ([\d.]+) cm",sz or "")
    if not m: return {}
    q=lambda v:{"@type":"QuantitativeValue","value":float(v) if "." in v else int(v),"unitCode":"CMT","unitText":"cm"}
    return {"width":q(m.group(1)),"height":q(m.group(2))}   # width x height as written (W × H)

def og_image(key,src,bg_from=None):
    """1200x630: the whole image (never cropped) centred on its own average colour."""
    out=f"img/og/{key}.jpg"
    im=Image.open(src).convert("RGB")
    avg=im.resize((1,1),Image.LANCZOS).getpixel((0,0))
    bg=Image.new("RGB",(1200,630),avg)
    s=min(1200/im.width,630/im.height); nw,nh=round(im.width*s),round(im.height*s)
    r=im.resize((nw,nh),Image.LANCZOS); bg.paste(r,((1200-nw)//2,(630-nh)//2))
    bg.save(out,"JPEG",quality=88,optimize=True,progressive=True)
    return f"{SITE}/{out}"

meta={}   # url -> dict(title, desc, og, ogalt, jsonld[], robots, canon, type)
home_desc="Portfolio of Chi-Chen Huang 黃琦蓁, a Taiwanese visual artist (b. 1996) working across fiber, image-making, objects, installation and books."
meta["/"]=dict(title=NAME,desc=home_desc,og=og_image("home","img/home.jpg"),ogalt="A person with a backpack walking at night toward a lit stone building",
 ld=[{"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":f"{SITE}/#website","url":SITE+"/","name":NAME,"alternateName":["Chi-Chen Huang","黃琦蓁"],"inLanguage":["en","zh-Hant"],"publisher":PREF,"author":PREF},PERSON]}])
works_list=[{"@type":"ListItem","position":i+1,"url":f"{SITE}/works/{w['slug']}/","name":w["title"]+(f" {zhOf[w['title']]}" if w["title"] in zhOf else ""),"image":absimg(w.get("cover") or w["imgs"][0])} for i,w in enumerate(works)]
meta["/works/"]=dict(title=f"Works — {NAME}",desc="Selected works by Chi-Chen Huang 黃琦蓁: installations, textile and fiber works, photographs, drawings and artist's books, 2024–2026.",
 og=meta["/"]["og"],ogalt=meta["/"]["ogalt"],
 ld=[{"@context":"https://schema.org","@graph":[{"@type":"CollectionPage","@id":f"{SITE}/works/#page","url":f"{SITE}/works/","name":f"Works — {NAME}","isPartOf":{"@id":f"{SITE}/#website"},"about":PREF,"mainEntity":{"@type":"ItemList","itemListElement":works_list}},crumbs([("Home","/"),("Works","/works/")])]}])
about_desc=trim(" ".join(D["about"][:2]),160)
meta["/about/"]=dict(title=f"About — {NAME}",desc=about_desc,og=meta["/"]["og"],ogalt=meta["/"]["ogalt"],
 ld=[{"@context":"https://schema.org","@graph":[{"@type":"ProfilePage","@id":f"{SITE}/about/#page","url":f"{SITE}/about/","name":f"About — {NAME}","isPartOf":{"@id":f"{SITE}/#website"},"mainEntity":PERSON},crumbs([("Home","/"),("About","/about/")])]}])
meta["/writing/"]=dict(title=f"Writing — {NAME}",desc=f"Writing by {NAME}.",og=meta["/"]["og"],ogalt=meta["/"]["ogalt"],ld=[],robots="noindex,follow" if not texts else None)
meta["/licensing/"]=dict(title=f"Image Licensing — {NAME}",desc="Copyright and licensing information for images on chichenhuang.com. All rights reserved; license requests: hello@chichenhuang.com.",og=meta["/"]["og"],ogalt=meta["/"]["ogalt"],
 ld=[{"@context":"https://schema.org","@graph":[{"@type":"WebPage","@id":f"{SITE}/licensing/#page","url":f"{SITE}/licensing/","name":"Image Licensing","isPartOf":{"@id":f"{SITE}/#website"},"about":PREF},crumbs([("Home","/"),("Image Licensing","/licensing/")])]}])
meta["/404.html"]=dict(title=f"Page not found — {NAME}",desc="",og=meta["/"]["og"],ogalt=meta["/"]["ogalt"],ld=[],robots="noindex,follow",nocanon=True)
def workalt(w,s):
    """alt/caption string of image s of work w (matches app.js: cover, descs[k], photo)."""
    if s==w.get("cover") and s not in w["imgs"]: return altfor(w,w.get("cdesc"))
    if s==w.get("photo") and s not in w["imgs"]: return altfor(w,w.get("pdesc"))
    k=w["imgs"].index(s); ds=w.get("descs") or []
    if s==w.get("cover") and w.get("cdesc"): return altfor(w,w["cdesc"])
    return altfor(w,ds[k] if k<len(ds) else None)
for i,w in enumerate(works):
    url=f"/works/{w['slug']}/";zh=zhOf.get(w["title"])
    full=w["title"]+(f" {zh}" if zh else "")
    title=f"{full}{' ('+w['info']+')' if w.get('info') else ''} — {NAME}"
    lead=f"{w['title']}"+(f"《{zh}》" if zh else "")+(f", {w['info']}" if w.get("info") else "")+". "
    desc=trim(lead+(w["med"]+". " if w.get("med") else "")+w["en"][0],160) if w.get("en") else trim(lead,160)
    cap=f"{full}, {w.get('info','')}, by Chi-Chen Huang 黃琦蓁".replace(", ,",",")
    ogsrc=w.get("cover") or w["imgs"][0]
    og=og_image(w["slug"],ogsrc)
    art={"@type":"VisualArtwork","@id":f"{SITE}{url}#artwork","url":SITE+url,"name":w["title"],"creator":dict(CREATOR),
         "inLanguage":"en","image":[imgobj(s,workalt(w,s),None,f"{SITE}{url}#artwork") for s in workimgs(w)],"thumbnailUrl":thumb400(ogsrc),"isPartOf":{"@id":f"{SITE}/works/#page"},
         "mainEntityOfPage":SITE+url}
    if zh: art["alternateName"]=[zh,full]
    if w.get("info"): art["dateCreated"]=w.get("created") or w["info"]
    art["copyrightNotice"]=OWN_NOTICE; art["copyrightHolder"]=dict(CREATOR)
    art["keywords"]=[x for x in [w["title"],zh,"Chi-Chen Huang","黃琦蓁","Chi Chen Huang","contemporary art","artwork",w.get("med")] if x]
    art["license"]=LICENSE_URL; art["acquireLicensePage"]=ACQUIRE_URL
    if w.get("med"): art["artMedium"]=w["med"]; art["artform"]="Artwork"
    art.update(size_dim(w.get("size")))
    if w.get("size"): art["size"]=w["size"]
    art["description"]=trim(" ".join(w.get("en",[])),700)
    ser=sername.get(D["seriesOf"][i])
    if ser: art["isPartOf"]={"@type":"CreativeWorkSeries","name":ser}
    meta[url]=dict(title=title,desc=desc,og=og,ogalt=cap,
      ld=[{"@context":"https://schema.org","@graph":[art,crumbs([("Home","/"),("Works","/works/"),(full,url)])]}])
for t in texts:
    url=f"/writing/{t['slug']}/"
    ttl=strip(t["title"]); body=strip(" ".join(t["body"]))
    fs=t.get("figures",[]); f=fs[0] if fs else None
    og=og_image("text-"+t["slug"],f["img"]) if f else meta["/"]["og"]
    ogalt=f["alt"] if f else meta["/"]["ogalt"]
    desc=trim(t.get("summary") or body,160)
    art={"@type":"Article","@id":f"{SITE}{url}#article","headline":ttl,"name":ttl,"description":desc,"url":SITE+url,"mainEntityOfPage":SITE+url,
         "author":dict(CREATOR),"publisher":PREF,"inLanguage":t.get("lang","en"),"isPartOf":{"@id":f"{SITE}/#website"},
         "datePublished":t.get("iso") or t.get("year"),"dateModified":t.get("iso") or t.get("year"),"articleSection":"Writing","wordCount":len(re.sub(r"\s","",body))}
    ios=[]
    for g in fs:
        io=imgobj(g["img"],g["alt"],g.get("copyright")); io["creditText"]=g.get("credit","").replace("攝影：","")
        if g.get("credit"): io["creator"]={"@type":"Person","name":g["credit"].replace("攝影：","")}
        ios.append(io)
    if ios: art["image"]=ios
    meta[url]=dict(title=f"{ttl} — {NAME}",desc=desc,og=og,ogalt=ogalt,
      ld=[{"@context":"https://schema.org","@graph":[art,crumbs([("Home","/"),("Writing","/writing/"),(ttl,url)])]}])
if texts:
    meta["/writing/"]["desc"]=f"Writing by {NAME}: "+"、".join(strip(t["title"]) for t in texts)
    meta["/writing/"]["desc"]=trim(meta["/writing/"]["desc"],160)

# ---------- page shell ----------
ICON_MAIL_DARK='<a href="mailto:%s" aria-label="Email"><svg viewBox="0 0 24 24" width="24" height="24"><rect x="3" y="5.5" width="18" height="13" rx="1" fill="currentColor"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5" fill="none" stroke="#fff" stroke-width="1.2"/></svg></a>'%EMAIL
ICON_THR_DARK='<a href="%s" target="_blank" rel="noopener" aria-label="Threads"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="3.6"/><path d="M15.6 8.6v5.1a2.6 2.6 0 0 0 5.2 0V12a8.8 8.8 0 1 0-3.4 6.9"/></svg></a>'%THREADS
FOOT_ABOUT=f'<footer id="fabout">{ICON_MAIL_DARK}{ICON_THR_DARK}</footer>'
FOOT_HOME=('<footer class="light"><a href="mailto:%s" aria-label="Email"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="0.8" stroke-linecap="round" stroke-linejoin="round"><rect pathLength="1" x="3" y="5.5" width="18" height="13" rx="1.5"/><path pathLength="1" d="M3.5 6.5l8.5 6.5 8.5-6.5"/></svg></a>'
 '<a href="%s" target="_blank" rel="noopener" aria-label="Threads"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="0.85" stroke-linecap="round"><circle pathLength="1" cx="12" cy="12" r="3.6"/><path pathLength="1" d="M15.6 8.6v5.1a2.6 2.6 0 0 0 5.2 0V12a8.8 8.8 0 1 0-3.4 6.9"/></svg></a></footer>')%(EMAIL,THREADS)
LEGACY_JS=("(function(){var h=location.hash;if(h.length<2)return;var m=h.slice(1).split('-'),p=m[0],n=m[1],S=%s,t=null;"
 "if(p==='work'&&S[n-1])t='/works/'+S[n-1]+'/';else if(p==='works')t='/works/'+(n?'#'+n:'');"
 "else if(p==='writing'||p==='text')t='/writing/';else if(p==='about')t='/about/';if(t)location.replace(t)})();")%json.dumps(LEGACY)
MAIL_JS=("(function(){var t;function toast(m){var e=document.querySelector('.toast');if(!e){e=document.createElement('div');e.className='toast';e.setAttribute('role','status');document.body.appendChild(e)}e.textContent=m;e.classList.add('on');clearTimeout(t);t=setTimeout(function(){e.classList.remove('on')},2400)}"
 "function copy(a){var s=a.getAttribute('href').slice(7);if(navigator.clipboard&&navigator.clipboard.writeText)return navigator.clipboard.writeText(s).then(function(){toast('Email address copied: '+s)},function(){toast(s)});toast(s)}"
 "document.addEventListener('click',function(e){var a=e.target.closest('a[href^=\"mailto:\"]');if(!a)return;var left=false;function f(){left=true}addEventListener('blur',f,{once:true});document.addEventListener('visibilitychange',f,{once:true});setTimeout(function(){removeEventListener('blur',f);if(!left)copy(a)},900)})})();")
# (if no mail app opens after a mailto click, the address is copied and a small notice is shown)
SECTION={"works":"/works/","work":"/works/","writing":"/writing/","text":"/writing/","about":"/about/"}
sitemap_urls=[]
def build(url,d):
    r,m,mt=d["route"],d["main"],meta[url]
    canon=SITE+(url if url!="/404.html" else "/")
    robots=mt.get("robots") or "index,follow,max-image-preview:large"
    h=[f'<title>{esc(mt["title"])}</title>']
    if mt["desc"]: h.append(f'<meta name="description" content="{esc(mt["desc"])}">')
    h.append('<meta name="author" content="Chi-Chen Huang 黃琦蓁">')
    h.append(f'<meta name="robots" content="{robots}">')
    h.append('<meta name="theme-color" content="#ffffff">')
    h.append(f'<link rel="license" href="{LICENSE_URL}">')
    if not mt.get("nocanon"): h.append(f'<link rel="canonical" href="{canon}">')
    og=mt["og"]
    ty="article" if r=="text" else "website"
    h+= [f'<meta property="og:type" content="{ty}">','<meta property="og:site_name" content="Chi-Chen Huang 黃琦蓁">',
         f'<meta property="og:title" content="{esc(mt["title"])}">']
    if mt["desc"]: h.append(f'<meta property="og:description" content="{esc(mt["desc"])}">')
    h+= [f'<meta property="og:url" content="{canon}">',f'<meta property="og:image" content="{og}">','<meta property="og:image:width" content="1200">','<meta property="og:image:height" content="630">',
         f'<meta property="og:image:alt" content="{esc(mt["ogalt"])}">','<meta property="og:locale" content="en_US">','<meta property="og:locale:alternate" content="zh_TW">',
         '<meta name="twitter:card" content="summary_large_image">',f'<meta name="twitter:title" content="{esc(mt["title"])}">']
    if mt["desc"]: h.append(f'<meta name="twitter:description" content="{esc(mt["desc"])}">')
    h+= [f'<meta name="twitter:image" content="{og}">',f'<meta name="twitter:image:alt" content="{esc(mt["ogalt"])}">']
    for ld in mt["ld"]: h.append('<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False,separators=(",",":"))+'</script>')
    # preload the LCP image (first fetchpriority=high image in the page)
    mm=re.search(r'<img[^>]*fetchpriority="high"[^>]*>',m)
    pre=""
    if mm:
        t=mm.group(0); ss=re.search(r' srcset="([^"]+)"',t); sz=re.search(r' sizes="([^"]+)"',t); sr=re.search(r' src="([^"]+)"',t)
        if ss: pre=f'<link rel="preload" as="image" href="{sr.group(1)}" imagesrcset="{ss.group(1)}" imagesizes="{sz.group(1)}" fetchpriority="high">'
    needjs = r in("works","writing") or (r=="work" and ('<div class="fb" id="fb">' in m or ('class="ed"' in m and 'class="zoom"' in m)))
    sec=SECTION.get(r,"")
    nav="".join(f'<a href="{u}"{" class=\"on\"" if u==sec else ""}>{n}</a>' for n,u in(("Works","/works/"),("Writing","/writing/"),("About","/about/")))
    foot=FOOT_ABOUT if r=="about" else (FOOT_HOME if r in("home","404") else "")
    slug=f' data-slug="{d["slug"]}"' if d["slug"] else ""
    out=(f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'+"\n".join(h)+"\n"
     f'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
     f'<link rel="stylesheet" href="{FONTS}">\n{pre}\n<style>\n{CSS}\n</style></head>'
     f'<body data-r="{r}"{slug} data-pre>\n<header>\n<a class="name" href="/">CHI CHEN HUANG <span lang="zh-Hant">黃琦蓁</span></a>\n<nav>{nav}</nav>\n</header>\n'
     f'<main id="main">{m}</main>\n{foot}\n'
     +(f'<script src="/assets/app.js?v={V}" defer></script>\n' if needjs else "")
     +(f'<script>{LEGACY_JS}</script>\n' if r=="home" else "")+(f'<script>{MAIL_JS}</script>\n' if "mailto:" in (m+foot) else "")+'</body></html>\n')
    return out

# lastmod registry: date changes only when a page's content changes
reg_p=f"{B}/lastmod.json"
reg=json.load(open(reg_p)) if os.path.exists(reg_p) else {}
for url,d in pages.items():
    out=build(url,d)
    path="index.html" if url=="/" else url.lstrip("/") if url.endswith(".html") else url.lstrip("/")+"index.html"
    wr(path,out)
    if (meta[url].get("robots") or "").startswith("noindex") or url=="/404.html": continue
    sig=hashlib.md5(re.sub(r"app\.js\?v=\w+","",out).encode()).hexdigest()
    # images in the page count too
    imgs=re.findall(r'src="(/img/[^"]+)"',d["main"])
    for s in sorted(set(imgs)):
        if os.path.exists(s[1:]): sig+=hashlib.md5(open(s[1:],"rb").read()).hexdigest()[:6]
    sig=hashlib.md5(sig.encode()).hexdigest()
    if reg.get(url,{}).get("sig")!=sig: reg[url]={"sig":sig,"date":TODAY}
    sitemap_urls.append(url)
json.dump(reg,open(reg_p,"w"),indent=1)

# ---------- sitemap / robots / github pages ----------
wmap={f"/works/{w['slug']}/":w for w in works}
tmap={f"/writing/{t['slug']}/":t for t in texts}
sm=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
prio={"/":"1.0","/works/":"0.9","/about/":"0.7","/licensing/":"0.3"}
for url in sitemap_urls:
    sm.append(f'<url><loc>{SITE}{url}</loc><lastmod>{reg[url]["date"]}</lastmod><changefreq>monthly</changefreq><priority>{prio.get(url,"0.8")}</priority>')
    w=wmap.get(url)
    if w:
        for s in workimgs(w)+[p for p in (w.get("book") or []) if p not in workimgs(w)]:
            sm.append(f'<image:image><image:loc>{absimg(s)}</image:loc><image:title>{esc(workalt(w,s) if s in workimgs(w) else altfor(w,"page of the artist\'s book"))}</image:title></image:image>')
    elif url in tmap and tmap[url].get("figures"):
      for f in tmap[url]["figures"]:
        sm.append(f'<image:image><image:loc>{absimg(f["img"])}</image:loc><image:title>{esc(f["alt"])}</image:title></image:image>')
    elif url=="/works/":
        for w2 in works:
            s=w2.get("cover") or w2["imgs"][0]; sm.append(f'<image:image><image:loc>{absimg(s)}</image:loc><image:title>{esc(workalt(w2,s))}</image:title></image:image>')
    elif url=="/": sm.append(f'<image:image><image:loc>{absimg("img/home.jpg")}</image:loc></image:image>')
    sm.append('</url>')
sm.append('</urlset>')
wr("sitemap.xml","\n".join(sm)+"\n")
wr("robots.txt",f"User-agent: *\nAllow: /\nDisallow: /_build/\n\nUser-agent: Googlebot-Image\nAllow: /\nAllow: /img/\nDisallow: /_build/\n\nSitemap: {SITE}/sitemap.xml\n")
wr("CNAME","chichenhuang.com\n")
wr(".nojekyll","")
print("built",len(pages),"pages; sitemap",len(sitemap_urls),"urls; app.js v",V)

# ---------- SEO self-check (fails the build if image SEO regresses) ----------
def seo_check():
    errs=[]
    for f in sm_imgs:
        p=f.replace(SITE+"/","")
        if not os.path.exists(p): errs.append("sitemap image missing on disk: "+p)
    for root,_,files in os.walk("."):
        if root.startswith(("./_build","./.git","./img")): continue
        for fn in files:
            if not fn.endswith(".html"): continue
            h=open(os.path.join(root,fn),encoding="utf-8").read()
            if fn=="404.html": continue
            for m in re.finditer(r"<img\b[^>]*>",h):
                t=m.group(0); s=re.search(r' src="(/[^"]+)"',t); al=re.search(r' alt="([^"]*)"',t)
                if s and s.group(1).startswith("/img/") and not os.path.exists(s.group(1)[1:]): errs.append(f"{root}: missing file {s.group(1)}")
                if s and not al: errs.append(f"{root}: img without alt {s.group(1)}")
                if s and al and not al.group(1).strip() and "/img/" in s.group(1) and "home2" not in s.group(1): errs.append(f"{root}: empty alt {s.group(1)}")
                if s and al and "/works/" in root and "Chi-Chen Huang" not in al.group(1): errs.append(f"{root}: alt lacks artist name {s.group(1)}")
    for u,mt in meta.items():
        if u.startswith("/works/") and u!="/works/" and u!="/works/animal-guide/":   # flipbook pages are mounted by script
            blob=json.dumps(mt["ld"],ensure_ascii=False); h=open(u.strip("/")+"/index.html",encoding="utf-8").read()
            for cap in re.findall(r'"caption": "((?:[^"\\]|\\.)*)"',blob):
                if cap not in [html.unescape(x) for x in re.findall(r' alt="([^"]*)"',h)]+[html.unescape(x) for x in re.findall(r'aria-label="([^"]*)"',h)] and "page of" not in cap:
                    errs.append(f"{u}: JSON-LD caption not found as alt: {cap[:60]}")
    if errs: print("\n".join(errs[:40])); sys.exit("SEO check failed: %d problems"%len(errs))
    print("SEO check OK: %d sitemap images, alt + JSON-LD consistent"%len(sm_imgs))
sm_imgs=sorted(set(re.findall(r"<image:loc>([^<]+)</image:loc>","\n".join(sm))))
seo_check()
