"""GIS network analysis for the Danish PyPSA-Eur extract (Xiong et al., 2026).
Reads buses/lines/links CSVs, computes node/line statistics and draws two figures + LaTeX tables.
Usage: python gis_analysis.py <Denmark_Electricity_Research dir> <out dir>
"""
import sys, re, json, math
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
root, out = sys.argv[1], sys.argv[2]
G = root + '/04_GIS/01_Raw_Geographical_Data/'
buses = pd.read_csv(G+'buses.csv')
lines = pd.read_csv(G+'lines.csv', quotechar="'")
links = pd.read_csv(G+'links.csv', quotechar="'")
dk = buses[buses.country == 'DK'].copy()
ids = set(dk.bus_id)
def coords(g):
    return np.array([[float(a) for a in p.split()] for p in re.findall(r'(-?[\d\.]+ -?[\d\.]+)', g)])
dl = lines[lines.bus0.isin(ids) & lines.bus1.isin(ids)].copy()
il = lines[lines.bus0.isin(ids) ^ lines.bus1.isin(ids)].copy()
dlk = links[links.bus0.isin(ids) & links.bus1.isin(ids)].copy()
ilk = links[links.bus0.isin(ids) ^ links.bus1.isin(ids)].copy()
dl['km'] = dl.length/1000
stats = {}
stats['nodes']=len(dk); stats['dom_ac']=len(dl); stats['intl_ac']=len(il); stats['dom_dc']=len(dlk); stats['intl_dc']=len(ilk)
stats['dom_ac_km']=float(dl.km.sum()); stats['dom_ac_circuit_km']=float((dl.km*dl.circuits).sum())
stats['dom_dc_km']=float(dlk.length.sum()/1000)
stats['mean_line_km']=float(dl.km.mean()); stats['median_line_km']=float(dl.km.median()); stats['max_line_km']=float(dl.km.max())
stats['total_snom_MVA']=float(dl.s_nom.sum())
print(json.dumps(stats,indent=1))
# voltage table
vt = dl.groupby('voltage').agg(Lines=('line_id','count'), km=('km','sum'), mean_km=('km','mean'), snom_mean=('s_nom','mean'), snom_sum=('s_nom','sum'), r=('r','mean'), x=('x','mean')).reset_index()
bt = dk.groupby('voltage').size().rename('Nodes').reset_index()
vt = vt.merge(bt, on='voltage', how='outer').fillna(0).sort_values('voltage')
print(vt)
# node degree (AC lines + DC links)
deg = pd.concat([dl.bus0, dl.bus1, dlk.bus0, dlk.bus1]).value_counts()
dk['degree'] = dk.bus_id.map(deg).fillna(0).astype(int)
stats['mean_degree']=float(dk.degree.mean()); stats['max_degree']=int(dk.degree.max()); stats['isolated']=int((dk.degree==0).sum())
# connected components (union-find) on domestic AC+DC graph
par={b:b for b in ids}
def f(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
for a,b in list(zip(dl.bus0,dl.bus1))+list(zip(dlk.bus0,dlk.bus1)):
    par[f(a)]=f(b)
comp = pd.Series({b:f(b) for b in ids}); stats['components']=int(comp.nunique()); stats['largest_component']=int(comp.value_counts().iloc[0])
# longitudes: DK1 west of ~11.0 E (Great Belt), DK2 east
dk['zone'] = np.where((dk.x < 11.0) | (dk.y > 56.3), 'DK1', 'DK2')  # approximate: Anholt (offshore, 11.2E 56.6N) belongs to DK1
stats['nodes_dk1']=int((dk.zone=='DK1').sum()); stats['nodes_dk2']=int((dk.zone=='DK2').sum())
dl['zone0'] = dl.bus0.map(dk.set_index('bus_id').zone); dl['zone1'] = dl.bus1.map(dk.set_index('bus_id').zone)
stats['lines_dk1']=int(((dl.zone0=='DK1')&(dl.zone1=='DK1')).sum()); stats['lines_dk2']=int(((dl.zone0=='DK2')&(dl.zone1=='DK2')).sum()); stats['lines_cross']=int((dl.zone0!=dl.zone1).sum())
stats['km_dk1']=float(dl[(dl.zone0=='DK1')&(dl.zone1=='DK1')].km.sum()); stats['km_dk2']=float(dl[(dl.zone0=='DK2')&(dl.zone1=='DK2')].km.sum())
# international
def country_of(row):
    for c in (row.bus0,row.bus1):
        if c not in ids: return buses.set_index('bus_id').country.get(c,'?')
il['partner']=il.apply(country_of,axis=1); ilk['partner']=ilk.apply(country_of,axis=1)
print(il.partner.value_counts().to_dict(), ilk.partner.value_counts().to_dict())
stats['intl_ac_snom']=float(il.s_nom.sum()); stats['intl_dc_pnom']=float(ilk.p_nom.sum())
inter = pd.concat([il.assign(Tech='AC',MW=il.s_nom,kV=il.voltage), ilk.assign(Tech='DC',MW=ilk.p_nom,kV=ilk.voltage)])
it = inter.groupby(['partner','Tech']).agg(N=('MW','count'), MW=('MW','sum'), kV=('kV','max')).reset_index()
print(it)
json.dump(stats, open(out+'/gis_stats.json','w'), indent=1)
vt.to_csv(out+'/gis_voltage_summary.csv', index=False); it.to_csv(out+'/gis_international.csv', index=False)
dk[['bus_id','voltage','x','y','zone','degree']].to_csv(out+'/gis_dk_nodes.csv', index=False)
# ---- figures ----
navy, teal, orange, grey = '#183650', '#00695F', '#C8661A', '#8A97A6'
vcol = {220:'#6C8EAD', 400:navy, 525:orange, 350:orange, 500:orange, 300:orange, 320:orange}
fig, ax = plt.subplots(1,2, figsize=(11,5.2), gridspec_kw={'width_ratios':[1.25,1]})
a=ax[0]
for _,r in dl.iterrows():
    c=coords(r.geometry); a.plot(c[:,0],c[:,1],color=vcol.get(int(r.voltage),grey),lw=0.6+r.s_nom/1500,alpha=.9,solid_capstyle='round')
for _,r in dlk.iterrows():
    c=coords(r.geometry); a.plot(c[:,0],c[:,1],color='#B3261E',lw=2.4,ls='--')
for _,r in il.iterrows():
    c=coords(r.geometry); a.plot(c[:,0],c[:,1],color=grey,lw=.7,ls=':')
sc=a.scatter(dk.x,dk.y,s=14+dk.degree*14,c=np.where(dk.zone=='DK1',teal,orange),edgecolor='white',lw=.6,zorder=5)
a.set_xlim(7.4,13.1); a.set_ylim(54.5,57.4); a.set_aspect(1/np.cos(np.radians(55.8)))
a.set_xlabel('Longitude (°E)'); a.set_ylabel('Latitude (°N)'); a.grid(alpha=.25)
a.set_title('(a) Domestic network: line width ∝ thermal rating; node size ∝ degree', fontsize=9, loc='left')
from matplotlib.lines import Line2D
leg=[Line2D([0],[0],color=navy,lw=2,label='400 kV AC'),Line2D([0],[0],color=vcol[220],lw=2,label='220 kV AC'),Line2D([0],[0],color='#B3261E',lw=2.4,ls='--',label='Great Belt HVDC'),
     Line2D([0],[0],color=grey,lw=1,ls=':',label='International AC'),Line2D([0],[0],marker='o',color='w',markerfacecolor=teal,markersize=7,label='DK1 node'),Line2D([0],[0],marker='o',color='w',markerfacecolor=orange,markersize=7,label='DK2 node')]
a.legend(handles=leg,fontsize=7,loc='lower left',frameon=True,framealpha=.9)
b=ax[1]
vv=vt[vt.km>0]; x=np.arange(len(vv))
b.bar(x-0.2, vv.km, 0.4, color=navy, label='Route length (km)')
b2=b.twinx(); b2.bar(x+0.2, vv.snom_mean, 0.4, color=teal, label='Mean rating (MVA)')
b.set_xticks(x); b.set_xticklabels([f'{int(v)} kV\n(n={int(n)})' for v,n in zip(vv.voltage,vv.Lines)], fontsize=8)
b.set_ylabel('Route length (km)',color=navy); b2.set_ylabel('Mean thermal rating (MVA)',color=teal)
b.set_title('(b) Domestic AC lines by voltage level', fontsize=9, loc='left')
fig.tight_layout(); fig.savefig(out+'/figG1_gis_network.pdf'); plt.close(fig)
fig, ax = plt.subplots(1,3, figsize=(11,3.4))
ax[0].hist(dl.km, bins=14, color=navy); ax[0].set_xlabel('Line length (km)'); ax[0].set_ylabel('Lines'); ax[0].set_title('(a) Line length', fontsize=9, loc='left')
ax[1].hist(dl.s_nom, bins=14, color=teal); ax[1].set_xlabel('Thermal rating (MVA)'); ax[1].set_title('(b) Thermal rating', fontsize=9, loc='left')
dg=dk.degree.value_counts().sort_index(); ax[2].bar(dg.index, dg.values, color=orange); ax[2].set_xlabel('Node degree (lines + links)'); ax[2].set_ylabel('Nodes'); ax[2].set_title('(c) Node degree', fontsize=9, loc='left')
for a in ax: a.grid(alpha=.25)
fig.tight_layout(); fig.savefig(out+'/figG2_gis_distributions.pdf'); plt.close(fig)
print(json.dumps(stats,indent=1))
