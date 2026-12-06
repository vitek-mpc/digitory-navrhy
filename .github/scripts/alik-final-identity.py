from pathlib import Path
from urllib.parse import urljoin,urlparse
from concurrent.futures import ThreadPoolExecutor
import requests,re,json,io,html,hashlib
from bs4 import BeautifulSoup
from PIL import Image,ImageOps
BASE=Path("2026-11-25-elite")
report=json.load(open(".github/alik-final-photo-report.json"))
cfg=json.load(open(".github/alik-final-designs.json"))
alt=json.load(open(".github/alik-final-alternatives.json"))
basecss=(BASE/"studio-2026.css").read_text()
headers={"User-Agent":"Mozilla/5.0 (compatible; Digitory preview QA)"}
def get(url):
    r=requests.get(url,headers=headers,timeout=12);r.raise_for_status();return r
def validate(url):
    if urlparse(url).scheme!="https":return None
    r=get(url)
    if len(r.content)>20_000_000:return None
    im=ImageOps.exif_transpose(Image.open(io.BytesIO(r.content))).convert("RGB")
    if min(im.size)<420 or max(im.size)<650:return None
    im.thumbnail((1800,1500));out=io.BytesIO();im.save(out,format="JPEG",quality=88,optimize=True)
    return out.getvalue(),im.size
def find(v):
    code=v["id"]
    for source in alt.get(code,[]):
        try:
            soup=BeautifulSoup(get(source).text,"html.parser")
            urls=[urljoin(source,x["content"]) for x in soup.select('meta[property="og:image"][content],meta[name="twitter:image"][content]')]
            # For mirrors of the business's own social profile use labelled post images; not general catalog imagery.
            if "restaurants10.com" in source or "findglocal.com" in source:
                for x in soup.select("img[src],img[data-src]"):
                    a=x.get("alt","")
                    if ("photo" in a.lower() or "fotog" in a.lower() or "post" in a.lower()) and not re.search("logo|avatar",a,re.I):
                        urls.append(urljoin(source,x.get("data-src") or x.get("src")))
            for u in list(dict.fromkeys(urls)):
                if re.search(r"logo|placeholder|default|avatar|favicon|sprite",u,re.I):continue
                try:
                    b=validate(u)
                    if b:return (code,u,source,b)
                except Exception:pass
        except Exception as e:print("ALT_SOURCE",code,str(e)[:100])
    return None
missing=[x for x in report if x["status"]!="source-associated"]
with ThreadPoolExecutor(max_workers=6) as ex:found=list(ex.map(find,missing))
hashes={v.get("sha256") for v in report if v["status"]=="source-associated"}
for result in found:
    if not result:continue
    code,u,source,(bits,size)=result
    sha=hashlib.sha256(bits).hexdigest()
    if sha in hashes:continue
    hashes.add(sha)
    d=next(x for x in BASE.iterdir() if x.is_dir() and x.name.endswith("-"+code))
    (d/"media").mkdir(exist_ok=True)
    (d/"media/hero.jpg").write_bytes(bits)
    src="/"+BASE.name+"/"+d.name+"/media/hero.jpg"
    for p in d.rglob("index.html"):
        text=p.read_text();m=re.search(r'class="hero-photo" src="([^"]+)"',text)
        if not m:continue
        old=m.group(1)
        text=text.replace('class="hero-photo" src="'+old+'"','class="hero-photo" src="'+src+'"')
        label='<small class="photo-credit"><a href="'+html.escape(source,quote=True)+'" target="_blank" rel="noopener">Foto: veřejný profil podniku · zdroj</a></small>'
        text=re.sub(r'<small class="photo-credit">.*?</small>',lambda m:label,text,count=1,flags=re.S)
        text=text.replace('src="'+old+'" alt="Ilustrační fotografie · Unsplash"','src="'+src+'" alt="Fotografie z veřejného profilu podniku"')
        text=text.replace("Fotografie jsou ilustrační.","Úvodní snímek je z veřejného zdroje; další mohou být ilustrační.")
        p.write_text(text)
    v=next(x for x in report if x["id"]==code)
    v.update(status="source-associated",dir=d.name,source=source,image=u,kind="metadata alternativního profilu",size=size,sha256=sha)
