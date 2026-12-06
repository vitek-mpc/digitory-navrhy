from pathlib import Path
from urllib.parse import urljoin,urlparse
from concurrent.futures import ThreadPoolExecutor
import requests,re,json,io,html,hashlib,unicodedata
from bs4 import BeautifulSoup
from PIL import Image,ImageOps
BASE=Path("2026-11-25-elite")
report=json.load(open(".github/alik-final-photo-report.json"))
profiles=json.load(open(".github/alik-final-profiles.json"))
alternatives=json.load(open(".github/alik-final-alternatives.json"))
headers={"User-Agent":"Mozilla/5.0 (compatible; Digitory preview QA)"}
def norm(t):return "".join(c for c in unicodedata.normalize("NFKD",t.lower()) if not unicodedata.combining(c))
def get(u):
    r=requests.get(u,headers=headers,timeout=12);r.raise_for_status();return r
def validate(u):
    if urlparse(u).scheme!="https":return None
    r=get(u)
    if len(r.content)>20_000_000:return None
    im=ImageOps.exif_transpose(Image.open(io.BytesIO(r.content))).convert("RGB")
    if min(im.size)<420 or max(im.size)<650:return None
    im.thumbnail((1800,1500));out=io.BytesIO();im.save(out,format="JPEG",quality=88,optimize=True)
    b=out.getvalue();return b,im.size,hashlib.sha256(b).hexdigest()
bad={x["id"] for x in report if x["status"]!="source-associated" or re.search(r"/images/og-image\.jpg|Kavarna-s-detskym-koutkem_og",x.get("image",""),re.I)}
manual={"055":[("https://d34-a.sdn.cz/d_34/c_img_of_A/nOztZkD4ZlBWHnvD3WE6hPfH/5ab3.mpo","https://www.firmy.cz/detail/13548199-restaurace-pod-habesem-palkovice.html")]}
def extract(source,name):
    soup=BeautifulSoup(get(source).text,"html.parser")
    result=[]
    def walk(v):
        if isinstance(v,dict):
            if any(k in str(v.get("@type","")).lower() for k in ("restaurant","localbusiness","foodestablishment","bakery","cafeorcoffeeshop")):
                for k in ("image","photo"):
                    val=v.get(k,[])
                    for x in val if isinstance(val,list) else [val]:
                        if isinstance(x,str):result.append(urljoin(source,x))
                        elif isinstance(x,dict) and (x.get("contentUrl") or x.get("url")):result.append(urljoin(source,x.get("contentUrl") or x["url"]))
            for x in v.values():walk(x)
        elif isinstance(v,list):
            for x in v:walk(x)
    for el in soup.select('script[type="application/ld+json"]'):
        try:walk(json.loads(el.string or el.get_text()))
        except Exception:pass
    for el in soup.select('img'):
        a=norm(el.get("alt",""))
        u=el.get("data-src") or el.get("src")
        if not u:continue
        matched=norm(name) in a or ("fotografie" in a and "podniku" in a)
        if "restaurants10.com" in source or "findglocal.com" in source:
            matched=matched or ("post" in a and "photo" in a) or ("fotografie" in a and "prispev" in a) or ("fotky" in a and "prispev" in a)
        if matched and not re.search("logo|avatar|mapa|trasa",a,re.I):result.append(urljoin(source,u))
    return list(dict.fromkeys(u for u in result if not re.search(r"logo|placeholder|default|avatar|favicon|sprite|og-image|_og\.|banner|cover-default",u,re.I)))
def get_gallery(v):
    code=v["id"];d=next(x for x in BASE.iterdir() if x.is_dir() and x.name.endswith("-"+code))
    soup=BeautifulSoup((d/"index.html").read_text(),"html.parser")
    name=soup.select_one(".brand").find(string=True,recursive=False).strip()
    candidates=manual.get(code,[])[:]
    srcs=list(dict.fromkeys([x for x in [profiles.get(code),v.get("source"),*alternatives.get(code,[])] if x]))
    for source in srcs:
        try:
            candidates.extend((u,source) for u in extract(source,name))
        except Exception:pass
    found=[]
    existing=v.get("sha256") if code not in bad else None
    seen={existing} if existing else set()
    for u,s in list(dict.fromkeys(candidates))[:20]:
        if u==v.get("image") and existing:continue
        try:
            val=validate(u)
            if val and val[2] not in seen:
                seen.add(val[2]);found.append((u,s,val))
                if len(found)>=(2 if existing else 3):break
        except Exception:pass
    return code,d,found
