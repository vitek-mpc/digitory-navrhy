from pathlib import Path
from urllib.parse import urljoin,urlparse
from concurrent.futures import ThreadPoolExecutor
import requests, re, json, io, html, hashlib
from bs4 import BeautifulSoup
from PIL import Image,ImageOps
BASE=Path("2026-11-25-elite")
profiles=json.load(open(".github/alik-final-profiles.json"))
curated=json.load(open(".github/alik-final-curated.json"))
HEADERS={"User-Agent":"Mozilla/5.0 (compatible; Digitory preview QA)"}
def fetch(url,timeout=12):
    r=requests.get(url,headers=HEADERS,timeout=timeout)
    r.raise_for_status()
    return r
def image(url):
    if urlparse(url).scheme!="https": return None
    r=fetch(url)
    if len(r.content)>20_000_000:return None
    im=ImageOps.exif_transpose(Image.open(io.BytesIO(r.content))).convert("RGB")
    if min(im.size)<420 or max(im.size)<650:return None
    im.thumbnail((1800,1500))
    out=io.BytesIO();im.save(out,format="JPEG",quality=88,optimize=True)
    return out.getvalue(),im.size
def candidates(source):
    soup=BeautifulSoup(fetch(source).text,"html.parser")
    result=[]
    # Only metadata tied to the exact company profile, not arbitrary images of nearby venues.
    for el in soup.select('meta[property="og:image"],meta[property="og:image:secure_url"],meta[name="twitter:image"]'):
        u=el.get("content")
        if u:result.append(urljoin(source,u))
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
    return list(dict.fromkeys(u for u in result if not re.search(r"logo|placeholder|default|sprite|avatar|favicon|og-default",u,re.I)))
def work(d):
    code=d.name[-3:]
    home=d/"index.html";soup=BeautifulSoup(home.read_text(),"html.parser")
    hero=soup.select_one(".hero-photo");credit=soup.select_one(".photo-credit")
    if not hero:return {"id":code,"status":"missing hero"}
    current=hero.get("src","")
    existing=credit.find("a") if credit else None
    attempts=[]
    if code in curated:
        u,s,n=curated[code];attempts.append((u,s,n,"ručně dohledaný snímek"))
    if existing and current.startswith("https://") and "unsplash.com" not in current:
        attempts.append((current,existing.get("href",""),existing.get_text(strip=True),"dříve přiřazený snímek"))
    source=profiles.get(code)
    if source:
        try:
            for u in candidates(source):attempts.append((u,source,"Veřejný profil podniku","metadata konkrétního profilu"))
        except Exception as e:print("SOURCE_ERROR",code,str(e)[:150],flush=True)
    for u,s,n,kind in attempts:
        try:
            payload=image(u)
            if not payload:continue
            bits,size=payload
            return {"id":code,"status":"source-associated","dir":d.name,"image":u,"source":s,"credit":n,"kind":kind,"size":size,"bytes":bits}
        except Exception as e:print("PHOTO_ERROR",code,str(e)[:100],flush=True)
    return {"id":code,"status":"unresolved","source":source}
dirs=sorted(p for p in BASE.iterdir() if p.is_dir() and (p/"index.html").exists())
assert len(dirs)==65
with ThreadPoolExecutor(max_workers=10) as ex: results=list(ex.map(work,dirs))
# Reject any photo shared between different profiles, since it may be a platform default.
seen={}
for v in results:
    if "bytes" in v:
        h=hashlib.sha256(v["bytes"]).hexdigest();seen.setdefault(h,[]).append(v)
for group in seen.values():
    if len(group)>1:
        for v in group:v["status"]="duplicate-image-rejected";v.pop("bytes",None)
for v in results:
    if "bytes" not in v:continue
    d=BASE/v["dir"]
    asset=d/"media";asset.mkdir(exist_ok=True)
    (asset/"hero.jpg").write_bytes(v.pop("bytes"))
    src=f"/{BASE.name}/{d.name}/media/hero.jpg"
    for p in d.rglob("index.html"):
        text=p.read_text()
        match=re.search(r'class="hero-photo" src="([^"]+)"',text)
        if not match:continue
        old=match.group(1)
        text=text.replace('class="hero-photo" src="'+old+'"','class="hero-photo" src="'+src+'"')
        label='<small class="photo-credit"><a href="'+html.escape(v["source"],quote=True)+'" target="_blank" rel="noopener">Foto: '+html.escape(v["credit"])+' · zdroj</a></small>'
        text=re.sub(r'<small class="photo-credit">.*?</small>',lambda m:label,text,count=1,flags=re.S)
        text=text.replace('src="'+old+'" alt="Ilustrační fotografie · Unsplash"','src="'+src+'" alt="Fotografie z veřejného profilu podniku"')
        text=text.replace('Fotografie jsou ilustrační.','Úvodní snímek je z veřejného zdroje, další mohou být ilustrační. Práva k použití ověřit před ostrým webem.')
        p.write_text(text)
    v["sha256"]=hashlib.sha256((asset/"hero.jpg").read_bytes()).hexdigest()
Path(".github/alik-final-photo-report.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
for v in results:print("PHOTO_RESULT",v["id"],v["status"],v.get("source",""),flush=True)
print("PHOTO_SUMMARY",sum(v["status"]=="source-associated" for v in results),len(results),flush=True)
