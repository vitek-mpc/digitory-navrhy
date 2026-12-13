from pathlib import Path
from urllib.parse import urljoin,urlparse
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from PIL import Image,ImageOps
import requests,json,re,io,hashlib,unicodedata,html,sys
ROOT=Path("2026-12-13-alik-7")
headers={"User-Agent":"Mozilla/5.0 (compatible; Digitory photo QA)"}
def norm(t):
    return " ".join(re.sub(r"[^a-z0-9 ]"," ", "".join(c for c in unicodedata.normalize("NFKD",str(t).lower()) if not unicodedata.combining(c))).split())
def get(u):
    r=requests.get(u,headers=headers,timeout=(5,12));r.raise_for_status();return r
def clean(u):
    return not re.search(r"logo|placeholder|default|avatar|favicon|sprite|mapserver|mapy\.cz|/map/|tracking|pixel|banner|noimage|no-photo|icon|\.svg",u,re.I)
def scan(x):
    result={**x,"candidates":[],"sources_checked":[],"rights_status":"NOT_CONFIRMED","publication":"BLOCKED_ORIGINAL_PHOTO"}
    found=[]
    name=norm(x["name"])
    tokens=[t for t in name.split() if len(t)>3 and t not in {"sro","prace","vyroba","sluzby","stavebni","restaurovani","tesarstvi","truhlarstvi"}]
    for u in x["urls"][:5]:
        try:
            r=get(u);soup=BeautifulSoup(r.content,"html.parser")
            title=" ".join([soup.title.get_text(" ",strip=True) if soup.title else "", " ".join(h.get_text(" ",strip=True) for h in soup.select("h1")[:2])])
            host=urlparse(r.url).hostname or ""
            direct=bool(re.search(r"firmy\.cz/(?:detail|company|neoverena-firma)/\d+|zivefirmy\.cz/[^?]+_f\d+|ekatalog\.cz/firma/\d+",r.url))
            title_ok=bool(tokens and (any(t in norm(title) for t in tokens[:2]) if direct else all(t in norm(title) for t in tokens[:2])))
            candidates=[]
            def add(v,kind,lic=""):
                if not isinstance(v,str):return
                v=urljoin(r.url,v)
                if v.startswith("https://") and clean(v):candidates.append((v,kind,lic))
            def walk(v):
                if isinstance(v,dict):
                    typ=str(v.get("@type","")).lower();n=norm(v.get("name",""))
                    if "imageobject" in typ and (title_ok or (tokens and all(t in n for t in tokens[:2]))):
                        add(v.get("contentUrl") or v.get("url"),"ImageObject",str(v.get("license","")))
                    if title_ok and any(t in typ for t in ["localbusiness","organization","professionalservice","homeandconstructionbusiness","generalcontractor","store","plumber","roofingcontractor","automotivebusiness","dentist"]):
                        if not n or any(t in n for t in tokens[:2]):
                            for k in ("image","photo"):
                                a=v.get(k,[])
                                for q in a if isinstance(a,list) else [a]:
                                    if isinstance(q,str):add(q,"business image")
                                    elif isinstance(q,dict):add(q.get("contentUrl") or q.get("url"),"business image",str(q.get("license","")))
                    for a in v.values():walk(a)
                elif isinstance(v,list):
                    for a in v:walk(a)
            for el in soup.select('script[type="application/ld+json"]'):
                try:walk(json.loads(el.string or el.get_text()))
                except Exception:pass
            if title_ok:
                for el in soup.select("img"):
                    a=norm(el.get("alt",""));v=el.get("data-src") or el.get("src")
                    if not v:continue
                    if (tokens and all(t in a for t in tokens[:2])) or (direct and "fotografie" in a and "firmy" in a):
                        add(v,"matching image alt")
                for el in soup.select('meta[property="og:image"],meta[name="twitter:image"]'):
                    add(el.get("content"),"profile cover candidate")
            result["sources_checked"].append({"url":u,"status":r.status_code,"identity_match":title_ok,"found":len(candidates)})
            for v,kind,lic in list(dict.fromkeys(candidates))[:8]:
                if any(c["image"]==v for c in found):continue
                try:
                    ir=get(v)
                    if len(ir.content)>15000000:continue
                    im=ImageOps.exif_transpose(Image.open(io.BytesIO(ir.content)))
                    w,h=im.size
                    if w<650 or h<420:continue
                    found.append({"image":v,"source":u,"kind":kind,"width":w,"height":h,"sha256":hashlib.sha256(ir.content).hexdigest(),"license_claim":lic,"decision":"REVIEW_REQUIRED"})
                    if len(found)>=4:break
                except Exception:pass
            if len(found)>=4:break
        except Exception as e:result["sources_checked"].append({"url":u,"error":str(e)[:160]})
    result["candidates"]=found
    return result
rows=json.loads(Path(".github/alik7-photo-sources.json").read_text())
assert len(rows)==87 and len({x["slug"] for x in rows})==87
with ThreadPoolExecutor(max_workers=12) as pool:out=list(pool.map(scan,rows))
# Drop duplicates across companies; do not identify a directory-wide image as a business photo.
owners={}
for x in out:
    for c in x["candidates"]:owners.setdefault(c["sha256"],set()).add(x["id"])
