"""Create presentation-ready choropleths and exploratory Getis-Ord Gi* results.
Uses the validated 2020 NTA master snapshot; no incident-level data are stored.
"""
import json, csv, pathlib, hashlib, urllib.request, time
import numpy as np
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch
from scipy.spatial.distance import cdist
from scipy.stats import norm
from shapely import make_valid
from shapely.geometry import shape
ROOT=pathlib.Path('research/maps')
ROOT.mkdir(parents=True,exist_ok=True)
data=json.loads(pathlib.Path('data/nta2020-research.json').read_text())
assert data['geography']=='2020 NTA' and len(data['areas'])==262
for mode in ['annual','ytd']:
    for y in data[mode]['years']:
        y=str(y)
        assert sum(a[mode][y] for a in data['areas'])==data[mode]['matchedByYear'][y]
        assert data[mode]['matchedByYear'][y]/data[mode]['cityTotals'][y]>=.98
for attempt in range(3):
    try:
        req=urllib.request.Request(data['boundary'],headers={'User-Agent':'NYC-Shooting-Research/1.0'})
        with urllib.request.urlopen(req,timeout=90) as response: raw=response.read()
        break
    except Exception:
        if attempt==2:raise
        time.sleep(3)
assert hashlib.sha256(raw).hexdigest()==data['boundarySHA256'],'Boundary file changed; reconcile master dataset before mapping'
features=json.loads(raw)['features']
geoms={}
for f in features:
    props={k.lower():v for k,v in f['properties'].items()}
    code=str(props['nta2020'])
    assert code not in geoms
    geoms[code]=make_valid(shape(f['geometry']))
areas=sorted(data['areas'],key=lambda a:a['code'])
assert set(geoms)=={a['code'] for a in areas}
g=gpd.GeoDataFrame({'code':[a['code'] for a in areas],'name':[a['name'] for a in areas]},geometry=[geoms[a['code']] for a in areas],crs=4326).to_crs(26918)
xy=np.column_stack([g.centroid.x,g.centroid.y])
D=cdist(xy,xy)
np.fill_diagonal(D,np.inf)
n=len(g)
def weights(k):
    W=np.zeros((n,n),dtype=float)
    nn=np.argsort(D,axis=1,kind='stable')[:,:k]
    W[np.arange(n)[:,None],nn]=1
    W=np.maximum(W,W.T)
    np.fill_diagonal(W,1)
    return W
def gi(x,W):
    mean=x.mean();sd=np.sqrt(np.mean(x*x)-mean**2)
    sw=W.sum(axis=1);sw2=(W**2).sum(axis=1)
    den=sd*np.sqrt((n*sw2-sw**2)/(n-1))
    assert np.all(den>0)
    z=(W@x-mean*sw)/den
    p=2*norm.sf(abs(z))
    # Benjamini-Yekutieli adjusts for multiple comparisons under arbitrary dependence.
    order=np.argsort(p); adj=np.empty(n); factor=np.sum(1/np.arange(1,n+1))
    adj[order]=np.minimum(1,np.minimum.accumulate((p[order]*n*factor/np.arange(1,n+1))[::-1])[::-1])
    label=np.where(adj<=.05,np.where(z>0,'Hot','Cold'),'Not significant')
    return z,p,adj,label
def counts(mode,y):
    return np.array([a[mode][str(y)] for a in areas],dtype=float)
periods=[('annual',2021,'2021 | Full year'),('annual',2025,'2025 | Full year'),('ytd',2025,'2025 | Jan–Sep'),('ytd',2026,'2026 | Jan–Sep')]
palette={'Hot':'#b91c2c','Cold':'#2f6fa8','Not significant':'#e2e6eb'}
W=weights(8)
rows=[];summary={}
def base_ax(ax,title):
    ax.set_title(title,fontsize=12,fontweight='bold',color='#172c46',pad=8)
    ax.set_axis_off();ax.set_aspect('equal')
def save(fig,name,footer):
    fig.text(.02,.015,footer,fontsize=8,color='#516070')
    fig.savefig(ROOT/(name+'.png'),dpi=200,bbox_inches='tight',facecolor='white')
    fig.savefig(ROOT/(name+'.svg'),bbox_inches='tight',facecolor='white')
    plt.close(fig)
