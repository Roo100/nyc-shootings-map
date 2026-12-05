"""Build ACS 2020–2024 demographics, never modify shooting master."""
import csv, hashlib, io, json, math, urllib.request
from pathlib import Path
from collections import defaultdict
OUT=Path("research/demographics")
OUT.mkdir(parents=True,exist_ok=True)
MASTER=Path("data/nta2020-research.json")
master=json.loads(MASTER.read_text())
areas={a["code"]:a for a in master["areas"]}
assert master["geography"]=="2020 NTA" and len(areas)==262
crosswalk_sources=[
"https://data.cityofnewyork.us/api/v3/views/hm78-6dwm/export.csv?accessType=DOWNLOAD",
"https://data.cityofnewyork.us/api/views/hm78-6dwm/rows.csv?accessType=DOWNLOAD",
"https://data.cityofnewyork.us/api/v3/views/63ge-mke6/export.csv?accessType=DOWNLOAD",
"https://data.cityofnewyork.us/resource/63ge-mke6.csv?$select=geoid,nta2020&$limit=5000"]
root="https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/"
import time, re
def get(url):
    for attempt in range(3):
        try:
            print("Retrieving",url,flush=True)
            req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (NYC academic research)"})
            with urllib.request.urlopen(req,timeout=180) as r: return r.read()
        except Exception as exc:
            if attempt==2: raise
            print("Retry:",exc,flush=True)
            time.sleep(2**attempt)
def digest(b): return hashlib.sha256(b).hexdigest()
def normalize(k): return re.sub("[^a-z0-9]","",k.lower())
counties={"1":"061","2":"005","3":"047","4":"081","5":"085"}
valid_counties={"005","047","061","081","085"}
def parse_crosswalk(raw):
    lookup={}
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    print("Crosswalk columns:",reader.fieldnames,flush=True)
    for row in reader:
        r={normalize(k):str(v or "").strip() for k,v in row.items() if k}
        n=r.get("nta2020") or r.get("ntacode") or r.get("nta2020code")
        g=r.get("geoid","")
        if len(g)!=11:
            county=r.get("countyfips","")
            tract=r.get("ct2020") or r.get("censustract2020") or ""
            if not county and r.get("borocode") in counties: county=counties[r["borocode"]]
            if county.startswith("36") and len(county)==5: county=county[2:]
            if county.isdigit() and county.zfill(3) in valid_counties:
                county=county.zfill(3)
                if len(tract)==6 and tract.isdigit(): g="36"+county+tract
                elif len(g)>=6 and g[-6:].isdigit(): g="36"+county+g[-6:]
        assert len(g)==11 and g.isdigit() and g[:2]=="36" and g[2:5] in valid_counties,(g,n)
        assert n in areas and (g not in lookup or lookup[g]==n),(g,n)
        lookup[g]=n
    assert 2200<len(lookup)<5000 and set(lookup.values())==set(areas),(len(lookup),sorted(set(areas)-set(lookup.values())))
    return lookup
errors=[]
for crosswalk in crosswalk_sources:
    try:
        raw=get(crosswalk)
        lookup=parse_crosswalk(raw)
        break
    except Exception as exc:
        errors.append(str(exc))
        print("Crosswalk candidate rejected:",exc,flush=True)
else: raise RuntimeError("No official crosswalk passed validation: "+str(errors))
with (OUT/"tract_to_nta.csv").open("w",newline="") as f:
    w=csv.writer(f);w.writerow(["geoid","nta2020"]);w.writerows(sorted(lookup.items()))
