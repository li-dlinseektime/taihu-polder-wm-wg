import assert from 'node:assert/strict';
import {chromium} from 'playwright';
const browser=await chromium.launch(process.env.EDGE_PATH?{executablePath:process.env.EDGE_PATH}:{});
try{
 const p=await browser.newPage({offline:true});
 const errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 await p.goto(new URL('citation_reading_companion.html',import.meta.url).href);
 assert.equal(await p.locator('aside button').count(),52);
 await p.click('#byR');
 await p.waitForSelector('[data-key="R024"]');
 assert.equal(await p.locator('aside button').count(),74);
 await p.click('[data-key="R024"]');
 assert.equal(await p.locator('.row').count(),12);
 await p.click('[data-cross="B043"]');
 assert.equal(await p.locator('.row').count(),2);
 await p.fill('#q','B035');
 await p.check('#hi');
 await p.selectOption('#st','部分核验');
 await p.check('#grid');
 const id='B035-S03-G02-R072';
 await p.click('[data-cross="'+id+'"]',{timeout:4000});
 assert.match(await p.locator('#'+id).innerText(),/暂时解决/);
 assert.deepEqual(errors,[]);
 console.log('Offline navigation and filters OK');
}finally{await browser.close()}
