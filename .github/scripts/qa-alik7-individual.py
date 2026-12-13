import json,pathlib,sys,threading,functools,http.server,urllib.parse,os,re
from playwright.sync_api import sync_playwright
root=pathlib.Path(sys.argv[1]);mode=sys.argv[2] if len(sys.argv)>2 else 'local';base=sys.argv[3] if len(sys.argv)>3 else 'http://127.0.0.1:8123'; batch='2026-12-13-alik-7';ids={'002','003','004','005'}
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
if mode=='local':
 srv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),functools.partial(Quiet,directory=str(root)));threading.Thread(target=srv.serve_forever,daemon=True).start()
qa=pathlib.Path(os.environ.get('QA_OUT','/mnt/data/alik7_rebuild_qa'));qa.mkdir(parents=True,exist_ok=True);results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 for folder in sorted((root/batch).iterdir()):
  if folder.name[-3:] not in ids:continue
  for width,height in [(1440,900),(390,844),(320,800),(768,1024)]:
   ctx=browser.new_context(viewport={'width':width,'height':height});page=ctx.new_page();page.set_default_timeout(2500);uncaught=[];requests=[];bad=[]
   page.on('pageerror',lambda err:uncaught.append(str(err)));page.on('response',lambda r:bad.append(str(r.status)+' '+r.url) if r.status>=400 else None);page.on('request',lambda r:requests.append(r.method) if r.method!='GET' else None)
   for f in sorted(folder.glob('*.html')):
    if width in (320,768) and f.name not in ('index.html','poptavka.html'):continue
    errors=[];uncaught.clear();requests.clear();bad.clear()
    try:
     url=f'{base}/{batch}/{folder.name}/{f.name}'
     if mode=='inline':
      page.goto('about:blank')
      import base64
      h=f.read_text();h=re.sub(r'<link rel="stylesheet"[^>]+>',lambda m:'<style>'+ (folder/'design.css').read_text()+'</style>',h);h=re.sub(r'<script src="site.js[^>]+></script>','',h);h=h.replace('</body>','<script>'+ (folder/'site.js').read_text()+'</script></body>');h=h.replace('media/hero.webp','data:image/webp;base64,'+base64.b64encode((folder/'media'/'hero.webp').read_bytes()).decode());page.set_content(h,wait_until='load')
     else:
      res=page.goto(url,wait_until='load',timeout=20000);assert res and res.ok,'HTTP'
     assert page.locator('meta[name="digitory-build"]').get_attribute('content')=='alik7-20261213-v2-individual-A7-'+folder.name[-3:],'marker'
     assert page.locator('main h1').count()==1,'H1';assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),'overflow';assert page.locator('.demo').is_visible(),'demo';assert page.locator('meta[name=robots]').get_attribute('content')=='noindex,nofollow';assert page.evaluate('[...document.images].every(x=>x.complete&&x.naturalWidth>0)'),'image'
     for h in page.locator('a[href]').evaluate_all('(xs)=>xs.map(x=>x.getAttribute("href"))'):
      u=urllib.parse.urlsplit(h)
      if not u.scheme and not h.startswith('#'):
       target=folder/u.path; assert target.exists(),f'broken {h}'
       if u.fragment: assert re.search(r'id=[\"\']'+re.escape(u.fragment)+r'[\"\']',target.read_text()),f'anchor {h}'
     if width<=850:
      page.locator('.toggle').click();assert page.locator('#nav').is_visible();assert page.locator('.toggle').get_attribute('aria-expanded')=='true';page.locator('.toggle').click();assert not page.locator('#nav').is_visible()
     if f.name=='poptavka.html':
      submit=page.locator('form button[type=submit]');assert submit.count()==1;submit.click();assert page.locator('.status').inner_text()=='','invalid accepted';assert page.locator('form').evaluate('(f)=>!f.checkValidity()')
      for inp in page.locator('input[type=number]').all():inp.fill('5')
      for inp in page.locator('input[type=text]').all():inp.fill('Ukázkové místo')
      submit.click();assert 'Údaje nebyly odeslány' in page.locator('.status').inner_text();assert not requests,'POST';page.locator('button[type=reset]').click();assert not page.locator('.status').inner_text()
     assert not uncaught,uncaught;assert not bad,bad
     page.screenshot(path=str(qa/f'{folder.name[-3:]}_{f.stem}_{width}.png'),full_page=False,timeout=5000)
    except Exception as x:errors.append(str(x))
    results.append({'slug':folder.name,'page':f.name,'width':width,'errors':errors})
   ctx.close()
 browser.close()
(qa/'report.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));fail=[x for x in results if x['errors']];print('QA',len(results),'failed',len(fail));print(fail[:20]);sys.exit(bool(fail))