spec={
"B03002":{"population":[1],"white_nh":[3],"black_nh":[4],"asian_nh":[6],"hispanic":[12],"other_nh":[5,7,8,9]},
"B15003":{"age25plus":[1],"less_than_hs":list(range(2,17)),"bachelor_plus":list(range(22,26))},
"B23025":{"age16plus":[1],"civilian_labor_force":[3],"employed":[4],"unemployed":[5]},
"B17001":{"poverty_universe":[1],"below_poverty":[2]}}
records={k:{"nta2020":k,"name":a["name"],"borough":a["boro"],"acs_period":"2020-2024"} for k,a in areas.items()}
meta={"reference_period":"2020-2024","geography":"2020 NTA","crosswalk":{"url":crosswalk,"sha256":digest(raw),"tracts":len(lookup)},"tables":{},"master_sha256":digest(MASTER.read_bytes()),"moe_method":"Approximate 90% count MOEs by root sum of squares across disjoint cells and tracts; covariance unavailable. No percentage MOEs computed. Negative/missing counts and MOEs are null, not zero."}
for table,fields in spec.items():
    url=root+"acsdt5y2024-"+table.lower()+".dat"
    data=get(url)
    reader=csv.DictReader(io.StringIO(data.decode("utf-8-sig")),delimiter="|")
    header=reader.fieldnames
    assert "GEO_ID" in header,header[:5]
    columns={f"{table}_{t}{i:03d}" for ids in fields.values() for i in ids for t in ("E","M")}
    assert columns.issubset(header),sorted(columns-set(header))
    cells={}
    for r in reader:
        g=r["GEO_ID"]
        if not g.startswith("1400000US") or g[-11:] not in lookup: continue
        g=g[-11:]
        assert g not in cells,g
        cells[g]={c:r[c] for c in columns}
    assert set(cells)==set(lookup),f"{table} missing {len(set(lookup)-set(cells))} tracts"
    def value(v):
        try:
            n=int(v)
            return n if n>=0 else None
        except (ValueError,TypeError): return None
    for n in areas:
        gs=[g for g,k in lookup.items() if k==n]
        for name,ids in fields.items():
            es=[value(cells[g][f"{table}_E{i:03d}"]) for g in gs for i in ids]
            ms=[value(cells[g][f"{table}_M{i:03d}"]) for g in gs for i in ids]
            records[n][name]=sum(es) if es and None not in es else None
            records[n][name+"_moe90"]=round(math.sqrt(sum(x*x for x in ms)),2) if ms and None not in ms else None
    meta["tables"][table]={"url":url,"sha256":digest(data),"matched_tracts":len(cells),"fields":fields}
    del data,cells
pairs={"white_nh":"population","black_nh":"population","asian_nh":"population","hispanic":"population","other_nh":"population","less_than_hs":"age25plus","bachelor_plus":"age25plus","unemployed":"civilian_labor_force","below_poverty":"poverty_universe"}
for row in records.values():
    for num,den in pairs.items():
        x,y=row[num],row[den]
        if x is not None and y is not None: assert 0<=x<=y,(row["nta2020"],num,x,y)
        row[num+"_pct"]=round(100*x/y,4) if x is not None and y else None
    race=[row[k] for k in ("white_nh","black_nh","asian_nh","hispanic","other_nh")]
    if None not in race and row["population"] is not None: assert sum(race)==row["population"],row["nta2020"]
    if None not in [row[k] for k in ("civilian_labor_force","employed","unemployed")]: assert row["employed"]+row["unemployed"]==row["civilian_labor_force"],row["nta2020"]
    row["tract_count"]=sum(v==row["nta2020"] for v in lookup.values())
rows=sorted(records.values(),key=lambda r:r["nta2020"])
meta["nta_count"]=len(rows)
meta["missing_estimates"]={k:sum(r[k] is None for r in rows) for k in pairs}
meta["zero_population_areas"]=sum(r["population"]==0 for r in rows)
meta["limitations"]="Fixed pooled estimates, not annual; ecological context only. Median household income excluded because tract medians cannot be summed or averaged to reconstruct an NTA median. Validate against published NYC Planning profiles before release."
with (OUT/"nta2020_acs2024.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(OUT/"nta2020_acs2024.json").write_text(json.dumps(rows,allow_nan=False,separators=(",",":")))
(OUT/"validation.json").write_text(json.dumps(meta,indent=2,allow_nan=False))
print(json.dumps(meta,indent=2))
