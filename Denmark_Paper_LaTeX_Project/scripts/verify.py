"""Run python verify.py /path/to/zips with numpy and pandas. Reads Parts 01 and 06."""
import sys, io, zipfile, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
def archive(n):
    choices=list(Path(sys.argv[1]).glob(f"Research_Part_{n:02}*.zip"))
    if not choices: raise FileNotFoundError(f"Part {n}")
    assert len({hashlib.sha256(p.read_bytes()).digest() for p in choices})==1, "Remove different archive versions from input folder"
    return zipfile.ZipFile(choices[0])
def get(z,name):
    f,=[f for f in z.namelist() if Path(f).name.startswith(name)]
    return io.BytesIO(z.read(f))
one,six=archive(1),archive(6)
for r in pd.read_csv(get(six,'Research_File_Manifest')).itertuples():
    assert hashlib.sha256(six.read(r.Archive_path)).hexdigest()==r.SHA256
a=pd.read_csv(get(one,'Denmark_Forecast_Errors'))
a.index=pd.to_datetime(a.utc_timestamp,utc=True)
assert a.index.equals(pd.date_range('2015-01-01 01:00','2019-12-31 23:00',freq='h',tz='UTC'))
for z in ['DK1','DK2']:
    np.testing.assert_allclose(a[z+'_actual_MW']-a[z+'_forecast_MW'],a[z+'_error_MW'],atol=0.005001,rtol=0)
flag=a[['DK1_error_MW','DK2_error_MW']].abs().max(axis=1)>500
assert (flag==a.extreme_error_flag).all()
idx=np.load(get(six,'Calendar_Robustness_Permutation_Indices'))
detail=pd.read_csv(get(six,'Table_62_'))
summary=pd.read_csv(get(six,'Table_70_'))
assert len(detail)==804 and len(summary)==8
def xy(t):return t.DK1_error_MW.to_numpy(),t.DK2_error_MW.to_numpy()
for clean in [False,True]:
    train=a[(a.Year<2019)&(~flag if clean else True)]
    h=train.index.tz_convert('Europe/Copenhagen')
    group=(24*h.month+h.hour).to_numpy()
    x,y=xy(train)
    print('DK2 marginal upper bound',2700*np.mean(y>100))
    assert 2700*np.mean(y>100)<51
    for method in ['Unrestricted','Calendar_conditioned']:
        ind=idx[('unflagged' if clean else 'full')+'_'+method.split('_')[0].lower()]
        assert (np.sort(ind,axis=1)==np.arange(len(x))).all()
        if method.startswith('Calendar'):assert (group[ind]==group).all()
        Y=np.vstack([y,y[ind]])
        q=np.quantile(np.maximum(0,x+Y.clip(-100,100)),899/900,axis=1,method='inverted_cdf')
        for omit in [False,True]:
            k='R0'+str(1+clean*2+omit)
            X,W=xy(a[(a.Year==2019)&(~flag if omit else True)])
            d=np.maximum.reduce([X*0,X+W,X-100,W-100])
            u=np.maximum(d-q[:,None],(W-100).clip(0))
            cost=3*q+300*d.mean()+2700*u.mean(1)
            sub=detail[detail.Configuration==k]
            g=pd.concat([sub[sub.Method=='Joint_empirical'],sub[sub.Method==method].sort_values('Replication')])
            for field,vals in [('Total_reserve_MW',q),('Mean_hourly_cost_DKK',cost),('Total_emergency_MWh',u.sum(1))]:
                np.testing.assert_allclose(g[field],vals,atol=1e-6,rtol=0)
            r=summary[(summary.Configuration==k)&(summary.Method==method)].iloc[0]
            dq=q[1:].mean()-q[0]
            du=u[1:].mean()-u[0].mean()
            dc=cost[1:].mean()-cost[0]
            np.testing.assert_allclose([dq,du*1000,dc],[r.Reserve_difference_MW,r.Emergency_difference_MWh_per_1000h,r.Cost_difference_DKK_h],atol=1e-7)
            print(k,method,'reserve gap, emergency gap per 1000 h, cost gap, crossover price',np.round([dq,du*1000,dc,300-3*dq/du],4))
