const catalog=[{"title": "Park Petra Bezruče", "path": "/park", "kind": "Ukázka", "hints": "Pod korunami stromů se projděte od kamenných oblouků k vodě."}, {"title": "Klimkovický zámek", "path": "/zamek", "kind": "Ukázka", "hints": "Na Lidické 1 se potkává historie města s dnešním sídlem radnice."}, {"title": "Lesní park", "path": "/les", "kind": "Ukázka", "hints": "Mezi stromy hledejte dřevěné sochy a herní prvky pro děti."}, {"title": "Kostel sv. Kateřiny", "path": "/kostel", "kind": "Ukázka", "hints": "Všimněte si nezvyklého zakončení věže kostela sv. Kateřiny Alexandrijské."}, {"title": "Sanatoria Klimkovice", "path": "/lazne", "kind": "Ukázka", "hints": "Prozkoumejte okolí lázeňského areálu nad městem."}, {"title": "Potřebuji vyřídit", "path": "/vyridit", "kind": "Ukázka", "hints": ""}, {"title": "Město a úřad", "path": "/urad", "kind": "Ukázka", "hints": ""}, {"title": "Život ve městě", "path": "/mesto", "kind": "Ukázka", "hints": ""}, {"title": "Vyhledávání", "path": "/hledat", "kind": "Ukázka", "hints": ""}, {"title": "Mapa webu", "path": "/mapa", "kind": "Ukázka", "hints": ""}, {"title": "Kontakty a úřední hodiny", "path": "/kontakty", "kind": "Ukázka", "hints": "Městský úřad Klimkovice · Lidická 1, 742 83 Klimkovice. V pondělí a ve středu od 8.00 do 11.30 a od 12.30 do 17.00."}, {"title": "Elektronická podatelna", "path": "/podatelna", "kind": "Ukázka", "hints": "Datová schránka města má identifikátor ximbfsi. Návrh webu nepřijímá žádná podání."}, {"title": "Místní poplatky", "path": "/poplatky", "kind": "Ukázka", "hints": "U plateb za odpady a psy si předem ověřte částku, účet i variabilní symbol u městského úřadu."}, {"title": "Ztráta variabilního symbolu", "path": "/variabilni-symbol", "kind": "Ukázka", "hints": "Před platbou zavolejte na městský úřad a požádejte o spojení se správcem příslušného poplatku. Domluvte si, jak bezpečně ověřit údaje k platbě."}, {"title": "Odpady a svoz", "path": "/odpady", "kind": "Ukázka", "hints": "Termín svozu pro svou ulici ověřte u města."}, {"title": "Matrika", "path": "/matrika", "kind": "Ukázka", "hints": "Potřebujete druhopis rodného, oddacího nebo úmrtního listu? Na matrice si ověřte, jaké doklady vzít s sebou."}, {"title": "Druhopisy matričních dokladů", "path": "/doklady", "kind": "Ukázka", "hints": "Před návštěvou matriky si domluvte způsob podání a převzetí dokladu. V návrhu nejsou úřední tiskopisy ke stažení."}, {"title": "Formuláře", "path": "/formulare", "kind": "Ukázka", "hints": "Ukázka členění podle agendy. Aktuální tiskopisy si vyžádejte u úřadu."}, {"title": "Usnesení města", "path": "/usneseni", "kind": "Ukázka", "hints": "Usnesení rady a zastupitelstva nejsou součástí tohoto veřejného návrhu."}, {"title": "Úřední deska", "path": "/deska", "kind": "Ukázka", "hints": "Tento návrh není elektronickou úřední deskou města. Neobsahuje skutečné písemnosti ani přílohy."}, {"title": "Soukromí a licence", "path": "/soukromi", "kind": "Ukázka", "hints": "Hledání probíhá v prohlížeči. Můj plán využívá místní úložiště a výběr můžete vymazat přímo v plánu. Hosting a server fotografií kis.mesto-klimkovice.cz při načtení získávají síťové údaje včetně IP adresy. Oprávnění pro ostrý provoz je nutné potvrdit."}, {"title": "Přístupnost", "path": "/pristupnost", "kind": "Ukázka", "hints": "Navigaci můžete ovládat klávesnicí. V hledání vyberte návrh šipkami a potvrďte Enterem. Toto je návrh bez posouzení shody."}, {"title": "Komentovaná prohlídka zámku", "path": "/akce/0", "kind": "Ukázka", "hints": "Ukázková akce pro vyzkoušení plánovače. Termín není skutečnou pozvánkou."}, {"title": "Procházka za sochami", "path": "/akce/1", "kind": "Ukázka", "hints": "Ukázková akce pro vyzkoušení plánovače. Termín není skutečnou pozvánkou."}, {"title": "Adventní koncert", "path": "/akce/2", "kind": "Ukázka", "hints": "Ukázková akce pro vyzkoušení plánovače. Termín není skutečnou pozvánkou."}, {"title": "Zimní vycházka", "path": "/akce/3", "kind": "Ukázka", "hints": "Ukázková akce pro vyzkoušení plánovače. Termín není skutečnou pozvánkou."}, {"title": "Sváteční procházka", "path": "/akce/4", "kind": "Ukázka", "hints": "Ukázková akce pro vyzkoušení plánovače. Termín není skutečnou pozvánkou."}, {"title": "Aktuality", "path": "/aktuality", "kind": "Ukázka", "hints": "Ukázkový výběr témat."}, {"title": "Kalendář akcí", "path": "/akce", "kind": "Ukázka", "hints": "Ukázkové termíny pro vyzkoušení plánovače."}, {"title": "Můj plán", "path": "/muj-plan", "kind": "Ukázka", "hints": ""}, {"title": "Objevte Klimkovice", "path": "/objevujte", "kind": "Ukázka", "hints": ""}];
function plan(){
(() => {
  const key = 'klimkovice.demo.v6'
  const byId = id => document.getElementById(id)
  const list = byId('list')
  const buttons = [...document.querySelectorAll('[data-save]')]
  const valid = item => item && /^\/[a-z0-9/-]+$/.test(item.url) && !item.url.startsWith('//') && typeof item.title === 'string'
  function load() {
    try {
      return (JSON.parse(localStorage.getItem(key)) || []).filter(valid)
    } catch { return [] }
  }
  let items = load()
  let timer
  function notify(message) {
    clearTimeout(timer)
    byId('feedback').textContent = message
    timer = setTimeout(() => byId('feedback').textContent = '', 3500)
  }
  function change(next, message) {
    try {
      if (next.length) localStorage.setItem(key,JSON.stringify(next))
      else localStorage.removeItem(key)
    } catch {
      notify('Pro uložení plánu povolte místní úložiště v prohlížeči.')
      return
    }
    items = next
    show()
    notify(message)
  }
  function element(tag,text) {
    const el = document.createElement(tag)
    el.textContent = text
    return el
  }
  function show() {
    byId('number').textContent = items.length
    byId('number').hidden = !items.length
    document.querySelector('.planlink').setAttribute('aria-label','Můj plán, počet položek ' + items.length)
    for (const b of buttons) {
      const active = items.some(item => item.url === b.dataset.save)
      b.hidden = false
      b.setAttribute('aria-pressed',String(active))
      const label = active ? 'Uloženo v plánu' : 'Uložit do plánu'
      b.querySelector('span').textContent = label
      b.setAttribute('aria-label',label + ' · ' + b.dataset.title)
      b.title = active ? 'Odebrat z plánu' : label
    }
    if (!list) return
    byId('empty').hidden = !!items.length
    byId('chosen').hidden = !items.length
    byId('ical').hidden = byId('timing').hidden = !items.some(i=>i.when)
    list.replaceChildren()
    items.forEach((item,index) => {
      const li = element('li','')
      const detail = element('div','')
      const link = element('a',item.title)
      link.href = '#'+item.url
      detail.append(link)
      if (item.when) {
        const d = new Date(item.when)
        detail.append(element('small',d.toLocaleString('cs-CZ',{dateStyle:'long',timeStyle:'short'}) + (item.venue ? ' · '+item.venue : '')))
      }
      li.append(detail)
      const controls = element('div','')
      for (const [offset,symbol,label] of [[-1,'↑','Posunout nahoru'],[1,'↓','Posunout dolů'],[0,'×','Odebrat']]) {
        const b = element('button',symbol)
        b.title = label
        b.setAttribute('aria-label',label+' · '+item.title)
        const dest = index + offset
        b.disabled = dest < 0 || dest >= items.length
        b.onclick = () => {
          const next = [...items]
          next.splice(index,1)
          if (offset) next.splice(dest,0,item)
          change(next,offset ? 'Pořadí změněno' : 'Položka odebrána')
          const target = list.children[Math.min(dest,items.length-1)]
          if (target) target.querySelector('a').focus()
          else byId('empty').querySelector('a').focus()
        }
        controls.append(b)
      }
      li.append(controls)
      list.append(li)
    })
  }
  for (const b of buttons) b.onclick = () => {
    const {save:url,title,when,venue} = b.dataset
    const exists = items.some(i=>i.url===url)
    change(exists ? items.filter(i=>i.url!==url) : [...items,{url,title,when,venue}], exists ? 'Odebráno z plánu' : 'Uloženo do Mého plánu')
  }
  show()
  function refresh(){items=load();show()}


  if (!list) return
  byId('clear').onclick = () => {
    if (confirm('Opravdu vymazat všechny položky plánu?')) change([],'Plán byl vymazán.')
  }
  byId('paper').onclick = () => window.print()
  byId('ical').onclick = () => {
    const escape = s => String(s).replace(/\\/g,'\\\\').replace(/\r\n?|\n/g,'\\n').replace(/[,;]/g,'\\$&')
    const stamp = new Date().toISOString().replace(/[-:]|\.\d+/g,'')
    const lines = ['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Klimkovice//Muj plan//CS']
    for (const i of items.filter(i=>/^\d{4}-\d\d-\d\dT\d\d:\d\d/.test(i.when))) {
      const start = i.when.slice(0,16).replace(/[-:]/g,'') + '00'
      lines.push('BEGIN:VEVENT','UID:'+i.url.slice(1).replaceAll('/','-')+'@klimkovice.local','DTSTAMP:'+stamp,'DTSTART;TZID=Europe/Prague:'+start,'SUMMARY:'+escape(i.title),'LOCATION:'+escape(i.venue||''),'END:VEVENT')
    }
    lines.push('END:VCALENDAR','')
    const folded = lines.map(line=>{
      let out='',length=0
      for (const ch of line) {
        const n=new TextEncoder().encode(ch).length
        if(length+n>74){out+='\r\n ';length=1}
        out+=ch
        length+=n
      }
      return out
    })
    const link = element('a','')
    link.href = URL.createObjectURL(new Blob([folded.join('\r\n')],{type:'text/calendar;charset=utf-8'}))
    link.download='klimkovice.ics'
    link.click()
    setTimeout(()=>URL.revokeObjectURL(link.href),3000)
  }
})()

}
function suggest(){
(() => {
  const box = document.getElementById('dotaz')
  const form = box.form
  const suggestions = document.createElement('div')
  suggestions.id='navrhy'
  suggestions.hidden=true
  suggestions.setAttribute('role','listbox')
  suggestions.setAttribute('aria-label','Navržené stránky')
  form.append(suggestions)
  box.setAttribute('role','combobox')
  box.setAttribute('aria-autocomplete','list')
  box.setAttribute('aria-controls','navrhy')
  box.setAttribute('aria-expanded','false')
  box.autocomplete='off'
  const clean = text => text.toLocaleLowerCase('cs').normalize('NFD').replace(/[\u0300-\u036f]/g,'')
  const main=[
    ['Ztráta variabilního symbolu','/variabilni-symbol','variabilni symbol ztratil odpad pes platba'],
    ['Místní poplatky','/poplatky','psi psa odpad odpady'],
    ['Matrika','/matrika','rodny list snatek svatba'],
    ['Formuláře','/formulare','tiskopis zadost'],
    ['Kontakty a úřední hodiny','/kontakty','telefon odbory'],
    ['Úřední deska','/deska','pisemnosti'],
    ['Kalendář akcí','/akce','kultura program'],
    ['Objevte Klimkovice','/objevujte','vylety prochazka'],
    ['Usnesení města','/usneseni','rada zastupitelstvo'],
    ['Odpady a svoz','/odpady','odpad popelnice']
  ].map(([title,path,hints])=>({title,path,hints,kind:'Rychlá volba'}))
  let rows=main,loading=false,index=-1
  function close(){
    suggestions.hidden=true
    box.setAttribute('aria-expanded','false')
    box.removeAttribute('aria-activedescendant')
    index=-1
  }
  function draw(){
    close()
    const q=clean(box.value.trim())
    if(q.length<2 || document.activeElement!==box)return
    const words=q.split(/\s+/)
    const seen=new Set()
    const results=[]
    for(const item of rows){
      const t=clean(item.title)
      const haystack=t+' '+(item.hints||'')
      if(seen.has(item.path)||!words.every(w=>haystack.includes(w)))continue
      seen.add(item.path)
      results.push({item,score:(t===q?10:0)+(t.startsWith(q)?5:0)+(item.hints?3:0)+(t.includes(q)?1:0)})
    }
    const best=results.sort((a,b)=>b.score-a.score).slice(0,5)
    suggestions.replaceChildren()
    if(!best.length)return
    best.forEach(({item},i)=>{
      const option=document.createElement('div')
      option.setAttribute('role','option')
      option.setAttribute('aria-selected','false')
      option.id='volba-'+i
      const title=document.createElement('span')
      title.textContent=item.title
      const kind=document.createElement('small')
      kind.textContent=item.kind
      option.append(title,kind)
      option.onmousedown=e=>e.preventDefault()
      option.onclick=()=>location.assign('#'+item.path)
      suggestions.append(option)
    })
    suggestions.hidden=false
    box.setAttribute('aria-expanded','true')
  }
  box.addEventListener('input',()=>{
    draw()
    if(!loading && box.value.length>=2){
      loading=true
      Promise.resolve({json:()=>catalog}).then(r=>r.json()).then(data=>{
        rows=main.concat(data.filter(x=>x.title && /^\/[a-z0-9/-]+$/.test(x.path)&& !x.path.startsWith('//')))
        if(index<0 && box.getAttribute('aria-expanded')==='true')draw()
        else if(index<0 && document.activeElement===box && !dismissed)draw()
      }).catch(()=>{loading=false})
    }
  })
  let dismissed=false
  box.addEventListener('input',()=>{dismissed=false})
  box.addEventListener('blur',close)
  box.addEventListener('keydown',e=>{
    if(e.key==='Escape'){e.preventDefault();dismissed=true;close();return}
    if(e.key==='Enter' && index>=0){e.preventDefault();suggestions.children[index].click();return}
    if(!['ArrowDown','ArrowUp'].includes(e.key))return
    if(suggestions.hidden)draw()
    if(suggestions.hidden)return
    e.preventDefault()
    const size=suggestions.children.length
    index=index<0?(e.key==='ArrowDown'?0:size-1):(index+(e.key==='ArrowDown'?1:-1)+size)%size
    Array.from(suggestions.children).forEach((el,i)=>el.setAttribute('aria-selected',String(index===i)))
    box.setAttribute('aria-activedescendant',suggestions.children[index].id)
    suggestions.children[index].scrollIntoView({block:'nearest'})
  })
})()

}
function slides(){
const photo = document.querySelector('.panorama')
const bar = document.querySelector('.views')
const slides = [
  [photo.getAttribute('src'), 'Podzim v Klimkovicích'],
  ['https://kis.mesto-klimkovice.cz/evt_image.php?img=4063&v=1512743757', 'Podvečer nad Klimkovicemi'],
  ['https://kis.mesto-klimkovice.cz/evt_image.php?img=4043&v=1527014633', 'Pohled na Klimkovice'],
  ['https://kis.mesto-klimkovice.cz/evt_image.php?img=4404&v=1527014762', 'Park Petra Bezruče'],
  ['https://kis.mesto-klimkovice.cz/evt_image.php?img=4038&v=1527014630', 'Letní podvečer u vody'],
  ['https://kis.mesto-klimkovice.cz/evt_image.php?img=554&v=1508914525', 'Klimkovický zámek']
]
const hero=photo.closest('.hero')
const reduced=matchMedia('(prefers-reduced-motion: reduce)')
const control=new AbortController()
const {signal}=control
let index=0, target=0, timer, busy=false
const dots=document.createElement('div')
dots.className='dots'
dots.setAttribute('role','group')
dots.setAttribute('aria-label','Fotografie města')
bar.after(dots)
bar.hidden=false
const caption=document.getElementById('caption')
const frame=document.createElement('div')
frame.className='gallery-frame'
const strip=document.createElement('div')
strip.className='gallery-strip'
photo.replaceWith(frame)
frame.append(strip)
strip.append(photo)
let current=photo
const cache=new Map()
function loadSlide(i){
  if(!cache.has(i)){
    const img=new Image()
    img.alt=''
    img.src=slides[i][0]
    cache.set(i,img)
  }
  return cache.get(i)
}
function schedule(){
  clearTimeout(timer)
  if(reduced.matches||document.hidden||!hero.isConnected)return
  loadSlide((index+1)%slides.length)
  timer=setTimeout(()=>show(target+1),10000)
}
function update(){
  caption.setAttribute('aria-live',reduced.matches?'polite':'off')
  caption.textContent=slides[index][1]
  const count=document.getElementById('position')
  if(count)count.textContent=(index+1)+' / '+slides.length
  Array.from(dots.children).forEach((btn,i)=>btn.setAttribute('aria-pressed',String(i===index)))
  schedule()
}
function show(n){
  target=(n+slides.length)%slides.length
  clearTimeout(timer)
  if(!busy)advance()
}
async function advance(){
  if(!hero.isConnected||signal.aborted)return
  if(target===index){schedule();return}
  busy=true
  const next=target
  const incoming=loadSlide(next)
  try{await incoming.decode()}catch{
    cache.delete(next)
    busy=false
    if(target===next)target=index
    advance()
    return
  }
  if(signal.aborted||!hero.isConnected)return
  if(next!==target){busy=false;advance();return}
  const outgoing=current
  outgoing.className='outgoing'
  incoming.className='panorama'
  strip.append(incoming)
  current=incoming
  index=next
  update()
  if(!reduced.matches){
    const motion=strip.animate(
      [{transform:'translate3d(0,0,0)'},{transform:'translate3d(-100%,0,0)'}],
      {duration:1050,easing:'cubic-bezier(.45,0,.2,1)',fill:'forwards'})
    await motion.finished
    outgoing.remove()
    motion.cancel()
  }else outgoing.remove()
  busy=false
  if(target!==index)advance()
}
bar.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>show(target+(i?1:-1)))
slides.forEach(([,title],i)=>{
  const button=document.createElement('button')
  button.type='button'
  button.setAttribute('aria-label',title)
  button.onclick=()=>show(i)
  dots.append(button)
})
let start
hero.addEventListener('touchstart',e=>{
  start=e.touches.length===1&&!e.target.closest('button,form,a')?e.touches[0]:null
},{passive:true})
hero.addEventListener('touchend',e=>{
  if(!start)return
  const dx=e.changedTouches[0].clientX-start.clientX
  const dy=e.changedTouches[0].clientY-start.clientY
  start=null
  if(Math.abs(dx)>48&&Math.abs(dx)>Math.abs(dy)*1.5)show(target+(dx<0?1:-1))
},{passive:true})
photo.addEventListener('error',()=>{if(index!==slides.length-1)show(slides.length-1)})
if(photo.complete&&!photo.naturalWidth)show(slides.length-1)
document.addEventListener('visibilitychange',schedule,{signal})
reduced.addEventListener('change',update,{signal})
update()
window.stopGallery=()=>{clearTimeout(timer);control.abort()}


}
const main=document.querySelector('main'),home=main.innerHTML
const fold=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
const header=document.querySelector('header')
const headerHtml=header.innerHTML
function render(){
 window.stopGallery?.()
 header.innerHTML=headerHtml
 const u=new URL('https://example.org'+(location.hash.slice(1)||'/'))
 const p=u.pathname, area=p==='/objevujte'?(u.searchParams.get('oblast')||'Vše'):''
 const template=document.getElementById(p+area)
 main.innerHTML=template?.content?template.innerHTML:home
 if(header.querySelector('form')&&p!=='/'){
  const a=document.createElement('a')
  a.href='#/hledat'
  a.className='round'
  a.setAttribute('aria-label','Vyhledávání')
  a.append(header.querySelector('form svg'))
  header.querySelector('form').replaceWith(a)
 }
 const skip=document.querySelector('a[href="#dotaz"]')
 if(skip){skip.hidden=p!=='/';skip.onclick=e=>{e.preventDefault();document.getElementById('dotaz').focus()}}
 document.title=main.querySelector('h1').textContent+' · Návrh webu'
 document.querySelectorAll('header nav a').forEach(a=>a.hash==='#'+p?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'))
 document.querySelector('details.mobile').open=false
 if(main.querySelector('.panorama'))slides()
 const box=document.querySelector('#dotaz')
 if(box){
  const q=u.searchParams.get('q')||''
  box.value=q
  suggest()
  box.form.onsubmit=e=>{e.preventDefault();location.hash='/hledat?q='+encodeURIComponent(box.value)}
  const results=document.querySelector('#results')
  if(results&&q){
   for(const r of catalog){
    if(!fold(q).split(/\s+/).every(w=>fold(r.title+' '+r.hints).includes(w)))continue
    const a=document.createElement('a')
    a.className='item';a.href='#'+r.path;a.textContent=r.title;results.append(a)
   }
   if(!results.children.length)results.textContent='V návrhu jsme nic nenašli. Zkuste kratší výraz.'
  }
 }
 plan()
 scrollTo(0,0)
}
document.querySelector('.skip').onclick=e=>{e.preventDefault();main.focus()}
window.onhashchange=()=>{render();main.focus({preventScroll:true})}
render()
