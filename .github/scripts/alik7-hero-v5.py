from pathlib import Path
import requests, re, json, io, time, html, hashlib, threading
from PIL import Image,ImageOps
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
ROOT=Path("2026-12-13-alik-7")
queries=json.loads(Path(".github/alik7-hero-queries.json").read_text())
UA="DigitoryPhotoPreview/1.0 (https://digitory.cz; licensed photo search for website design previews)"
API="https://commons.wikimedia.org/w/api.php"
lock=threading.Lock()
used=set()
def fetch(u,**kw):
    r=requests.get(u,headers={"User-Agent":UA},timeout=(7,25),**kw);r.raise_for_status();return r
def text(s):
    return BeautifulSoup(str(s or ""),"html.parser").get_text(" ",strip=True)
def metadata(q):
    params={"action":"query","format":"json","generator":"search","gsrnamespace":6,"gsrlimit":22,"gsrsearch":q+" filetype:bitmap -logo -diagram -map -portrait","prop":"imageinfo","iiprop":"url|size|extmetadata|mime","iiurlwidth":1600,"iiextmetadatafilter":"Artist|LicenseShortName|LicenseUrl|ImageDescription|AttributionRequired","iiextmetadatalanguage":"en"}
    j=fetch(API,params=params).json()
    return sorted(j.get("query",{}).get("pages",{}).values(),key=lambda x:x.get("index",999))
def candidate(p):
    title=p.get("title","")
    if re.search(r"\b(?:logo|diagram|map|flag|portrait|screenshot|drawing|coat of arms|icon|advertisement)\b",title,re.I):return
    i=p.get("imageinfo",[{}])[0]
    if i.get("mime") not in ("image/jpeg","image/png","image/webp") or i.get("width",0)<1000 or i.get("height",0)<650:return
    if i["width"]/i["height"]<1.10:return
    m=i.get("extmetadata",{})
    license=text(m.get("LicenseShortName",{}).get("value"))
    lic=m.get("LicenseUrl",{}).get("value","")
    if not (re.fullmatch(r"CC BY(?:-SA)? [1-4]\.\d|CC0 1\.0|Public domain",license,re.I)):return
    if "Public domain" not in license and not re.match(r"https?://creativecommons.org/",lic):return
    author=text(m.get("Artist",{}).get("value"))[:250] or ("neuveden" if "Public domain" in license else "")
    if not author:return
    url=i.get("thumburl") or i.get("url")
    source=i.get("descriptionurl")
    if not url or not source or not url.startswith("https://upload.wikimedia.org/"):return
    return dict(title=title,url=url,source=source,author=author,license=license,license_url=lic,description=text(m.get("ImageDescription",{}).get("value"))[:300])
def get_photo(code,q):
    try:
        # Keep a concrete subject query; try two progressively shorter variants if needed.
        variants=[q," ".join(q.split()[:4])]
        seen=set()
        for v in dict.fromkeys(variants):
            for p in metadata(v):
                c=candidate(p)
                if not c or c["title"] in seen:continue
                seen.add(c["title"])
                with lock:
                    if c["title"] in used:continue
                    used.add(c["title"])
                try:
                    r=fetch(c["url"])
                    if len(r.content)>20000000:continue
                    im=ImageOps.exif_transpose(Image.open(io.BytesIO(r.content))).convert("RGB")
                    if im.width<850 or im.height<500:continue
                    im.thumbnail((1600,1300))
                    out=io.BytesIO();im.save(out,"WEBP",quality=84,method=4)
                    b=out.getvalue();c.update(width=im.width,height=im.height,sha256=hashlib.sha256(b).hexdigest(),query=q)
                    return code,c,b
                except Exception:continue
    except Exception as e:return code,{"error":str(e)[:250],"query":q},None
    return code,{"error":"no suitable licensed landscape image","query":q},None
def credit(c):
    lic=html.escape(c["license"])
    if c["license_url"]:lic='<a href="'+html.escape(c["license_url"],quote=True)+'">'+lic+'</a>'
    return '<div class="credit photo-credit">Ilustrační fotografie · <a href="'+html.escape(c["source"],quote=True)+'">'+html.escape(c["author"])+'</a> · '+lic+' · zmenšeno; nejde o realizaci firmy</div>'
css_add="""
.hero.has-photo{background:#152521}.hero.has-photo:after{background:linear-gradient(90deg,rgba(8,15,20,.82),rgba(8,15,20,.54) 60%,rgba(8,15,20,.24))}
.hero.has-photo.align-right:after{background:linear-gradient(270deg,rgba(8,15,20,.88),rgba(8,15,20,.45) 65%,rgba(8,15,20,.2))}
.hero.has-photo.align-center:after{background:linear-gradient(0deg,#101820d9,#10182055)}
.hero.has-photo .hero-aside{background:#15232bba;backdrop-filter:blur(5px)}
.hero.has-photo .photo-credit{background:#111d;padding:8px 12px;border-radius:4px;line-height:1.35;max-width:min(620px,90%);overflow-wrap:anywhere;z-index:2}
.hero.has-photo .shell{padding-bottom:125px}
@media(max-width:900px){.hero.has-photo:after{background:linear-gradient(0deg,#101820ed,#10182055)}.hero.has-photo .shell{padding-bottom:145px}.hero.has-photo .photo-credit{font-size:10px;left:5%;right:auto;text-align:left}}
"""
out=[]
dirs={d.name[-3:]:d for d in ROOT.iterdir() if d.is_dir()}
assert len(dirs)==87 and len(queries)==82
with ThreadPoolExecutor(max_workers=4) as ex:
    for code,c,b in ex.map(lambda x:get_photo(*x),queries.items()):
        d=dirs[code]
        if b is None:
            out.append({"id":"A7-"+code,"slug":d.name,"status":"NO_LICENSED_IMAGE",**c});print("NO_IMAGE",code,c.get("error"),flush=True);continue
        p=d/"index.html";soup=BeautifulSoup(p.read_text(),"html.parser")
        hero=soup.select_one(".hero.without-photo")
        if not hero:
            out.append({"id":"A7-"+code,"slug":d.name,"status":"NO_MATCHING_HERO"});continue
        media=d/"media";media.mkdir(exist_ok=True);(media/"hero.webp").write_bytes(b)
        hero["class"]=[x for x in hero["class"] if x!="without-photo"]+["has-photo"]
        im=soup.new_tag("img",src="media/hero.webp",alt="Ilustrační fotografie k oboru firmy",width=str(c["width"]),height=str(c["height"]),fetchpriority="high")
        hero.insert(0,im)
        old=hero.select_one(".photo-pending")
        if old:old.replace_with(BeautifulSoup(credit(c),"html.parser"))
        else:hero.append(BeautifulSoup(credit(c),"html.parser"))
        soup.html["data-release"]="alik7-20261214-v5-photo"
        for a in soup.select('link[rel="stylesheet"]'):
            if "design.css" in a.get("href",""):a["href"]="design.css?v=5"
        p.write_text(str(soup))
        css=d/"design.css";css.write_text(css.read_text()+"\n/* licensed photo hero v5 */\n"+css_add)
        out.append({"id":"A7-"+code,"slug":d.name,"status":"LICENSED_ILLUSTRATION",**c});print("PHOTO",code,c["title"],c["license"],flush=True)
Path(".github/alik7-hero-v5-report.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
print("RESULT",sum(x["status"]=="LICENSED_ILLUSTRATION" for x in out),"/",len(out),flush=True)