Path(".github/alik-final-photo-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print("PHOTO_FINAL",sum(x["status"]=="source-associated" for x in report),[x["id"] for x in report if x["status"]!="source-associated"],flush=True)
signature_css="""
.signature{padding:clamp(58px,7vw,100px) 0;color:var(--ink);background:var(--panel)}.signature .shell{display:grid;grid-template-columns:1fr 1.15fr;gap:clamp(24px,6vw,90px);align-items:center}.signature h2{margin-bottom:20px}.signature .eyebrow{letter-spacing:.13em}.sig-items{display:grid;gap:10px}.sig-item{display:flex;gap:14px;align-items:center;padding:20px;border:1px solid color-mix(in srgb,var(--ink) 24%,transparent);font-weight:700;background:var(--bg)}.sig-item strong{display:block;font:600 clamp(20px,3vw,30px)/1.15 var(--display),Georgia,serif}.sig-num{font-size:12px;min-width:24px;opacity:.8}.sig-caption{font-size:13px;margin:12px 0 0}.signature .btn{margin-top:24px}.sig-capacity .sig-items{grid-template-columns:repeat(2,minmax(0,1fr))}.sig-capacity .sig-item{min-height:130px;flex-direction:column;justify-content:center;align-items:flex-start}.sig-capacity .sig-item strong{font-size:clamp(25px,3.8vw,48px)}.sig-menu .sig-item{background:transparent;border:0;border-bottom:1px solid var(--ink);padding:17px 0}.sig-menu .sig-num{display:none}.sig-order .sig-item{border-radius:100px;padding:20px 28px}.sig-program .sig-item{border-left:4px solid var(--accent)}.sig-delivery .sig-item{display:grid;grid-template-columns:34px 1fr}.sig-delivery .sig-num{border:1px solid var(--ink);border-radius:50%;width:32px;height:32px;display:grid;place-items:center}.sig-occasion .shell{grid-template-columns:1fr}.sig-occasion .sig-items{grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr))}.sig-occasion .sig-item{min-height:125px;display:flex;flex-direction:column;align-items:flex-start;justify-content:space-between}.sig-lodge .signature-intro{max-width:550px}.sig-lodge .sig-item{border:0;border-bottom:1px solid var(--ink);background:transparent}.sig-magic .shell{grid-template-columns:1fr}.sig-magic .signature-intro{text-align:center}.sig-magic .sig-items{grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr))}.sig-magic .sig-item{min-height:125px;display:grid;place-items:center;text-align:center;border-radius:4px}.sig-magic .sig-num{display:none}@media(max-width:760px){.signature .shell{grid-template-columns:1fr;gap:25px}.sig-capacity .sig-items{grid-template-columns:1fr 1fr}.sig-capacity .sig-item{min-height:100px}.sig-capacity .sig-item strong{font-size:24px}}@media(max-width:370px){.sig-capacity .sig-items{grid-template-columns:1fr}}"""
layoutcss={
"magic":".hero:not(.subhero) .hero-copy{max-width:1000px;text-align:center;margin:auto}.hero:not(.subhero) p{margin-inline:auto}.hero:not(.subhero) .actions{justify-content:center}.hero:not(.subhero):after{background:radial-gradient(ellipse at center,#070b08b5 0,#070b0885 48%,#070b08cb 100%)}.brand{text-transform:uppercase;letter-spacing:.10em}.service{border-radius:4px;box-shadow:0 12px 32px #0001}",
"capacity":".hero:not(.subhero) .hero-copy{max-width:800px}.hero:not(.subhero) h1{font-size:clamp(3rem,7.2vw,7.2rem)}.service{border-left:4px solid var(--accent)}.services{grid-template-columns:repeat(2,minmax(0,1fr))}.service h3{margin-top:12px}@media(max-width:760px){.services{grid-template-columns:1fr}}",
"occasion":".hero:not(.subhero) .hero-copy{max-width:820px}.hero:not(.subhero) .hero-content{padding-top:120px;padding-bottom:130px}.service{background:transparent;border:0;border-top:1px solid var(--ink);padding:28px 8px}.service:last-child{border-right:0!important}.head{grid-template-columns:1fr}.head p{max-width:660px}.split img{border-radius:2px}.brand{font-weight:600}",
"order":".hero:not(.subhero) .hero-copy{max-width:680px}.hero:not(.subhero) h1{font-size:clamp(3.2rem,7vw,6.6rem)}.btn{border-radius:40px}.service{border-radius:20px}.form{border-radius:24px}.split img{border-radius:24px}.service h3{font-size:clamp(1.7rem,3vw,2.4rem)}",
"menu":".hero:not(.subhero){min-height:clamp(570px,79svh,810px)}.hero:not(.subhero) .hero-copy{max-width:740px}.services{display:block}.service{display:grid;grid-template-columns:1fr auto;align-items:center;gap:30px;min-height:0;border:0;border-top:1px solid var(--ink);background:transparent;padding:24px 0;border-radius:0!important}.service h3{margin:8px 0}.service a{margin:0}.service:last-child{border-bottom:1px solid var(--ink)}@media(max-width:760px){.service{grid-template-columns:1fr;gap:10px}}",
"delivery":".hero:not(.subhero) .hero-copy{max-width:780px}.hero:not(.subhero) h1{letter-spacing:-.06em}.service{border:0;border-top:5px solid var(--accent);box-shadow:0 12px 25px #0001}.form{border:0;border-top:5px solid var(--accent)}.ribbon{border-bottom:0}.ribbon a{font-size:13px}",
"program":".hero:not(.subhero) .hero-copy{max-width:860px}.hero:not(.subhero) h1{font-size:clamp(3rem,7.2vw,6.8rem)}.service{border:0;border-bottom:2px solid var(--accent);padding:30px}.services{gap:20px}.signature{border-bottom:1px solid var(--accent)}",
"lodge":".hero:not(.subhero) h1{font-size:clamp(3rem,7.3vw,7rem)}.hero:not(.subhero):after{background:linear-gradient(90deg,#091811e3,#0918119c 45%,#09181122)}.service{background:transparent;border:1px solid var(--ink);padding:28px}.split figure{background:var(--panel);padding:12px}.split img{border-radius:0}.brand{letter-spacing:-.035em}"
}
# Generate independent style files; keep all shared CSS logic local to each concept.
dirs=sorted(p for p in BASE.iterdir() if p.is_dir() and (p/"index.html").exists())
assert len(dirs)==len(cfg)==65
for d in dirs:
    code=d.name[-3:];c=cfg[code];layout=c["layout"]
    soup=BeautifulSoup((d/"index.html").read_text(),"html.parser")
    style=soup.select_one("style").get_text()
    font=re.search(r'--display:"([^"]+)"',style).group(1)
    per=":root{--bg:"+c["bg"]+";--panel:"+c["panel"]+";--ink:"+c["ink"]+";--accent:"+c["accent"]+";--on:"+c["on"]+';--display:"'+font+'"}'
    # Color overrides after legacy per-page style. A stronger opaque mobile overlay protects text.
    localcss=basecss+"\n"+signature_css+"\n"+layoutcss[layout]+"\n"+per+"\n"+"""
@media(max-width:760px){.hero:not(.subhero):after{background:linear-gradient(90deg,#090a08d9,#090a0880),linear-gradient(0deg,#090a0899,transparent)!important}.hero:not(.subhero) h1{font-size:clamp(2.6rem,10vw,4.6rem)!important}.signature .shell{grid-template-columns:1fr}.hero-content{padding-top:80px!important;padding-bottom:100px!important}.subhero .hero-content{padding:55px 0!important}}
.photo-credit{max-width:82%;line-height:1.35}.hero .eyebrow{overflow-wrap:anywhere}.nav .btn{white-space:normal}.signature-intro h2{text-wrap:balance}
"""
    (d/"design.css").write_text(localcss)
    # Choose the matching service action from the original homepage.
    primary=soup.select_one(".hero .actions a")
    href=primary.get("href") if primary else "/"+BASE.name+"/"+d.name+"/kontakt/"
    label=primary.get_text(strip=True) if primary else "Kontakt"
    items="".join('<div class="sig-item"><span class="sig-num">'+str(i+1).zfill(2)+'</span><strong>'+html.escape(t)+'</strong></div>' for i,t in enumerate(c["items"]))
    section='<section class="signature sig-'+layout+'"><div class="shell"><div class="signature-intro"><span class="eyebrow">'+html.escape(c["kicker"])+'</span><h2>'+html.escape(c["title"])+'</h2><a class="btn" href="'+html.escape(href,quote=True)+'">'+html.escape(label)+'</a></div><div class="sig-items">'+items+'</div></div></section>'
    for p in d.rglob("index.html"):
        t=p.read_text()
        # Remove the old local palette (otherwise inline CSS would override the new palette).
        t=re.sub(r'<style>:root\{[^}]*\}',"<style>",t,count=1)
        t=t.replace("/"+BASE.name+"/studio-2026.css?v=1","/"+BASE.name+"/"+d.name+"/design.css?v=2")
        if p==d/"index.html":
            if 'class="signature ' not in t:
                t=t.replace("</section>", "</section>"+section,1)
        p.write_text(t)
print("DESIGN_SUMMARY",len(dirs),"independent styles",len(cfg),"custom service sections",flush=True)
