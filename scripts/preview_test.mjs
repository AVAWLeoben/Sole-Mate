import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
const server=spawn('python3',['-m','http.server','8012','--bind','127.0.0.1'],{stdio:'ignore'});
let browser;
try {
 for(let i=0;i<40;i++){try{if((await fetch('http://127.0.0.1:8012/site/')).ok)break;}catch{}await new Promise(r=>setTimeout(r,100));}
 browser=await chromium.launch({headless:true});
 for(const viewport of [{width:320,height:568},{width:375,height:548},{width:390,height:664},{width:430,height:740},{width:844,height:390}]){
  const page=await browser.newPage({viewport}); const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.route('**/config.json',r=>r.fulfill({json:{confidence:.25,classes:[]}}));
  await page.route('**/models/manifest.json',r=>r.fulfill({status:404,body:'Not found'}));
  await page.goto('http://127.0.0.1:8012/site/');
  assert.equal(await page.title(),'Sole-Mate · Footwear scanner');
  assert(await page.locator('#placeholder').isVisible());
  await page.locator('#language').click();
  assert.equal(await page.locator('#start').textContent(),'Start rear camera');
  const png=await page.evaluate(()=>{const c=document.createElement('canvas');c.width=100;c.height=100;return c.toDataURL().split(',')[1]});
  await page.locator('#image').setInputFiles({name:'shoe.png',mimeType:'image/png',buffer:Buffer.from(png,'base64')});
  await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('No shoe model'));
  assert(await page.locator('#classify').isDisabled());
  assert(await page.locator('#capture').isVisible());
  assert.deepEqual(await page.locator('#capture').evaluate(c=>[c.width,c.height]),[640,640]);
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.deepEqual(errors,[]);
  await page.close();
 }
 console.log('PASS: five mobile viewports, bilingual preview, no-model guard, photo selection');
} finally {await browser?.close();server.kill();}