fig,axs=plt.subplots(2,2,figsize=(12,10),layout='constrained')
for ax,(mode,y,title) in zip(axs.flat,periods):
    x=counts(mode,y)
    z,p,q,label=gi(x,W)
    g.plot(ax=ax,color=[palette[l] for l in label],edgecolor='#a0aab5',linewidth=.25)
    base_ax(ax,title)
    summary[mode+'-'+str(y)]={'hot':int(np.sum(label=='Hot')),'cold':int(np.sum(label=='Cold')),'not_significant':int(np.sum(label=='Not significant')),'sensitivity':{str(k):{'hot':int(np.sum(gi(x,weights(k))[3]=='Hot')),'cold':int(np.sum(gi(x,weights(k))[3]=='Cold'))} for k in [4,12]}}
    for i,a in enumerate(areas):
        rows.append({'mode':mode,'year':y,'nta_code':a['code'],'nta_name':a['name'],'count':int(x[i]),'z_score':float(z[i]),'p_raw':float(p[i]),'q_BY':float(q[i]),'classification':str(label[i]),'neighbors_including_self':int(W[i].sum())})
fig.suptitle('Local clusters of recorded shooting incidents',fontsize=18,fontweight='bold',color='#172c46')
fig.legend(handles=[Patch(facecolor=v,label=k) for k,v in palette.items()],loc='outside lower center',ncol=3,frameon=False)
save(fig,'hotspot-comparisons','2020 NTAs | Exploratory Gi*; symmetric 8-nearest centroid neighbors + self; BY adjusted q ≤ .05. Not an ArcGIS Optimized Hot Spot rerun.')
fig,axs=plt.subplots(2,2,figsize=(12,10),layout='constrained')
bounds=[0,1,5,10,20,40,80,200]
cmap=ListedColormap(['#eef1f4','#d6e7f2','#a7c8de','#6b9bbd','#376d9b','#214c78','#142d50'])
cn=BoundaryNorm(bounds,cmap.N)
for ax,(mode,y,title) in zip(axs.flat,periods):
    g.assign(count=counts(mode,y)).plot(ax=ax,column='count',cmap=cmap,norm=cn,edgecolor='#a0aab5',linewidth=.22)
    base_ax(ax,title)
fig.suptitle('Shooting incident counts by 2020 NTA',fontsize=18,fontweight='bold',color='#172c46')
fig.legend(handles=[Patch(facecolor=cmap(i),label=str(bounds[i]) if i==0 else f'{bounds[i]}–{bounds[i+1]-1}') for i in range(cmap.N)],loc='outside lower center',ncol=7,frameon=False)
save(fig,'incident-count-comparisons','Recorded incidents, not population-adjusted rates. Identical count bins across all four panels. Source: NYPD Shootings (2006–Present).')
fig,axs=plt.subplots(2,2,figsize=(12,10),layout='constrained')
comparisons=[('annual',2021,2025),('ytd',2025,2026)]
for j,(mode,a,b) in enumerate(comparisons):
    x=counts(mode,a);y=counts(mode,b)
    delta=y-x;share=100*(y/data[mode]['cityTotals'][str(b)]-x/data[mode]['cityTotals'][str(a)])
    for i,(v,label,limits) in enumerate([(delta,'Count change',max(1,max(abs(delta)))),(share,'Share change (percentage points)',max(.01,max(abs(share))))]):
        ax=axs[j,i]
        g.assign(value=v).plot(ax=ax,column='value',cmap='RdBu_r',vmin=-limits,vmax=limits,legend=True,edgecolor='#a0aab5',linewidth=.2,legend_kwds={'shrink':.6})
        base_ax(ax,f'{a}–{b} {"full year" if mode=="annual" else "Jan–Sep"} | {label}')
fig.suptitle('Absolute change versus proportional redistribution',fontsize=17,fontweight='bold',color='#172c46')
save(fig,'redistribution-comparisons','Blue = decrease; red = increase. Legends scaled independently by panel. Shares include unmatched records in citywide denominators.')
with (ROOT/'gi-star-results.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
(ROOT/'validation.json').write_text(json.dumps({'masterGeneratedAt':data['generatedAt'],'masterSHA256':hashlib.sha256(pathlib.Path('data/nta2020-research.json').read_bytes()).hexdigest(),'boundarySHA256':data['boundarySHA256'],'areas':n,'weights':'symmetric 8 nearest projected centroids plus self; binary','adjustment':'Benjamini-Yekutieli, two-sided normal approximation, per period','alpha':.05,'results':summary},indent=2)+'\n')
print(json.dumps(summary,indent=2))