with ThreadPoolExecutor(max_workers=10) as ex:rows=list(ex.map(get_gallery,report))
# Exclude reused generic photos across businesses.
global_hash={x.get("sha256"):x["id"] for x in report if x["id"] not in bad}
for code,d,found in rows:
    v=next(x for x in report if x["id"]==code)
    valid=[]
    for u,s,val in found:
        if val[2] in global_hash and global_hash[val[2]]!=code:continue
        global_hash[val[2]]=code;valid.append((u,s,val))
    media=d/"media";media.mkdir(exist_ok=True)
    is_real=code not in bad
    home=BeautifulSoup((d/"index.html").read_text(),"html.parser")
    old_src=home.select_one(".hero-photo")["src"]
    if not is_real:
        if valid:
            u,s,(bits,size,digest)=valid.pop(0)
            (media/"hero.jpg").write_bytes(bits)
            v.update(status="source-associated",dir=d.name,source=s,image=u,kind="dodatečně ověřený snímek z profilu",size=size,sha256=digest)
            is_real=True
        else:
            # A directory-wide illustration is never marked as a photo of this business.
            fallback={"022":"1543353071-873f17a7a088","071":"1559925393-8be0ec4767c8","073":"1514888286974-6c03e2ca1dba","055":"1517248135467-4c7edcad34c4"}.get(code)
            if fallback:
                u="https://images.unsplash.com/photo-"+fallback+"?auto=format&fit=crop&w=1800&q=85"
                try:
                    b=validate(u)
                    if b:
                        (media/"illustration.jpg").write_bytes(b[0]);fallback="/"+BASE.name+"/"+d.name+"/media/illustration.jpg"
                    else:fallback=u
                except Exception:fallback=u
                v["fallback"]=fallback
            v["status"]="unresolved"
            for k in ("sha256","image","kind","size","credit"):v.pop(k,None)
            if (media/"hero.jpg").exists():(media/"hero.jpg").unlink()
    prefix="/"+BASE.name+"/"+d.name+"/media/"
    hero=prefix+"hero.jpg" if is_real else v.get("fallback",old_src)
    gallery=[]
    if is_real:gallery.append({"src":hero,"source":v["source"],"caption":"Fotografie z veřejného profilu podniku"})
    for i,(u,s,(bits,size,digest)) in enumerate(valid[:2],1):
        p=media/f"gallery-{i}.jpg";p.write_bytes(bits)
        gallery.append({"src":prefix+p.name,"source":s,"caption":"Fotografie z veřejného profilu podniku","image":u,"sha256":digest})
    v["gallery"]=gallery
    for p in d.rglob("index.html"):
        text=p.read_text()
        text=re.sub(r'(class="hero-photo" src=")[^"]+"',lambda m:m.group(1)+html.escape(hero,quote=True)+'"',text,count=1)
        credit='<small class="photo-credit"><a href="'+html.escape(v["source"],quote=True)+'" target="_blank" rel="noopener">Foto: veřejný profil podniku · zdroj</a></small>' if is_real else '<small class="photo-credit">Ilustrační fotografie · Unsplash</small>'
        text=re.sub(r'<small class="photo-credit">.*?</small>',lambda m:credit,text,count=1,flags=re.S)
        def figure(f):return '<figure><img src="'+html.escape(f["src"],quote=True)+'" alt="'+html.escape(f["caption"],quote=True)+'" loading="lazy"><figcaption><a href="'+html.escape(f["source"],quote=True)+'" target="_blank" rel="noopener">'+html.escape(f["caption"])+' ↗</a></figcaption></figure>'
        if "/galerie/" in p.as_posix():
            if gallery:
                text=re.sub(r'<div class="gallery">.*?</div>',lambda m:'<div class="gallery">'+''.join(figure(f) for f in gallery)+'</div>',text,count=1,flags=re.S)
                text=text.replace("Ilustrační snímky nejsou prezentovány jako skutečné fotografie provozovny.","Fotografie pocházejí z uvedených veřejných zdrojů.")
            else:
                text=re.sub(r'<div class="gallery">.*?</div>',lambda m:'<div class="gallery"><figure><img src="'+html.escape(hero,quote=True)+'" alt="Ilustrační fotografie" loading="lazy"><figcaption>Ilustrační fotografie. Aktuální fotogalerii doplní provozovna.</figcaption></figure></div>',text,count=1,flags=re.S)
        elif gallery:
            selected=gallery[1] if len(gallery)>1 else gallery[0]
            text=re.sub(r'<figure><img [^>]+><figcaption>.*?</figcaption></figure>',lambda m:figure(selected),text,flags=re.S)
        else:
            text=re.sub(r'<figure><img [^>]+><figcaption>.*?</figcaption></figure>',lambda m:'<figure><img src="'+html.escape(hero,quote=True)+'" alt="Ilustrační fotografie" loading="lazy"><figcaption>Ilustrační fotografie · Unsplash</figcaption></figure>',text,flags=re.S)
        # Clear conflicting copy in footers inherited from older edits.
        text=re.sub(r'(<div class="fine">Neoficiální prezentační koncept Digitory\. Provozní údaje, dostupnost a ceny je nutné potvrdit s podnikem\.).*?(</div>)',lambda m:m.group(1)+(" Snímky jsou z uvedených veřejných zdrojů; práva k použití je nutné potvrdit." if is_real else " Fotografie jsou ilustrační.")+m.group(2),text,flags=re.S)
        p.write_text(text)
    css=d/"design.css"
    t=css.read_text()
    if "/* gallery-flex */" not in t:t+="\n/* gallery-flex */\n.gallery:has(figure:only-child){grid-template-columns:1fr}.gallery:has(figure:nth-child(3)){grid-template-columns:repeat(3,minmax(0,1fr))}.gallery figure{margin:0;min-width:0}.gallery figcaption a{text-decoration:underline}@media(max-width:760px){.gallery:has(figure:nth-child(3)){grid-template-columns:1fr}}\n"
    css.write_text(t)
Path(".github/alik-final-photo-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print("FINAL_PHOTOS",sum(v["status"]=="source-associated" for v in report),"MULTI_GALLERIES",sum(len(v["gallery"])>1 for v in report),"UNRESOLVED",[v["id"] for v in report if v["status"]!="source-associated"],flush=True)
