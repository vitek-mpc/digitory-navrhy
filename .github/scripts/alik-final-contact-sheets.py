from PIL import Image,ImageOps,ImageDraw
from pathlib import Path
from math import ceil
src=Path("/tmp/alik-final-report")
dst=Path(".github/alik-final-contact-sheets");dst.mkdir(exist_ok=True)
for width in (1440,390):
    images=sorted(src.glob(f"*-{width}.png"))
    assert len(images)==65,(width,len(images))
    cols=4 if width==1440 else 6
    cw,ch=(350,250) if width==1440 else (180,380)
    batch=cols*3
    for start in range(0,len(images),batch):
        group=images[start:start+batch]
        canvas=Image.new("RGB",(cols*cw,ceil(len(group)/cols)*ch),"#e4e6e5");draw=ImageDraw.Draw(canvas)
        for i,p in enumerate(group):
            x=(i%cols)*cw;y=(i//cols)*ch
            im=Image.open(p).convert("RGB")
            im.thumbnail((cw-12,ch-24))
            canvas.paste(im,(x+(cw-im.width)//2,y+5))
            draw.text((x+7,y+ch-18),p.stem[:43],fill="#222222")
        canvas.save(dst/f"{width}-{start//batch+1}.jpg",quality=80,optimize=True)
print("CONTACT_SHEETS",len(list(dst.glob("*.jpg"))))
