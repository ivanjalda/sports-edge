const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:900},timezoneId:'America/Los_Angeles'});
await p.route(/^(?!http:\/\/localhost).*/,r=>r.abort());
await p.goto('http://localhost:8765/'+process.argv[2],{waitUntil:'networkidle'});await p.waitForTimeout(800);
console.log(JSON.stringify(await p.evaluate(()=>[...document.querySelectorAll('body *')].filter(e=>{if(e.getBoundingClientRect().right<=392)return false;for(let a=e.parentElement;a;a=a.parentElement){const o=getComputedStyle(a).overflowX;if(o!='visible')return false;}return true;}).slice(0,8).map(e=>e.tagName+'.'+e.className+' '+Math.round(e.getBoundingClientRect().right)+' '+(e.textContent||'').slice(0,40)))));
await b.close();})();
