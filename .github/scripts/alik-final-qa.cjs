const fs=require("fs"),path=require("path"),{chromium}=require("playwright-core");
const root="2026-11-25-elite",out="/tmp/alik-final-report";fs.mkdirSync(out,{recursive:true});
const dirs=fs.readdirSync(root,{withFileTypes:true}).filter(x=>x.isDirectory()).map(x=>x.name);
if(dirs.length!==65)throw Error("Wrong count");
function walk(dir){return fs.readdirSync(dir,{withFileTypes:true}).flatMap(x=>x.isDirectory()?walk(path.join(dir,x.name)):[path.join(dir,x.name)])}
const files=dirs.flatMap(d=>walk(path.join(root,d))).filter(f=>f.endsWith("index.html"));
const ex=["/usr/bin/google-chrome","/usr/bin/google-chrome-stable","/usr/bin/chromium"].find(fs.existsSync);
(async()=>{const browser=await chromium.launch({executablePath:ex,args:["--no-sandbox"]});let results=[];
for(const width of [1440,390]){const context=await browser.newContext({viewport:{width,height:900}});let next=0;
await Promise.all(Array.from({length:8},async()=>{const page=await context.newPage();while(next<files.length){const f=files[next++],issues=[];let externalFailures=[];const fail=req=>{if(req.resourceType()==="image")externalFailures.push(req.url())};page.on("requestfailed",fail);
try{const url="http://127.0.0.1:8123/"+f.replace(/index\.html$/,"");const r=await page.goto(url,{waitUntil:"domcontentloaded",timeout:20000});if(!r||!r.ok())issues.push("HTTP");
const data=await page.evaluate(()=>({h1:document.querySelectorAll("main h1").length,overflow:document.documentElement.scrollWidth-innerWidth,hero:!!document.querySelector(".hero-photo"),text:document.querySelector(".hero h1")?.getBoundingClientRect().width,links:[...document.querySelectorAll("a[href]")].map(a=>a.getAttribute("href")).filter(s=>s.startsWith("/"+location.pathname.split("/")[1]+"/")),images:[...document.images].map(x=>({src:x.getAttribute("src"),loaded:x.complete&&x.naturalWidth>0}))}));
if(data.h1!==1||!data.hero||!data.text||data.overflow>3)issues.push("layout "+JSON.stringify(data).slice(0,200));
for(const l of data.links){if(!fs.existsSync(l.slice(1)+"index.html"))issues.push("broken link "+l)}
const home=f.split("/").length===3;
if(home){await page.locator(".hero-photo").evaluate(i=>new Promise(resolve=>{if(i.complete)return resolve();i.addEventListener("load",resolve,{once:true});i.addEventListener("error",resolve,{once:true});setTimeout(resolve,7000)}));if(!(await page.locator(".hero-photo").evaluate(i=>i.naturalWidth)))issues.push("hero image failed");
if(width===390){await page.locator(".toggle").click();if(!(await page.locator(".nav").evaluate(n=>n.classList.contains("open"))))issues.push("menu failed");await page.locator(".toggle").click()}
await page.screenshot({path:out+"/"+f.split("/")[1]+"-"+width+".png",timeout:15000});
}
const form=page.locator("form").first();if(await form.count()){for(const i of await form.locator("input[type=date]").all())await i.fill("2027-01-20");await form.locator('button[type=submit]').click();const st=await form.locator(".status").textContent();if(!st.includes("nebyly odeslány"))issues.push("demo form failed")}
}catch(e){issues.push(String(e).slice(0,180))}page.off("requestfailed",fail);results.push({file:f,width,issues,externalFailures});if(issues.length)console.log("FAIL",f,width,issues.join(";"));}await page.close()}));await context.close()}
await browser.close();fs.writeFileSync(out+"/results.json",JSON.stringify(results,null,2));const fail=results.filter(x=>x.issues.length);console.log("BROWSER_SUMMARY",JSON.stringify({sites:dirs.length,pages:files.length,views:results.length,failed:fail.length,failedHomes:fail.filter(x=>x.file.split("/").length===3).length}));if(fail.length)process.exitCode=1;})().catch(e=>{console.error(e);process.exit(1)});
