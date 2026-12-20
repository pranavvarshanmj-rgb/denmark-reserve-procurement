"""Rolling-origin evaluation of the joint and permuted reserve policies (F = 100 MW, all reserve in DK1).
Usage: python rolling_origin.py <Denmark_Electricity_Research dir> <out csv>"""
import sys, math, numpy as np, pandas as pd
root, out = sys.argv[1], sys.argv[2]
P = root + '/02_Processed_Data/01_Historical_Data/'
tr = pd.read_csv(P + 'Training_Data_2015_2018.csv'); te = pd.read_csv(P + 'Testing_Data_2019.csv')
allh = pd.concat([tr, te], ignore_index=True)
F, c1, a, b = 100.0, 3.0, 300.0, 3000.0
def qstar(x, y):
    w = np.maximum(0.0, x + np.clip(y, -F, F)); n = len(w)
    k = math.ceil(899 * n / 900); return np.sort(w)[k - 1]
def cost(q, x, y):
    d = np.maximum.reduce([np.zeros_like(x), x + y, x - F, y - F])
    U = np.maximum.reduce([np.zeros_like(x), x + y - q, x - F - q, y - F])
    return c1 * q + a * d + (b - a) * U, U
def fold(train, test, reps=100, seed=20261221):
    x, y = train.DK1_error_MW.values, train.DK2_error_MW.values
    xt, yt = test.DK1_error_MW.values, test.DK2_error_MW.values
    qj = qstar(x, y); cj, uj = cost(qj, xt, yt)
    rng = np.random.default_rng(seed); qs, cs, us = [], [], []
    for _ in range(reps):
        p = rng.permutation(len(x)); q = qstar(x, y[p]); c, u = cost(q, xt, yt)
        qs.append(q); cs.append(c.mean()); us.append(u.mean())
    qs, cs, us = map(np.array, (qs, cs, us))
    return dict(joint_q=qj, perm_q=qs.mean(), joint_cost=cj.mean(), perm_cost=cs.mean(), dC=cs.mean() - cj.mean(),
                dC_lo=np.percentile(cs - cj.mean(), 2.5), dC_hi=np.percentile(cs - cj.mean(), 97.5),
                lower_cost_pct=(cs < cj.mean()).mean() * 100, joint_em=1000 * uj.mean(), perm_em=1000 * us.mean(), dEm=1000 * (us.mean() - uj.mean()),
                test_hours=len(test), exceed_joint=int((np.maximum.reduce([np.zeros_like(xt), xt + yt - qj, xt - F - qj, yt - F]) > 0).sum()))
rows = []
if True:   # reproduction check for 2019 R01 / R03
    r = fold(tr, te); print('R01 repro', {k: round(v, 3) for k, v in r.items()})
    r = fold(tr[~tr.extreme_error_flag], te); print('R03 repro', {k: round(v, 3) for k, v in r.items()})
for treat in ('Full', 'Screened'):
    for last in (2016, 2017, 2018):
        train = allh[allh.Year <= last]
        if treat == 'Screened': train = train[~train.extreme_error_flag]
        test = allh[allh.Year == last + 1]
        for ev in ('Full', 'Screened'):
            t = test if ev == 'Full' else test[~test.extreme_error_flag]
            r = fold(train, t); r.update(Training=treat, Train_years=f'2015--{last}', Test_year=last + 1, Evaluation=ev, train_hours=len(train)); rows.append(r)
pd.DataFrame(rows).to_csv(out, index=False)
print(pd.DataFrame(rows).round(2).to_string())
