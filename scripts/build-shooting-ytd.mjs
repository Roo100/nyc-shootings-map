// Build aggregate snapshot from official data using dashboard logic. Node 22+.
import {readFile, mkdir, writeFile, rename} from 'node:fs/promises';
const html=await readFile('index.html','utf8');
const source=html.split('<script>').at(-1).split('</script>')[0].replace('LAST_YEAR=2025','LAST_YEAR=2026');
if(!/loadData\(\);\s*$/.test(source))throw Error('Dashboard entry point changed');
const js=source.replace(/loadData\(\);\s*$/,'return {loadData,validateSnapshot,getState:()=>({YEARS,CITY_TOTALS,NTA_POINTS}),source:URLS};');
const elements={};
const document={getElementById(id){return elements[id]??={value:['boroFilter','flagFilter'].includes(id)?'all':'',innerHTML:'',disabled:false,hidden:false,style:{},classList:{add(){},remove(){}},addEventListener(){},scrollIntoView(){}}}};
const dashboard=new Function('document','Chart',js)(document,undefined);
let retrievalMethod='official bulk CSV export, January 1–September 30 of each year';
{
  console.warn('Live queries failed; attempting official bulk CSV export.',elements.statusBox.innerHTML);
  const exportUrl='https://data.cityofnewyork.us/api/v3/views/5ucz-vwe8/export.csv?accessType=DOWNLOAD';
  const response=await fetch(exportUrl,{signal:AbortSignal.timeout(120000)});
  if(!response.ok)throw Error('Official bulk export HTTP '+response.status);
  const csv=await response.text();
  function parseCSV(text){
    const rows=[];let row=[],field='',quoted=false;
    for(let i=0;i<text.length;i++){
      const c=text[i];
      if(quoted){if(c==='"'&&text[i+1]==='"'){field+='"';i++;}else if(c==='"')quoted=false;else field+=c;}
      else if(c==='"'&&field==='')quoted=true;
      else if(c===','){row.push(field);field='';}
      else if(c==='\n'||c==='\r'){if(c==='\r'&&text[i+1]==='\n')i++;row.push(field);if(row.some(Boolean))rows.push(row);row=[];field='';}
      else field+=c;
    }
    if(quoted)throw Error('CSV contains unclosed quote');
    if(field||row.length){row.push(field);rows.push(row);}
    return rows;
  }
  const [header,...records]=parseCSV(csv.replace(/^\uFEFF/,''));
  const keys=header.map(x=>x.trim().toLowerCase().replace(/[^a-z0-9]/g,''));
  const idx=Object.fromEntries(['incident_key','occur_date','boro','latitude','longitude'].map(k=>[k,keys.indexOf(k.replace(/_/g,''))]));
  if(Object.values(idx).some(i=>i<0))throw Error('Missing required official CSV fields: '+JSON.stringify(idx));
  const grouped=new Map(); const ids=new Set();
  for(const row of records){
    if(row.length!==header.length)throw Error('CSV record width mismatch');
    const record=Object.fromEntries(Object.entries(idx).map(([k,i])=>[k,row[i]]));
    const date=record.occur_date.trim();
    const year=Number(date.match(/^\d{4}(?=-)/)?.[0]||date.match(/^\d{1,2}\/\d{1,2}\/(\d{4})/)?.[1]);
    if(!Number.isInteger(year))throw Error('Unrecognized official incident date');
    if(year<2016||year>2026)continue;
    const iso=date.match(/^\d{4}-(\d{2})-(\d{2})/);const us=date.match(/^(\d{1,2})\/(\d{1,2})\/\d{4}/);
    const month=Number((iso||us)?.[1]),day=Number((iso||us)?.[2]);
    if(!month||month>12||!day||day>31)throw Error('Invalid incident date');
    if(month>9)continue;
    if(!record.incident_key||ids.has(record.incident_key))throw Error('Missing or duplicate incident key in bulk export');
    ids.add(record.incident_key);record.occur_date=year+'-01-01T00:00:00';
    if(!grouped.has(year))grouped.set(year,[]);grouped.get(year).push(record);
  }
  if(grouped.size!==11)throw Error('Bulk export does not cover all required years');
  console.table([...grouped].map(([year,rows])=>({year,count:rows.length})));
  const realFetch=globalThis.fetch;
  try{
    globalThis.fetch=async (url,options)=>{
      const u=new URL(url);
      if(u.href.startsWith('https://data.cityofnewyork.us/resource/5ucz-vwe8.json')){
        const year=Number(u.searchParams.get('$where')?.match(/\d{4}/)?.[0]);const rows=grouped.get(year)||[];
        if(u.searchParams.get('$select')==='count(*)')return new Response(JSON.stringify([{count:String(rows.length)}]));
        const offset=Number(u.searchParams.get('$offset')||0),limit=Number(u.searchParams.get('$limit')||1000);
        return new Response(JSON.stringify(rows.slice(offset,offset+limit)));
      }
      return realFetch(url,options);
    };
    await dashboard.loadData({forceLive:true});
  }finally{globalThis.fetch=realFetch;}
  retrievalMethod='official bulk CSV export (January–September matched periods; independent benchmark review required)';
}
const {YEARS,CITY_TOTALS,NTA_POINTS}=dashboard.getState();
if(YEARS.length!==11||!elements.statusBox.className.includes('ok'))throw Error(elements.statusBox.innerHTML);
const matchedByYear=Object.fromEntries(YEARS.map(y=>[y,NTA_POINTS.reduce((sum,p)=>sum+(p.counts[y]||0),0)]));
const snapshot=dashboard.validateSnapshot({schema:1,period:'ytd',cutoff:'09-30',source:dashboard.source.shootingsBase,boundary:dashboard.source.ntaGeo,generatedAt:new Date().toISOString(),retrievalMethod,years:YEARS,cityTotals:CITY_TOTALS,matchedByYear,points:NTA_POINTS});
await mkdir('data',{recursive:true});
await writeFile('data/shooting-ytd-2026.json.tmp',JSON.stringify(snapshot)+'\n');
await rename('data/shooting-ytd-2026.json.tmp','data/shooting-ytd-2026.json');
console.table(YEARS.map(year=>({year,source:CITY_TOTALS[year],matched:matchedByYear[year],unmatched:CITY_TOTALS[year]-matchedByYear[year]})));
