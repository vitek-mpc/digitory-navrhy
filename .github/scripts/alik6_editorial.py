from html import escape
import re
from urllib.parse import quote
def e(s):return escape(str(s),quote=True)
FEATURES={"akce":"Akce a oslavy","objednavky":"Objednávky","rozvoz":"Rozvoz","rezervace":"Rezervace","poukazy":"Dárkové poukazy","pobyty":"Pobyty"}
HEADS={
"070":"Kouzlo, které si můžete vychutnat.","061":"Velký sál. Ještě větší okamžiky.","062":"Slavnostní tabule i sladká tečka.","064":"Dorty a makronky pro vaše chvíle.","066":"Dobrá chuť bez lepku.","022":"Obědy, které přijedou za vámi.","037":"Svatební den u Domašínské brány.","047":"Sejděte se u Netopýra.","048":"Oběd, oslava i setkání u Zvona.","055":"Od rodinného oběda k velké akci.","056":"Společné chvíle u Pstruha.","038":"Na Vinici začíná vaše oslava.","053":"Z Kovárny až na vaše akce.","057":"Domácí kuchyně v srdci Brna.","067":"Sladká tečka vašich oslav.","068":"Malé zrnko velké radosti.","076":"Místo, kde se potkáváme.","016":"Vychutnejte si každý detail.","019":"Dobré jídlo pro každý okamžik.","023":"Společně u stolu ve Stachách.","025":"Prostor pro vaše velké chvíle.","032":"Káva, nápady a setkání.","033":"Sejdeme se pod Kaštany.","034":"Místo pro výjimečné okamžiky.","035":"Nové místo pro vaše setkání.","043":"Pohostinnost klášterského hostince.","052":"Poctivé chvíle u společného stolu.","069":"Káva, kultura a sladké chvíle.","001":"Od prvního přípitku po poslední tanec.","014":"Společné chvíle s dobrou chutí.","018":"Váš výjimečný den na ostrově.","026":"Oběd i slavnostní příležitost.","029":"Káva a kočičí společnost.","041":"Zastavte se pod hradem.","049":"Domácí kuchyně pro vaše setkání.","071":"Chvíle pohody pro celou rodinu.","075":"Pozvěte své blízké ke stolu.","007":"Výjimečné chvíle v prostředí farmy.","017":"Setkání, která mají své kouzlo.","039":"Oběd i oslava na jednom místě.","008":"Dobré jídlo a chvíle na delší pobyt.","010":"Užijte si čas u společného stolu.","042":"Chvíle, které nás spojují.","044":"Zastávka, která stojí za to.","045":"Společný stůl pro vaše nejbližší.","059":"Výjimečné příležitosti u zámku.","002":"Sál plný dobrých okamžiků.","005":"Sladké radosti pro každý den.","009":"Na chvíli blíž přírodě.","011":"Zastavte se. Zůstaňte déle.","013":"Prostor, kde vznikají vzpomínky.","020":"Káva a chvíle, které patří vám.","073":"Splňte si svůj kočičí sen.","078":"Sezonní dobroty na objednávku.","021":"Kultura u dobrého stolu.","006":"Dobré jídlo pro výjimečné hosty.","027":"Setkejte se v srdci obce.","054":"Hudba, jídlo a společné zážitky.","015":"Vaše oslavy na jednom místě.","030":"Každý den něco dobrého.","050":"Pohostinnost, která spojuje.","079":"Oběd jednoduše a s chutí.","003":"Dobré jídlo, společný čas.","012":"Místo pro vaše oslavy.","077":"Na čerstvém vzduchu chutná nejlépe."
}
def render(p,s,hero):
    id,name,city,email,phone,sector,services,fs,group,base,pic,btn,form=p
    def url(t):return base+(t+"/" if t else "")
    def heading(k,t,desc=""):return f'<div class="ed-heading"><span class="overline">{e(k)}</span><h2>{e(t)}</h2>{f"<p>{e(desc)}</p>" if desc else ""}</div>'
    def label(t):return f'<span class="ed-label">{e(t)}</span>'
    def img(i=1,w=1200):return pic(i,"ed-image",w)
    def photo(i=1,w=1200):return f'<figure class="ed-photo">{img(i,w)}<figcaption>Ilustrační fotografie · inspirace</figcaption></figure>'
    def area(t,body,cls=""):return f'<section class="ed-section {cls}"><div class="shell">{t}{body}</div></section>'
    def intro(k,t,d,i=1):return f'<section class="ed-mast"><div class="shell ed-mast-grid"><div><a class="ed-bread" href="{base}">Úvod / {e(k)}</a>{label(name+" · "+city)}<h1>{e(t)}</h1><p>{e(d)}</p></div>{photo(i,1200)}</div></section>'
    def simple(k,t,d):return f'<section class="ed-simple"><div class="shell"><a class="ed-bread" href="{base}">Úvod / {e(k)}</a>{label(city)}<h1>{e(t)}</h1><p>{e(d)}</p></div></section>'
    def listrows(items):return '<div class="ed-list">'+''.join(f'<div><span class="ed-num">{i+1:02}</span><h3>{e(x)}</h3><span>{e(y)}</span></div>' for i,(x,y) in enumerate(items))+'</div>'
    def tiles(items):return '<div class="ed-tiles">'+''.join(f'<article>{label(str(i+1).zfill(2))}<h3>{e(x)}</h3><p>{e(y)}</p></article>' for i,(x,y) in enumerate(items))+'</div>'
    def banner(t,d,target="kontakt",cta="Domluvit podrobnosti"):return f'<section class="ed-banner"><div class="shell ed-banner-inner"><div>{label(name)}<h2>{e(t)}</h2><p>{e(d)}</p></div>{btn(target,cta)}</div></section>'
    def steps(items):return '<ol class="ed-steps">'+''.join(f'<li><span>{i+1:02}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></li>' for i,(t,d) in enumerate(items))+'</ol>'
    def inquiry(title,kind):return form(title,kind)
    def contactlinks():return f'<div class="ed-direct"><a href="tel:{e(phone)}"><small>Telefon</small><strong>{e(phone)}</strong> ↗</a><a href="mailto:{e(email)}"><small>E-mail</small><strong>{e(email)}</strong> ↗</a></div>'
    def route():return f'<a class="ed-link" href="https://www.google.com/maps/search/?api=1&amp;query={quote(name+" "+city)}" target="_blank" rel="noopener noreferrer">Najít na mapě ↗</a>'
    def service_desc(x):
        l=x.lower()
        for pat,desc in [
         ("svat|hostin|oslav|raut","Proberte počet hostů, termín a podobu občerstvení."),
         ("dort|makron|koláč|pralin|cukrář","Upřesněte příchuť, množství a datum vyzvednutí."),
         ("rozvoz|stravování|menu","Zjistěte aktuální nabídku, způsob objednání a dostupnost."),
         ("workshop|školen|seminář|konferenc","Domluvte program, termín a počet účastníků."),
         ("ubytování|pobyt","Ověřte volný termín, kapacitu a podmínky pobytu."),
         ("koncert|kvíz|kulturn|tematick","Na termíny a program se zeptejte přímo."),
         ("poukaz","Ověřte hodnotu, platnost a předání poukazu."),
         ("hernič|kočičí","Zeptejte se na pravidla návštěvy a dostupnost."),
         ("catering","Domluvte rozsah občerstvení, místo a počet hostů.")]:
            if re.search(pat,l):return desc
        return "Aktuální nabídku a podmínky potvrzuje provozovna."
    if s=="":
        hero=hero.replace(re.search(r"<h1>.*?</h1>",hero).group(0),f'<h1>{e(HEADS[id])}</h1>',1)
        links='<div class="ed-action-grid">'+''.join(f'<a href="{url(f)}">{label(str(i+1).zfill(2))}<h3>{e(FEATURES[f])}</h3><span>Prozkoumat ↗</span></a>' for i,f in enumerate(fs))+'</div>'
        return hero+area(heading("01 / Nabídka","Co u nás najdete."),listrows([(x,service_desc(x)) for x in services]),"ed-paper")+area("",f'<div class="ed-story-grid">{photo(1)}<div>{heading("02 / Na návštěvě",HEADS[id],sector)}<p class="ed-prose">V lokalitě {e(city)}. Ať plánujete krátkou návštěvu nebo zvláštní příležitost, začněte výběrem z nabídky.</p>{btn("o-nas","Poznat podnik")}</div></div>')+area(heading("03 / Prakticky","Naplánujte si vlastní návštěvu."),links)+banner("Těšíme se na společné chvíle.","Podmínky a dostupnost ověřte přímo u provozovny.")
    if s=="nabidka":
        title={"sweet":"Sladký katalog.","cafe":"Co si vychutnáte.","food":"Nabídka u společného stolu."}[group]
        cards='<div class="ed-catalog">'+''.join(f'<article>{photo(i%2+1,720)}<div>{label("Kategorie "+str(i+1).zfill(2))}<h3>{e(x)}</h3><p>{e(service_desc(x))}</p><a class="ed-link" href="{url("kontakt")}">Zjistit aktuální nabídku ↗</a></div></article>' for i,x in enumerate(services))+'</div>'
        body=cards if group=="sweet" else '<div class="ed-menu-grid"><div>'+listrows([(x,service_desc(x)) for x in services])+'</div>'+photo(2)+'</div>'
        return simple("Nabídka",title,sector)+area(heading("Přehled sortimentu","Vyberte si podle chuti."),body,"ed-paper")+area(heading("Aktuální informace","Co potřebujete vědět."),tiles([("Dostupnost","Nabídka se může měnit podle dne a sezony."),("Cena","Aktuální ceny a konkrétní položky sdělí provozovna."),("Objednávka","Podrobnosti ověřte před návštěvou.")]))+banner("Máte chuť na něco konkrétního?","Napište nebo zavolejte a ověřte aktuální nabídku.")
    if s=="o-nas":
        body=f'<div class="ed-about-grid"><div>{label("Místo a zaměření")}<h2>{e(HEADS[id])}</h2><p class="ed-prose">{e(name)} · {e(city)}.</p><p class="ed-prose">{e(sector)}. Tady najdete přehled činností a možnosti, jak si naplánovat návštěvu.</p>{route()}</div>{photo(2)}</div>'
        return intro("O nás",name,sector,1)+area("",body,"ed-paper")+area(heading("Zaměření podniku","Co nás charakterizuje."),tiles([(x,service_desc(x)) for x in services]))+area(heading("Lokalita","Kde se potkáme."),f'<div class="ed-location"><div>{label("Místo")}<h3>{e(city)}</h3>{route()}</div>{contactlinks()}</div>')+banner("Poznejte nás osobně.","Využijte přímé kontakty pro domluvu návštěvy.")
    if s=="kontakt":
        return simple("Kontakt","Pojďme se domluvit.",name+" · "+city)+area("",f'<div class="ed-contact-layout"><div>{heading("Přímé spojení","Všechny kontakty na jednom místě.")}{contactlinks()}<div class="ed-location-mini">{label("Lokalita")}<h3>{e(city)}</h3>{route()}</div></div>{inquiry("Napište nám","")}</div>',"ed-paper")+area(heading("Rychlé odkazy","Co chcete vyřešit?"),'<div class="ed-action-grid">'+''.join(f'<a href="{url(f)}"><h3>{e(FEATURES[f])}</h3><span>Otevřít ↗</span></a>' for f in fs)+'</div>')
    if s=="akce":
        relevant=[x for x in services if re.search("svat|oslav|akce|catering|raut|sál|hostin|seminář|event|koncert|workshop|kvíz|skupin|školen|salonek|konferenc|ples|večír|pronájem",x,re.I)] or services
        special={"061":"Sál pro 350 osob","055":"Akce až pro 200 osob","032":"Workshopová místnost pro 12–18 osob"}.get(id)
        info=f'<div class="ed-highlight">{label("Kapacita podle podkladů")}<h3>{e(special)}</h3><p>Konkrétní uspořádání a dostupnost potvrzuje provozovatel.</p></div>' if special else ""
        return intro("Akce a oslavy","Váš den, vaše příležitost.","Prozkoumejte možnosti: "+", ".join(relevant)+".",2)+area(heading("Příležitosti","Vyberte si formát setkání."),'<div class="ed-event-grid">'+''.join(f'<article>{photo(i%2+1,800)}<div>{label("Příležitost "+str(i+1))}<h3>{e(x)}</h3><p>{e(service_desc(x))}</p></div></article>' for i,x in enumerate(relevant))+'</div>'+info,"ed-paper")+area(heading("Jak naplánovat akci","Od nápadu k domluvě."),steps([("Vyberte termín","Uveďte datum a typ příležitosti."),("Upřesněte počet hostů","Popište požadované občerstvení a uspořádání."),("Domluvte podmínky","Provozovatel potvrdí dostupnost a cenu.")]))+area("",f'<div class="ed-form-wide">{inquiry("Poptat akci","akce")}</div>',"ed-paper")
    if s=="objednavky":
        relevant=[x for x in services if re.search("dort|cukrář|makron|koláč|pralin|box|sezon|sezón|předobjednáv|dezert|pekár",x,re.I)] or services
        return intro("Objednávky","Připravte objednávku na míru.",", ".join(relevant)+".",1)+area(heading("Katalog","Co chcete objednat?"),'<div class="ed-catalog">'+''.join(f'<article>{photo(i%2+1,700)}<div><h3>{e(x)}</h3><p>Domluvte množství, požadovaný termín a případné zvláštní přání.</p><a class="ed-link" href="#objednat">Poptat ↗</a></div></article>' for i,x in enumerate(relevant))+'</div>',"ed-paper")+area(heading("Jak objednat","Tři jednoduché kroky."),steps([("Zvolte produkt","Popište, co si přejete objednat."),("Uveďte množství a termín","Přidejte případné požadavky na složení."),("Potvrďte s provozovnou","Dostupnost a cenu potvrdí přímo výrobce.")]))+area("",f'<div id="objednat" class="ed-form-wide">{inquiry("Připravit objednávku","objednavky")}</div>',"ed-paper")
    if s=="rozvoz":
        return simple("Rozvoz","Oběd bez zbytečného čekání.",sector)+area(heading("Nabídka","Objednávky a stravování."),'<div class="ed-menu-grid">'+listrows([(x,service_desc(x)) for x in services])+photo(1)+'</div>',"ed-paper")+area(heading("Postup","Jak se domluvit na objednávce."),steps([("Ověřte menu","Zeptejte se na aktuální položky a ceny."),("Zvolte způsob předání","Upřesněte místo rozvozu nebo vyzvednutí."),("Nechte objednávku potvrdit","Čas, oblast rozvozu a poplatek potvrdí provozovna.")]))+area("",f'<div class="ed-form-wide">{inquiry("Poptat rozvoz","rozvoz")}</div>',"ed-paper")
    if s=="rezervace":
        branch=('<div class="ed-branches"><article><h3>Ostrava</h3><p>Vyberte pobočku v poptávce.</p></article><article><h3>Olomouc</h3><p>Vyberte pobočku v poptávce.</p></article></div>' if id=="070" else "")
        return intro("Rezervace","Najděte si čas na návštěvu.",name+" · "+city,2)+area(heading("Před návštěvou","Vyberte si, co potřebujete."),branch+tiles([("Termín","Zvolte datum a počet osob."),("Potvrzení","Rezervace platí až po potvrzení provozovnou."),("Změny","Při změně termínu využijte přímý kontakt.")])+contactlinks(),"ed-paper")+area("",f'<div class="ed-form-wide">{inquiry("Nezávazná rezervace","rezervace")}</div>')
    if s=="poukazy":
        return simple("Dárkové poukazy","Darujte zážitek.",name+" · "+city)+area("",f'<div class="ed-gift-grid"><div class="ed-gift"><span>GIFT / DÁRKOVÝ POUKAZ</span><strong>{e(name)}</strong><small>Grafická ukázka · bez nominální hodnoty</small></div><div>{heading("Dárek","Poukaz podle vašich představ.","Ověřte hodnotu, platnost, předání a podmínky využití.")}{btn("kontakt","Ověřit nabídku")}</div></div>',"ed-paper")+area("",f'<div class="ed-form-wide">{inquiry("Dotaz na poukaz","poukazy")}</div>')
    if s=="pobyty":
        return intro("Pobyty","Zůstaňte o chvíli déle.",sector,2)+area(heading("Naplánujte pobyt","Co potřebujete pro domluvu."),tiles([("Příjezd a odjezd","Uveďte plánovaný termín pobytu."),("Počet hostů","Upřesněte počet osob a případné požadavky skupiny."),("Stravování","Zjistěte možnosti stravování a další podmínky.")]),"ed-paper")+area("",f'<div class="ed-form-wide">{inquiry("Poptat pobyt","pobyty")}</div>')+banner("Máte speciální požadavek?","Spojte se přímo s provozovatelem.")
    raise ValueError(s)
