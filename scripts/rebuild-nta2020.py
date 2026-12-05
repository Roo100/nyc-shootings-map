"""Rebuild incident aggregates on the official 2020 NTA geography.
No incident-level data are committed. All timestamps and source digests are retained.
"""
import csv, io, json, hashlib, urllib.request, datetime, pathlib, collections, math, time
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
from shapely import make_valid
INC='https://data.cityofnewyork.us/api/v3/views/5ucz-vwe8/export.csv?accessType=DOWNLOAD'
GEO_URLS=['https://data.cityofnewyork.us/resource/9nt8-h7nd.geojson?$limit=1000','https://services5.arcgis.com/GfwWNkhOj9bNBqoJ/arcgis/rest/services/NYC_Neighborhood_Tabulation_Areas_2020/FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=geojson']
def download(url):
    for attempt in range(2):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'NYC-Shooting-Research/1.0'})
            with urllib.request.urlopen(req,timeout=90) as r: return r.read()
        except Exception as e:
            print(url,type(e).__name__,str(e),flush=True)
            if attempt: raise
            time.sleep(2)
def key(s):return ''.join(c for c in s.lower() if c.isalnum())
def field(d,*names):
    normal={key(k):v for k,v in d.items()}
    for name in names:
        if key(name) in normal:return normal[key(name)]
    return None
raw=download(INC)
reader0=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
records=list(reader0)
samples=collections.defaultdict(list); coordinate_ranges=collections.defaultdict(collections.Counter)
for record in records:
    date=field(record,'occur_date').strip().split('T')[0].split(' ')[0]
    y=int(date[:4]) if '-' in date else int(date.split('/')[-1])
    if not 2016<=y<=2026:continue
    try:
        lon=float(field(record,'longitude'));lat=float(field(record,'latitude'))
        if -74.5<lon<-73.5 and 40.3<lat<41.1:
            coordinate_ranges[y]['valid NYC lon/lat']+=1
            if len(samples[y])<100:samples[y].append(Point(lon,lat))
        elif -74.5<lat<-73.5 and 40.3<lon<41.1:
            coordinate_ranges[y]['reversed']+=1
            if len(samples[y])<100:samples[y].append(Point(lat,lon))
        else:coordinate_ranges[y]['outside NYC range']+=1
    except (ValueError,TypeError):coordinate_ranges[y]['missing']+=1
print('Coordinate range checks:',dict(coordinate_ranges),flush=True)
for boundary_url in GEO_URLS:
    try:
        rawgeo=download(boundary_url);geo=json.loads(rawgeo)
        features=geo['features']
        assert len(features)==262, f'Expected 262 features; received {len(features)}'
        areas=[]; geometries=[]
        for f in features:
            p=f['properties'];code=str(field(p,'nta2020') or ''); name=field(p,'ntaname');boro=field(p,'boroname')
            assert len(code)==6 and name and boro,(code,name,boro)
            g=make_valid(shape(f['geometry']))
            assert not g.is_empty and -75<g.bounds[0]<-72 and 39<g.bounds[1]<42, (code,g.bounds)
            areas.append({'code':code,'name':name,'boro':boro,'type':field(p,'ntatype')})
            geometries.append(g)
        assert len(set(a['code'] for a in areas))==262
        testtree=STRtree(geometries)
        coverage={y:sum(bool(len(testtree.query(p,predicate='covered_by'))) for p in points)/len(points) for y,points in samples.items() if points}
        print('Candidate boundary sample coverage:',boundary_url,coverage,flush=True)
        assert len(coverage)==11 and min(coverage.values())>=0.95,'Boundary does not cover historical NYC incident coordinates'
        break
    except Exception as e:
        print('Boundary source failed validation:',e,flush=True)
else:raise RuntimeError('No valid 2020 NTA boundary source')
reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
assert all(field(dict.fromkeys(reader.fieldnames,1),name)==1 for name in ('incident_key','occur_date','boro','latitude','longitude'))
tree=STRtree(geometries)
years=list(range(2016,2026)); yyears=list(range(2016,2027))
annual=collections.Counter();ytd=collections.Counter();am=collections.Counter();ym=collections.Counter();annual_counts=collections.defaultdict(collections.Counter);ytd_counts=collections.defaultdict(collections.Counter);seen=set();unmatched=collections.Counter();ties=collections.Counter(); borough=collections.defaultdict(collections.Counter);borough_ytd=collections.defaultdict(collections.Counter)
def date_parse(s):
    s=s.strip().split('T')[0].split(' ')[0]
    return datetime.date.fromisoformat(s) if '-' in s else datetime.datetime.strptime(s,'%m/%d/%Y').date()