for x in out:
    x["candidates"]=[c for c in x["candidates"] if len(owners[c["sha256"]])==1]
    x["candidate_status"]="FOUND_NEEDS_VISUAL_AND_RIGHTS_REVIEW" if x["candidates"] else "NO_VERIFIED_CANDIDATE"
    print("PHOTO_REVIEW",x["id"],len(x["candidates"]),x["candidate_status"],flush=True)
Path(".github/alik7-photo-candidates.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
# Improve the actual hero placement of the four existing individual proposals; preserve design identities and captions.
# Existing licensed images remain clearly illustrative, not company photographs.
for x in rows:
    d=ROOT/x["slug"];p=d/"index.html"
    assert p.exists()
    t=p.read_text()
    if x["id"] in {"A7-002","A7-003","A7-004","A7-005"}:
        soup=BeautifulSoup(t,"html.parser");hero=soup.select_one(".hero")
        assert hero and hero.select_one("img")
        # Lift the figure and content into an edge-to-edge image section, even where an outer wrapper constrained width.
        hero["class"]=list(hero.get("class",[]))+["photo-hero-wide"]
        img=hero.select_one("img");img["class"]=list(img.get("class",[]))+["wide-photo"]
        for el in soup.select('link[rel="stylesheet"]'):
            if "design.css" in el.get("href",""):el["href"]="design.css?v=3"
        t=str(soup)
        css=d/"design.css";orig=css.read_text()
        align={"A7-002":"flex-start","A7-003":"flex-start","A7-004":"center","A7-005":"flex-end"}[x["id"]]
        textalign="center" if x["id"]=="A7-004" else "left"
        css.write_text(orig+"\n/* hero photo review v3 */\n"+"""
.photo-hero-wide{position:relative!important;isolation:isolate!important;width:100vw!important;max-width:none!important;margin-left:calc(50% - 50vw)!important;margin-right:calc(50% - 50vw)!important;display:flex!important;flex-direction:column!important;justify-content:center!important;align-items:ALIGN!important;min-height:clamp(580px,78vh,810px)!important;padding:clamp(55px,7vw,100px) max(6vw,24px) 90px!important;gap:0!important;color:#fff!important;background:#202624!important;overflow:hidden!important;text-align:TEXTALIGN!important}
.photo-hero-wide>figure,.photo-hero-wide figure{position:absolute!important;inset:0!important;height:100%!important;width:100%!important;max-width:none!important;min-height:0!important;border:0!important;z-index:-2!important;margin:0!important;padding:0!important}
.photo-hero-wide img.wide-photo{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;max-height:none!important;object-fit:cover!important;object-position:center!important}
.photo-hero-wide:after{content:'';position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,rgba(8,16,14,.86),rgba(8,16,14,.58) 48%,rgba(8,16,14,.17))}
.photo-hero-wide .wrap{width:100%!important;max-width:none!important;margin:0!important}
.photo-hero-wide .hero-copy{position:relative!important;padding:0!important;max-width:760px!important;margin:0!important;text-align:TEXTALIGN!important}
.photo-hero-wide .hero-copy h1,.photo-hero-wide .hero-copy p,.photo-hero-wide .kicker{color:#fff!important}
.photo-hero-wide .hero-copy h1{font-size:clamp(2.7rem,6.1vw,6.2rem)!important}
.photo-hero-wide .hero-copy p{max-width:570px}
.photo-hero-wide .caption{left:0!important;right:0!important;bottom:0!important;width:100%!important;z-index:3!important;background:#17201bea!important;color:#fff!important;font-size:12px!important;padding:9px 5%!important;text-align:right!important}
.photo-hero-wide .caption a{color:white!important}
@media(max-width:760px){.photo-hero-wide{min-height:620px!important;justify-content:flex-end!important;padding:32px 5% 110px!important;align-items:flex-start!important;text-align:left!important}.photo-hero-wide .hero-copy{text-align:left!important}.photo-hero-wide:after{background:linear-gradient(0deg,#101b18f2,#101b1890 65%,#101b1829)!important}.photo-hero-wide .caption{font-size:10px!important;text-align:left!important}.photo-hero-wide .hero-copy h1{font-size:clamp(2.5rem,10vw,4.2rem)!important}}
""".replace("ALIGN",align).replace("TEXTALIGN",textalign))
        # Revision marker for public verification.
        t=t.replace("alik7-20261213-v2-individual","alik7-20261213-v3-hero")
    # Provide source navigation, not a copy of unlicensed photographs, only where identity matches.
    a=next((v["url"] for v in next(y for y in out if y["id"]==x["id"])["sources_checked"] if v.get("identity_match") and ("firmy.cz/" in v["url"] or "zivefirmy.cz/" in v["url"])),None)
    if a and 'class="media-source-review"' not in t:
        panel='<section class="media-source-review" style="padding:24px max(5%,24px);border-bottom:1px solid currentColor"><div style="max-width:1240px;margin:auto"><strong>Fotografie a reference</strong> · <a href="'+html.escape(a,quote=True)+'" target="_blank" rel="noopener noreferrer">Otevřít veřejný profil firmy ↗</a></div></section>'
        t=t.replace("</main>",panel+"</main>",1)
    if t!=p.read_text():p.write_text(t)
print("SUMMARY",len(out),sum(bool(x["candidates"]) for x in out),sum(len(x["candidates"]) for x in out),flush=True)
