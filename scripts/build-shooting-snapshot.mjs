// Build aggregate snapshot from official data using dashboard logic. Node 22+.
import {readFile, mkdir, writeFile, rename} from 'node:fs/promises';
const html=await readFile('index.html','utf8');
const source=html.split('<script>').at(-1).split('</script>')[0];
if(!/loadData\(\);\s*$/.test(source))throw Error('Dashboard entry point changed');
const js=source.replace(/loadData\(\);\s*$/,'return {loadData,validateSnapshot,getState:()=>({YEARS,CITY_TOTALS,NTA_POINTS}),source:URLS};');
const elements={};
const document={getElementById(id){return elements[id]??={value:['boroFilter','flagFilter'].includes(id)?'all':'',innerHTML:'',disabled:false,hidden:false,style:{},classList:{add(){},remove(){}},addEventListener(){},scrollIntoView(){}}}};
const dashboard=new Function('document','Chart',js)(document,undefined);
await dashboard.loadData({forceLive:true});
const {YEARS,CITY_TOTALS,NTA_POINTS}=dashboard.getState();
if(YEARS.length!==10||!elements.statusBox.className.includes('ok'))throw Error(elements.statusBox.innerHTML);
const matchedByYear=Object.fromEntries(YEARS.map(y=>[y,NTA_POINTS.reduce((sum,p)=>sum+(p.counts[y]||0),0)]));
const snapshot=dashboard.validateSnapshot({schema:1,source:dashboard.source.shootingsBase,boundary:dashboard.source.ntaGeo,generatedAt:new Date().toISOString(),years:YEARS,cityTotals:CITY_TOTALS,matchedByYear,points:NTA_POINTS});
await mkdir('data',{recursive:true});
await writeFile('data/shooting-summary.json.tmp',JSON.stringify(snapshot)+'\n');
await rename('data/shooting-summary.json.tmp','data/shooting-summary.json');
console.table(YEARS.map(year=>({year,source:CITY_TOTALS[year],matched:matchedByYear[year],unmatched:CITY_TOTALS[year]-matchedByYear[year]})));