for row in reader:
    date=date_parse(field(row,'occur_date'));yr=date.year
    if not 2016<=yr<=2026:continue
    id=field(row,'incident_key')
    assert id and id not in seen,'Missing or duplicate incident key'
    seen.add(id)
    full=yr<=2025;part=(date.month,date.day)<=(9,30);b=str(field(row,'boro') or '').title()
    if full:annual[yr]+=1;borough[b][yr]+=1
    if part:ytd[yr]+=1;borough_ytd[b][yr]+=1
    if not (full or part):continue
    try:lon=float(field(row,'longitude'));lat=float(field(row,'latitude'));assert math.isfinite(lon) and math.isfinite(lat)
    except (ValueError,TypeError,AssertionError):unmatched[(yr,'missing coordinates')]+=1;continue
    if -74.5<lat<-73.5 and 40.3<lon<41.1:lon,lat=lat,lon
    point=Point(lon,lat)
    # Covers includes boundary points. If several polygons cover a point, prefer an
    # interior match, then the reported borough, then stable NTA code ordering.
    matches=[int(i) for i in tree.query(point,predicate='covered_by')]
    if not matches:unmatched[(yr,'outside boundaries')]+=1;continue
    if len(matches)>1:
        ties[yr]+=1
        matches.sort(key=lambda i:(not geometries[i].contains(point),areas[i]['boro'].upper()!=b.upper(),areas[i]['code']))
    idx=matches[0];code=areas[idx]['code']
    if full:annual_counts[code][yr]+=1;am[yr]+=1
    if part:ytd_counts[code][yr]+=1;ym[yr]+=1
assert set(annual)==set(years) and set(ytd)==set(yyears)
assert all(am[y]/annual[y]>=0.98 for y in years),f'Historical assignment coverage failed: {dict(am)}'
assert all(ym[y]/ytd[y]>=0.98 for y in yyears),f'YTD assignment coverage failed: {dict(ym)}'
assert annual[2025]==688 and ytd[2025]==553 and ytd[2026]==489, 'Published benchmark changed; review before replacing data'
assert all(sum(annual_counts[a['code']][y] for a in areas)==am[y] for y in years)
assert all(sum(ytd_counts[a['code']][y] for a in areas)==ym[y] for y in yyears)
assert all(ytd_counts[a['code']][y]<=annual_counts[a['code']][y] for a in areas for y in years)
out={'schema':1,'geography':'2020 NTA','areaCount':262,'generatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':INC,'sourceSHA256':hashlib.sha256(raw).hexdigest(),'boundary':boundary_url,'boundarySHA256':hashlib.sha256(rawgeo).hexdigest(),'annual':{'years':years,'cityTotals':dict(annual),'matchedByYear':dict(am),'boroughSourceTotals':{k:dict(v) for k,v in borough.items()}},'ytd':{'years':yyears,'cutoff':'09-30','cityTotals':dict(ytd),'matchedByYear':dict(ym),'boroughSourceTotals':{k:dict(v) for k,v in borough_ytd.items()}},'areas':[{**a,'annual':{y:annual_counts[a['code']][y] for y in years},'ytd':{y:ytd_counts[a['code']][y] for y in yyears}} for a in sorted(areas,key=lambda a:a['code'])],'unmatchedDiagnostics':[{'year':y,'reason':reason,'count':n} for (y,reason),n in sorted(unmatched.items())],'boundaryTieCounts':dict(ties),'coordinateRangeDiagnostics':{y:dict(v) for y,v in coordinate_ranges.items()},'coordinateCorrection':'Swap latitude and longitude only when the original order is outside NYC and the swapped order lies inside NYC bounds; retain other coordinates as supplied.'}
path=pathlib.Path('data/nta2020-research.json');path.parent.mkdir(exist_ok=True);path.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
print('Full-year source and matched:',dict(annual),dict(am))
print('Jan–Sep source and matched:',dict(ytd),dict(ym))
print('2020 geography validated:',len(areas),'areas; ties:',dict(ties))
