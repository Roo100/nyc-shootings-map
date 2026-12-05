import { chromium } from 'playwright';
import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true});
try{
 for(const viewport of [{width:1440,height:900},{width:390,height:844}]){
  const page=await browser.newPage({viewport});
  const errors=[],external=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('request',r=>{if(!r.url().startsWith('http://127.0.0.1:8765/'))external.push(r.url())});
  await page.goto('http://127.0.0.1:8765/index.html',{waitUntil:'load'});
  await page.waitForFunction(()=>document.querySelector('#statusBox')?.classList.contains('ok'));
  await page.waitForFunction(()=>window.Chart?.getChart(document.querySelector('#scatterChart')));
  assert.equal(await page.locator('#periodMode').inputValue(),'ytd');
  assert.equal(await page.locator('#baselineYear').inputValue(),'2025');
  assert.equal(await page.locator('#comparisonYear').inputValue(),'2026');
  assert.equal(await page.locator('#baselineYear option').count(),11);
  const chartCount=()=>page.evaluate(()=>Chart.getChart(document.querySelector('#scatterChart')).data.datasets.reduce((sum,d)=>sum+d.data.length,0));
  assert.equal(await chartCount(),147);
  await page.locator('#boroFilter').selectOption('Staten Island');
  assert.ok(await chartCount()>0);
  assert.ok(await page.evaluate(()=>Chart.getChart(document.querySelector('#scatterChart')).data.datasets.every(d=>d.data.every(p=>p.boro==='Staten Island'))));
  await page.locator('#resetBtn').click();
  await page.locator('#searchBox').fill('Brownsville');
  assert.ok(await chartCount()>0);
  await page.waitForTimeout(500);
  const point=await page.evaluate(()=>{const c=Chart.getChart(document.querySelector('#scatterChart'));for(let i=0;i<c.data.datasets.length;i++){const el=c.getDatasetMeta(i).data[0];if(el)return{x:el.x,y:el.y};}return null;});
  assert.ok(point);
  await page.locator('#scatterChart').click({position:point});
  await page.waitForFunction(()=>document.querySelector('#pointDetail')?.textContent.includes('withheld'));
  await page.locator('#resetBtn').click();
  assert.equal(await chartCount(),147);
  await page.locator('#periodMode').selectOption('annual');
  await page.waitForFunction(()=>document.querySelector('#comparisonYear')?.value==='2025'&&document.querySelector('#statusBox')?.classList.contains('ok'));
  assert.equal(await page.locator('#baselineYear').inputValue(),'2021');
  assert.equal(await page.locator('#baselineYear option').count(),10);
  assert.equal(await chartCount(),164);
  await page.locator('#periodMode').selectOption('ytd');
  await page.waitForFunction(()=>document.querySelector('#comparisonYear')?.value==='2026'&&document.querySelector('#statusBox')?.classList.contains('ok'));
  assert.equal(await chartCount(),147);
  assert.equal(external.length,0,'Dashboard must not request live incident data when snapshot is valid');
  assert.deepEqual(errors,[]);
  console.log('PASS',viewport.width,viewport.height,'snapshot, chart, year defaults, borough filter, neighborhood search, point details, reset, no live API calls');
  await page.close();
 }
}finally{await browser.close();}
