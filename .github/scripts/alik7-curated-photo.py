from pathlib import Path
import requests,json,io,hashlib,html,re,threading,concurrent.futures
from PIL import Image,ImageOps
from bs4 import BeautifulSoup
ROOT=Path("2026-12-13-alik-7")
UA="DigitoryPhotoPreview/1.1 (https://digitory.cz; licensed photo search for website design previews)"
choices=json.loads(Path(".github/alik7-curated-photos.json").read_text())
API="https://commons.wikimedia.org/w/api.php"
def get(url,**kw):
    r=requests.get(url,headers={"User-Agent":UA},timeout=(7,35),**kw);r.raise_for_status();return r
def clean(s):return BeautifulSoup(str(s or ""),"html.parser").get_text(" ",strip=True)
def source(title):
    try:
        # Exact filename, rather than broad keyword ranking. Check original license metadata.
        r=get(API,params={"action":"query","format":"json","titles":"File:"+title,"prop":"imageinfo","iiprop":"url|size|extmetadata|mime","iiurlwidth":1280,"iiextmetadatafilter":"Artist|LicenseShortName|LicenseUrl|ImageDescription"})
        p=next(iter(r.json()["query"]["pages"].values()));i=p["imageinfo"][0];m=i["extmetadata"]
        license=clean(m.get("LicenseShortName",{}).get("value"));lic=m.get("LicenseUrl",{}).get("value","")
        if not re.fullmatch(r"CC BY(?:-SA)? [1-4]\.\d|CC0(?: 1\.0)?|Public domain",license,re.I):raise ValueError("license not approved: "+license)
        if "public domain" not in license.lower() and not lic.startswith(("https://creativecommons.org/","http://creativecommons.org/")):raise ValueError("license URL missing")
        author=clean(m.get("Artist",{}).get("value"))
        if not author and "public domain" not in license.lower() and not license.startswith("CC0"):raise ValueError("author missing")
        if i.get("mime") not in ["image/jpeg","image/png","image/webp"]:raise ValueError("not a supported photo")
        if i["width"]<650 or i["height"]<500:raise ValueError("small source")
        us=[i.get("url"),i.get("thumburl")] if i.get("size",0)<25000000 else [i.get("thumburl"),i.get("url")]
        for u in us:
            if not u or not u.startswith("https://upload.wikimedia.org/"):continue
            try:
                b=get(u).content
                if len(b)>35000000:continue
                im=ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert("RGB")
                if im.width<650 or im.height<500:continue
                im.thumbnail((1600,1300));out=io.BytesIO();im.save(out,"WEBP",quality=84,method=4);b=out.getvalue()
                return title,{"source":i["descriptionurl"],"original":i["url"],"license":license,"license_url":lic,"author":author or "veřejná doména","width":im.width,"height":im.height,"sha256":hashlib.sha256(b).hexdigest()},b
            except Exception:continue
        raise ValueError("image download failed")
    except Exception as e:
        print("SOURCE_FAILED",title,str(e)[:150],flush=True);return title,{"error":str(e)[:200]},None
titles=list(dict.fromkeys(t for ts in choices.values() for t in ts))
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    cache={t:(d,b) for t,d,b in pool.map(source,titles)}
css_add="""
.hero.has-photo .hero-aside{background:#15232bba;backdrop-filter:blur(5px)}
.hero.has-photo .photo-credit{position:absolute;bottom:20px;right:5%;background:#111d;padding:8px 12px;border-radius:4px;line-height:1.35;max-width:min(620px,90%);overflow-wrap:anywhere;z-index:2;font-size:12px;color:#fff}
.hero.has-photo .shell{padding-bottom:125px}
.hero.has-photo:after{background:linear-gradient(90deg,rgba(8,15,20,.82),rgba(8,15,20,.54) 60%,rgba(8,15,20,.24))}
.hero.has-photo.align-center:after{background:linear-gradient(0deg,#101820d9,#10182055)}
.hero.has-photo.align-right:after{background:linear-gradient(270deg,rgba(8,15,20,.88),rgba(8,15,20,.45) 65%,rgba(8,15,20,.2))}
@media(max-width:900px){.hero.has-photo:after{background:linear-gradient(0deg,#101820ed,#10182055)}.hero.has-photo .shell{padding-bottom:145px}.hero.has-photo .photo-credit{font-size:10px;left:5%;right:auto;text-align:left}}
"""
dirs={d.name[-3:]:d for d in ROOT.iterdir() if d.is_dir()}
assert len(dirs)==87 and len(choices)==82
out=[];used=set()
for code,ts in choices.items():
    d=dirs[code];p=d/"index.html";soup=BeautifulSoup(p.read_text(),"html.parser");hero=soup.select_one(".hero")
    assert hero,code
    available=[t for t in ts if cache[t][1] is not None]
    chosen=next((t for t in available if t not in used),available[0] if available else None)
    if not chosen:
        # Leave earlier suitable media intact; explicitly retire irrelevant automatic selections.
        if code in {"024","046","101","016","096"} and hero.select_one("img"):
            hero.select_one("img").decompose()
            for a in hero.select(".credit"):a.decompose()
            hero["class"]=[x for x in hero["class"] if x!="has-photo"]+["without-photo"]
            h=soup.new_tag("div",attrs={"class":"photo-pending"});h.string="Originální fotografie čeká na potvrzení oprávnění.";hero.append(h);p.write_text(str(soup))
        out.append({"id":"A7-"+code,"slug":d.name,"status":"NO_CURATED_PHOTO","existing_photo":bool(hero.select_one("img"))});continue
    used.add(chosen);meta,b=cache[chosen]
    (d/"media").mkdir(exist_ok=True);(d/"media"/"hero-curated.webp").write_bytes(b)
    for old in hero.select("img,.credit,.photo-pending"):old.decompose()
    hero["class"]=[x for x in hero["class"] if x not in ("without-photo","has-photo")]+["has-photo"]
    hero.insert(0,soup.new_tag("img",src="media/hero-curated.webp",alt="Ilustrační fotografie – "+chosen.rsplit(".",1)[0],width=str(meta["width"]),height=str(meta["height"]),fetchpriority="high"))
    caption='<div class="credit photo-credit">Ilustrační fotografie, nejde o realizaci firmy · <a href="'+html.escape(meta["source"],quote=True)+'">'+html.escape(meta["author"])+'</a> · '+('<a href="'+html.escape(meta["license_url"],quote=True)+'">'+html.escape(meta["license"])+'</a>' if meta["license_url"] else html.escape(meta["license"]))+' · zmenšeno</div>'
    hero.append(BeautifulSoup(caption,"html.parser"))
    for link in soup.select('link[rel="stylesheet"]'):
        if "design.css" in link.get("href",""):link["href"]="design.css?v=6"
    soup.html["data-release"]="alik7-20261214-v6-curated-photo"
    p.write_text(str(soup))
    css=d/"design.css";css.write_text(css.read_text()+"\n/* curated licensed photo v6 */\n"+css_add)
    out.append({"id":"A7-"+code,"slug":d.name,"status":"CURATED_ILLUSTRATION","file":chosen,**meta});print("CURATED",code,chosen,flush=True)
Path(".github/alik7-curated-photos-report.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
print("RESULT",sum(x["status"]=="CURATED_ILLUSTRATION" for x in out),"/",len(out),flush=True)
