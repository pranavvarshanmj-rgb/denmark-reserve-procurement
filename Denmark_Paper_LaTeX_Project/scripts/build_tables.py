"""Generate LaTeX tables T01..T70 (one per archived research table) from the research CSV files.
Usage: python build_tables.py <Denmark_Electricity_Research dir> <out dir>
"""
import sys, glob, os, re, json
import numpy as np, pandas as pd
ROOT, OUT = sys.argv[1], sys.argv[2]
RES = ROOT + '/05_Results/'
ST = RES + '01_Statistical_Tables/'
os.makedirs(OUT, exist_ok=True)

MODEL = {'A_Independent_Empirical':'A: independent','B_Correlated_Gaussian':'B: Gaussian','C_Joint_Empirical':'C: joint empirical'}
METH = {'Joint_empirical':'Joint','Permuted_empirical':'Permuted','Unrestricted':'Unrestricted','Calendar_conditioned':'Calendar'}

UNITS = [('_MWh_per_1000h',' (MWh per 1,000 h)'),('_DKK_h',' (DKK/h)'),('_pct',' (%)'),('_MWh',' (MWh)'),('_DKK',' (DKK)'),('_MW',' (MW)'),('_hours',' (hours)')]
SPECIAL = {'Joint_empirical':'Joint benchmark','Permuted_empirical':'Permuted','All_flagged':'All flagged hours','Permuted_001':'Permutation 1','Permuted_050':'Permutation 50','Permuted_100':'Permutation 100',
           'A_Independent_Empirical':'A: independent','B_Correlated_Gaussian':'B: Gaussian','C_Joint_Empirical':'C: joint empirical','Emergency_MWh_per_1000h':'Emergency energy (MWh per 1,000 h)','Emergency_pct':'Emergency energy (%)','Cost_pct':'Cost (%)'}
def pretty(s):
    s = str(s)
    if ' / ' in s: return ' / '.join(pretty(x) for x in s.split(' / '))
    if s in SPECIAL: return SPECIAL[s]
    if '_' not in s or ' ' in s: return s
    for suf, rep in UNITS:
        if s.endswith(suf):
            base = s[:-len(suf)].replace('_', ' ')
            return base[:1].upper() + base[1:] + rep
    base = s.replace('_', ' ')
    return base[:1].upper() + base[1:]

def esc(s):
    s = str(s)
    for a, b in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),('#','\\#'),('_','\\_'),('²','$^2$'),('≥','$\\geq$'),('≤','$\\leq$'),('→','$\\to$'),('–','--'),('|',' ')]:
        s = s.replace(a, b)
    return s

WARN=[]; CUR=[None]
def num(x, code):
    if pd.isna(x): return '--'
    neg = x < 0
    ax = abs(x)
    if code == 'i':  t = f'{ax:,.0f}'
    elif code.startswith('f'): t = f'{ax:,.{int(code[1:])}f}'
    elif code == 'e': t = f'{ax:.1e}'.replace('e-0','e-').replace('e+0','e+')
    else: t = str(ax)
    if ax != 0 and t.replace('.','').replace(',','').strip('0') == '': WARN.append((CUR[0], round(float(x),6), code))
    if t in ('0','0.0','0.00','0.000','0.0000') : neg = False
    return ('$-$' if neg else '') + t

def autocode(col):
    v = col.dropna()
    if len(v) == 0: return 'i'
    if (v == v.round()).all() and v.abs().max() < 1e15: return 'i'
    m = v.abs().max(); mn = v[v != 0].abs().min() if (v != 0).any() else 1
    if m < 1: return 'f3' if mn >= 1e-3 else 'e'
    if m >= 1e5: return 'i'
    if m >= 1e3: return 'f1' if mn < 10 else 'f2'
    return 'f2'

def load(f, sep=None):
    p = ST + f if not f.startswith('/') else f
    return pd.read_csv(glob.glob(p)[0])

def summ(df, by, metrics, labels=None):
    """summary statistics across replications"""
    rows = []
    for g, d in (df.groupby(by, sort=False) if by else [('All', df)]):
        for m in metrics:
            v = d[m].astype(float)
            rows.append(dict(Group=g if isinstance(g, str) else ' / '.join(map(str, g)), Metric=(labels or {}).get(m, m.replace('_', ' ')),
                             Mean=v.mean(), SD=v.std(), Min=v.min(), P025=v.quantile(.025), P975=v.quantile(.975), Max=v.max()))
    return pd.DataFrame(rows)

SPEC = {}
def add(n, src, cap, cols=None, prep=None, star=False, size='footnotesize', app=False, note='', trans=False, align=None, rowsep=None, mmap=True):
    SPEC[n] = dict(src=src, cap=cap, cols=cols, prep=prep, star=star, size=size, app=app, note=note, trans=trans, align=align, rowsep=rowsep, mmap=mmap)

def rename_models(df):
    for c in df.columns:
        if df[c].dtype == object or pd.api.types.is_string_dtype(df[c]):
            df[c] = df[c].replace(MODEL).replace(METH)
    return df

# ---------------- Part 01: accuracy and dependence ----------------
add(1,'Table_01_*.csv','Regional forecast accuracy, 2015--2019 (MW).',
    cols=[('Unnamed: 0','Zone'),('Mean Error (MW)','Mean error'),('MAE (MW)','MAE'),('RMSE (MW)','RMSE'),('Standard Deviation (MW)','SD'),('95th Percentile (MW)','P95'),('99th Percentile (MW)','P99'),('Minimum Error (MW)','Min.'),('Maximum Error (MW)','Max.')],
    star=False, size='scriptsize', note='Errors are actual minus day-ahead forecast. P95 and P99 are percentiles of the signed error.')
add(2,'Table_02_*.csv','Annual rank and linear correlations between the DK1 and DK2 forecast errors.',
    cols=[('Year','Year','y'),('Observations','Hours','i'),('Pearson','Pearson','f3'),('Spearman','Spearman','f3'),('Kendall','Kendall','f3')])
add(3,'Table_03_*.csv','Dependence and dispersion with and without the 39 flagged hours.',
    cols=[('Sample','Sample'),('Observations','Hours'),('Pearson','Pearson','f3'),('Spearman','Spearman','f3'),('Kendall','Kendall','f3'),('DK1 RMSE','DK1 RMSE'),('DK2 RMSE','DK2 RMSE')],size='scriptsize')
add(4,'Table_04_*.csv','Joint exceedances of the annual 95th percentiles in both zones.',
    cols=[('Year','Year','y'),('Observations','Hours','i'),('DK1 Threshold (MW)','DK1 P95'),('DK2 Threshold (MW)','DK2 P95'),('Expected Joint Hours','Expected'),('Observed Joint Hours','Observed'),('Joint Probability (%)','Joint prob. (\\%)'),('Dependence Ratio','Ratio'),('Calendar Adjusted Hours','Calendar-adjusted hours'),('Adjusted Ratio','Adjusted ratio')],
    star=True, note='Expected hours are the product of the two annual exceedance rates multiplied by the hours in the year. The calendar-adjusted figure matches hours within month and local hour.')
add(5,'Table_05_*.csv','Chronological training--evaluation split.',
    cols=[('Sample','Sample'),('Start date','Start','d'),('End date','End','d'),('Observations','Hours','i'),('Flagged hours','Flagged','i'),('Unflagged hours','Retained','i'),('Share (%)','Share (\\%)','f1')])
add(6,'Table_06_*.csv','Distribution of the training errors by zone (MW).',
    cols=[('Sample','Sample'),('Zone','Zone'),('Observations','Hours','i'),('Mean (MW)','Mean'),('Median (MW)','Median'),('Standard deviation (MW)','SD'),('Minimum (MW)','Min.'),('Maximum (MW)','Max.'),('Skewness','Skew.'),('Excess kurtosis','Ex. kurt.'),('1st percentile (MW)','P1'),('5th percentile (MW)','P5'),('95th percentile (MW)','P95'),('99th percentile (MW)','P99'),('99.5th percentile (MW)','P99.5'),('99.9th percentile (MW)','P99.9')],
    star=True, size='scriptsize', app=False)
add(7,'Table_07_*.csv','Effect of excluding flagged hours on dispersion in each zone.',
    cols=[('Zone','Zone'),('Full standard deviation (MW)','SD full'),('Unflagged standard deviation (MW)','SD screened'),('Standard deviation reduction (%)','SD reduction (\\%)'),('Full variance (MW²)','Var. full'),('Unflagged variance (MW²)','Var. screened'),('Variance reduction (%)','Var. reduction (\\%)'),('Full 99th percentile (MW)','P99 full'),('Unflagged 99th percentile (MW)','P99 screened')],
    star=True, size='scriptsize')
add(8,'Table_08_*.csv','Training covariance matrix (MW$^2$).',cols=[('Zone','Zone'),('DK1','DK1'),('DK2','DK2')])
add(9,'Table_09_*.csv','Training correlation matrix.',cols=[('Zone','Zone'),('DK1','DK1','f3'),('DK2','DK2','f3')])
add(10,'Table_10_*.csv','Dependence measures for the training sample.',
    cols=[('Sample','Sample'),('Observations','Hours'),('Pearson correlation','Pearson','f3'),('Spearman correlation','Spearman','f3'),('Kendall correlation','Kendall','f3'),('Covariance (MW²)','Cov. (MW$^2$)')],size='scriptsize')
add(11,'Table_11_*.csv','Validation of the three scenario models against the historical training sample.',
    cols=[('Model','Model'),('Observations','Scen.'),('DK1 mean (MW)','DK1 mean'),('DK2 mean (MW)','DK2 mean'),('DK1 standard deviation','DK1 SD'),('DK2 standard deviation','DK2 SD'),('Pearson correlation','Pearson','f3'),('Spearman correlation','Spearman','f3'),('Kendall correlation','Kendall','f3'),('Aggregate standard deviation','Agg. SD'),('Aggregate 95th percentile','Agg. P95'),('Aggregate 99th percentile','Agg. P99'),('Aggregate 99.9th percentile','Agg. P99.9')],
    star=True, size='scriptsize')
add(12,'Table_12_*.csv','Estimation discrepancies in the aggregate upper tail relative to the historical training record.',
    cols=[('Percentile','Pctl.','f1'),('Model','Model'),('Historical quantile (MW)','Historical'),('Estimated quantile (MW)','Estimated'),('Difference (MW)','Diff.'),('Relative difference (%)','Rel. (\\%)','f1')],size='scriptsize')
add(13,'Table_13_*.csv','Mean permutation-based tail quantiles relative to the contemporaneous pairing (500 unrestricted permutations).',
    cols=[('Sample','Sample'),('Percentile','Pctl.','f1'),('Historical paired risk (MW)','Joint'),('Mean independent risk (MW)','Perm. mean'),('Difference (MW)','Diff.'),('Relative difference (%)','Rel. (\\%)','f1'),('Permutation 2.5th percentile','Perm. P2.5'),('Permutation 97.5th percentile','Perm. P97.5'),('Permutation SD (MW)','Perm. SD')],
    star=True, size='scriptsize')
add(14,'Table_14_*.csv','Reconstruction of the forecast errors from the stored demand and forecast levels.',
    cols=[('Zone','Zone'),('Observations','Hours'),('Maximum discrepancy (MW)','Max. diff. (MW)','f4'),('Mean discrepancy (MW)','Mean diff.','e'),('Tolerance (MW)','Tol. (MW)','f4'),('Failed observations','Failed'),('Validation','Check')],size='scriptsize')
add(15,RES+'02_Data_Quality_Assessment/Table_15_*.csv','Validation of the stored scenario inputs supplied to the optimisation.',
    cols=[('Model','Model'),('Scenarios','Scen.','i'),('Missing values','Missing'),('Probability sum','$\\sum\\pi_s$','f3'),('DK1 mean (MW)','DK1 mean'),('DK2 mean (MW)','DK2 mean'),('Correlation','Corr.','f3'),('Validation','Check')],size='scriptsize',star=True)
# ---------------- Part 04: economic design and optimisation ----------------
add(16,'Table_16_*.csv','Transfer-capacity experiments.',cols=[('Transfer capacity (MW)','$F$ (MW)','i'),('Nominal capacity share (%)','Share of 600 MW (\\%)','f1')])
add(17,'Table_17_*.csv','Historical reserve cost benchmarks used for calibration.',
    cols=[('Bidding zone','Zone'),('Reference year','Year','y'),('Reserve product','Product'),('Capacity cost (DKK/MW/h)','Capacity cost (DKK/MW/h)','i'),('Historical reference quantity (MW)','Procured (MW)','i')],note='Source: Forsyningstilsynet (2018), Table~10.')
add(18,'Table_18_*.csv','Parameters of the economic model.',
    cols=[('Parameter','Parameter'),('DK1','DK1','i'),('DK2','DK2','i'),('Unit','Unit'),('Calibration basis','Basis')],size='scriptsize')
add(19,'Table_19_*.csv','Design of the economic sensitivity experiments (DKK).',
    cols=[('Experiment_ID','ID'),('Experiment','Experiment'),('DK1_reserve_cost','$c_1$'),('DK2_reserve_cost','$c_2$'),('Activation_cost','$a$'),('Emergency_cost','$b$'),('Surplus_cost','Surplus')],size='scriptsize',note='$c_i$ in DKK/MW/h; $a$, $b$ and the surplus price in DKK/MWh.')
add(20,'Table_20_*.csv','Deterministic benchmark problems used to verify the optimisation model.',
    cols=[('Test','Test'),('Capacity (MW)','$F$','i'),('DK1 reserve (MW)','DK1 (MW)','i'),('DK2 reserve (MW)','DK2 (MW)','i'),('Expected cost (DKK)','Analytical cost','i'),('Calculated cost (DKK)','Solver cost','i'),('Balance residual','Residual','i'),('Validation','Check')],size='scriptsize',star=True)
add(21,'Table_21_*.csv','Stochastic benchmark problems with known solutions.',
    cols=[('Test','Test'),('Capacity (MW)','$F$','i'),('DK1 reserve (MW)','DK1 (MW)','i'),('DK2 reserve (MW)','DK2 (MW)','i'),('Expected cost (DKK)','Analytical cost','i'),('Calculated cost (DKK)','Solver cost','i'),('Balance residual','Residual','i'),('Validation','Check')],size='scriptsize',star=True)
add(22,'Table_22_*.csv','Pilot optimisation with 1,000 scenarios per model at 100~MW of exchange.',
    cols=[('Model','Model'),('Scenarios','Scen.','i'),('Decision variables','Vars','i'),('DK1 reserve (MW)','DK1 (MW)'),('DK2 reserve (MW)','DK2 (MW)'),('Total reserve (MW)','Total (MW)'),('Procurement cost (DKK)','Procure.'),('Activation cost (DKK)','Activat.'),('Emergency cost (DKK)','Emerg.'),('Expected total cost (DKK)','Exp. cost'),('Emergency balancing (MWh)','Emerg. (MWh)','f3'),('Emergency probability (%)','Emerg. prob. (\\%)','f1'),('Execution time (seconds)','Time (s)','f3'),('Solver status','Status')],
    star=True,size='scriptsize')
add(23,'Table_23_*.csv','The five replications of the 10,000-scenario optimisation for each model at 100~MW.',
    prep=lambda d: rename_models(d[d.Scenarios==10000].copy()),
    cols=[('Model','Model'),('Replication','Rep.','i'),('Seed','Seed','i'),('DK1_reserve_MW','DK1 (MW)'),('DK2_reserve_MW','DK2 (MW)'),('Total_reserve_MW','Total (MW)'),('Expected_total_cost_DKK','Exp. cost (DKK/h)'),('Emergency_balancing_MWh','Emerg. (MWh/h)','f3'),('Emergency_probability_pct','Emerg. prob. (\\%)','f2'),('Execution_time_seconds','Time (s)','f2')],size='scriptsize',star=True)
add(24,'Table_24_*.csv','Scenario-count convergence summary over five replications.',
    prep=rename_models,
    cols=[('Model','Model'),('Scenarios','Scen.','i'),('Replications','Reps','i'),('Mean_total_reserve_MW','Mean reserve (MW)'),('SD_total_reserve_MW','SD (MW)'),('Minimum_reserve_MW','Min. (MW)'),('Maximum_reserve_MW','Max. (MW)'),('Mean_expected_cost_DKK','Mean cost (DKK/h)'),('SD_expected_cost_DKK','SD cost'),('Reserve_CV_pct','Reserve CV (\\%)','f1'),('Cost_CV_pct','Cost CV (\\%)','f1')],size='scriptsize',star=True)
add(25,'Table_25_*.csv','Equivalence of the extensive formulation and the reduced (cutting-plane) formulation.',
    prep=rename_models,
    cols=[('Model','Model'),('Transfer_MW','$F$','i'),('Original_cost_DKK','Extensive cost'),('Reduced_cost_DKK','Reduced cost'),('Absolute_cost_difference_DKK','$|\\Delta|$ cost','e'),('Original_reserve_MW','Reserve ext.'),('Reduced_reserve_MW','Reserve red.'),('Original_time_seconds','Time ext. (s)','f3'),('Reduced_time_seconds','Time red. (s)','f3'),('Cutting_plane_iterations','Iter.','i'),('Validation','Check')],size='scriptsize',star=True)
add(26,'Table_26_*.csv','Full-scale optimisation with 100,000 scenarios per model at 100~MW.',
    prep=rename_models,
    cols=[('Model','Model'),('DK1 reserve (MW)','DK1 (MW)'),('DK2 reserve (MW)','DK2 (MW)'),('Total reserve (MW)','Total (MW)'),('Procurement cost (DKK)','Procure.'),('Activation cost (DKK)','Activat.'),('Emergency cost (DKK)','Emerg.'),('Expected total cost (DKK)','Exp. cost'),('Emergency balancing (MWh)','Emerg. (MWh)','f3'),('Emergency probability (%)','Emerg. prob. (\\%)','f2'),('Cutting-plane iterations','Iter.','i'),('Execution time (seconds)','Time (s)','f3')],size='scriptsize',star=True)
add(27,'Table_27_*.csv','Optimal reserves and expected costs under alternative exchange limits.',
    prep=rename_models,
    cols=[('Model','Model'),('Transfer_MW','$F$','i'),('DK1_reserve_MW','DK1 (MW)'),('DK2_reserve_MW','DK2 (MW)'),('Total_reserve_MW','Total (MW)'),('Procurement_cost_DKK','Procure.'),('Activation_cost_DKK','Activat.'),('Emergency_cost_DKK','Emerg.'),('Expected_cost_DKK','Exp. cost'),('Emergency_balancing_MWh','Emerg. (MWh)','f3'),('Emergency_probability_pct','Emerg. prob. (\\%)','f2')],size='scriptsize',star=True,
    note='Costs in DKK per hour; emergency energy in MWh per hour.')
add(28,'Table_28_*.csv','Economic value of interzonal balancing capacity.',
    prep=rename_models,
    cols=[('Model','Model'),('Transfer_MW','$F$','i'),('Hourly_savings_DKK','Saving (DKK/h)'),('Cost_reduction_pct','Reduction (\\%)','f1'),('Incremental_savings_DKK','Incr. saving'),('Additional_transfer_MW','$\\Delta F$','i'),('Incremental_value_DKK_per_MW_h','Value (DKK/MW/h)'),('DK1_reserve_share_pct','DK1 share (\\%)','f1'),('DK2_reserve_share_pct','DK2 share (\\%)','f1')],size='scriptsize',star=True,
    note='Savings are measured against the isolated case $F=0$. Incremental values are blank where the increment is not defined.')
add(29,'Table_29_*.csv','Share of the maximum interconnection benefit captured at each limit.',
    prep=rename_models,
    cols=[('Model','Model'),('Transfer_MW','$F$','i'),('Expected_cost_DKK','Exp. cost'),('Hourly_savings_DKK','Saving'),('Benefit_captured_pct','Captured (\\%)','f1')],size='scriptsize')
def p30(d):
    d = rename_models(d.copy()); d = d[d.Transfer_MW.isin([0,100,600])]
    out = d.pivot_table(index=['Experiment','Model'], columns='Transfer_MW', values=['Total_reserve_MW','Expected_cost_DKK'], sort=False)
    out.columns = [f'{a}_{int(b)}' for a, b in out.columns]; return out.reset_index()
add(30,'Table_30_*.csv','Full sensitivity grid (168 optimisations), reported at $F\\in\\{0,100,600\\}$~MW.',prep=p30,
    cols=[('Experiment','Experiment'),('Model','Model'),('Total_reserve_MW_0','Res. 0'),('Total_reserve_MW_100','Res. 100'),('Total_reserve_MW_600','Res. 600'),('Expected_cost_DKK_0','Cost 0'),('Expected_cost_DKK_100','Cost 100'),('Expected_cost_DKK_600','Cost 600')],size='scriptsize',star=True,app=True,
    note='Reserve in MW, cost in DKK per hour; column labels give the exchange limit in MW. The full set of 168 optimisations spans eight exchange limits.')
add(31,'Table_31_*.csv','Economic sensitivity at 100~MW of exchange.',
    prep=rename_models,
    cols=[('Experiment','Experiment'),('Model','Model'),('DK1_reserve_MW','DK1 (MW)'),('DK2_reserve_MW','DK2 (MW)'),('Total_reserve_MW','Total (MW)'),('Expected_cost_DKK','Exp. cost'),('Emergency_balancing_MWh','Emerg. (MWh)','f3'),('Emergency_probability_pct','Emerg. prob. (\\%)','f2')],size='scriptsize',star=True)
add(32,'Table_32_*.csv','Reserve purchases of the independent and Gaussian models relative to the joint empirical model.',
    cols=[('Experiment','Experiment'),('Independent_MW','A (MW)'),('Gaussian_MW','B (MW)'),('Joint_empirical_MW','C (MW)'),('Independent_difference_MW','A$-$C'),('Gaussian_difference_MW','B$-$C'),('Independent_difference_pct','(A$-$C)/C (\\%)','f1'),('Gaussian_difference_pct','(B$-$C)/C (\\%)','f1')],size='scriptsize',star=True)
# ---------------- Part 05: historical evaluation ----------------
add(33,'Table_33_*.csv','Historical evaluation sample (2019) and training comparison.',
    cols=[('Sample','Sample'),('Observations','Hours','i'),('Flagged_hours','Flagged','i'),('DK1_mean_MW','DK1 mean'),('DK2_mean_MW','DK2 mean'),('DK1_SD_MW','DK1 SD'),('DK2_SD_MW','DK2 SD'),('Pearson_correlation','Pearson','f3'),('Aggregate_SD_MW','Agg. SD'),('Aggregate_P95_MW','Agg. P95'),('Aggregate_P99_MW','Agg. P99'),('Aggregate_P999_MW','Agg. P99.9')],size='scriptsize',star=True)
def p34(d):
    d = rename_models(d.copy())
    g = d.groupby(['Experiment_ID','Model'], sort=False).agg(N=('Timestamp','count'), mx=('Absolute_difference_DKK','max'), mean=('Absolute_difference_DKK','mean'), ok=('Validation', lambda s: (s=='PASS').sum())).reset_index()
    return g
add(34,'Table_34_*.csv','Agreement between linear-programme dispatch and the closed-form dispatch on sampled evaluation hours.',prep=p34,
    cols=[('Experiment_ID','Exp.'),('Model','Model'),('N','Hours','i'),('mx','Max. $|\\Delta|$ (DKK)','e'),('mean','Mean $|\\Delta|$ (DKK)','e'),('ok','Passed','i')],size='scriptsize',app=True,
    note='Each row compares the cost from a linear programme with that from the closed form of Equations~(4)--(5) on the stated number of sampled hours.')
def tr35(d):
    d = rename_models(d.copy()); t = d.set_index('Model').T.reset_index(); t.columns = ['Metric'] + list(t.columns[1:]); return t
add(35,'Table_35_*.csv','Baseline historical evaluation of the three simulated policies on all 8,760 hours of 2019.',prep=tr35,
    cols=[('Metric','Metric'),('A: independent','A'),('B: Gaussian','B'),('C: joint empirical','C')],size='scriptsize',trans=True)
add(36,'Table_36_*.csv','Historical economic differences relative to the joint empirical policy.',
    prep=rename_models,cols=[('Model','Model'),('Total_reserve_MW','Reserve (MW)'),('Annual_total_cost_DKK','Annual cost (DKK)'),('Annual_cost_difference_DKK','Difference (DKK)'),('Annual_cost_difference_pct','Diff. (\\%)','f2'),('Emergency_hours','Emerg. hours','i'),('Annual_emergency_MWh','Emerg. (MWh)'),('Emergency_difference_MWh','Diff. (MWh)')],size='scriptsize',star=True)
def p37(d):
    d = rename_models(d.copy()); return d[d.Transfer_MW == 100]
add(37,'Table_37_*.csv','Comprehensive historical evaluation of the 21 policies fitted at 100~MW of exchange.',prep=p37,
    cols=[('Experiment','Experiment'),('Model','Model'),('Total_reserve_MW','Reserve (MW)'),('Annual_total_cost_DKK','Annual cost (DKK)'),('Annual_emergency_MWh','Emerg. (MWh)'),('Emergency_hours','Emerg. hours','i'),('Maximum_emergency_MWh','Max. event (MWh)'),('Hourly_cost_P999_DKK','P99.9 cost (DKK/h)')],size='scriptsize',star=True,app=True,
    note='The full set of 168 policies spans eight exchange limits; the 100~MW slice is shown.')
def p38(d):
    d = rename_models(d.copy())
    t = d.pivot_table(index='Experiment', columns='Model', values='Economic_regret_pct', aggfunc='mean', sort=False).reset_index(); return t
add(38,'Table_38_*.csv','Mean economic regret (\\%) of each model within each economic experiment, averaged over exchange limits.',prep=p38,
    cols=[('Experiment','Experiment'),('A: independent','A: independent','f2'),('B: Gaussian','B: Gaussian','f2'),('C: joint empirical','C: joint','f2')],size='scriptsize',app=True,
    note='Regret is the annual cost of a policy minus the lowest annual cost among the three candidates in the same configuration.')
add(39,'Table_39_*.csv','Economic regret across the 56 evaluation configurations.',prep=rename_models,
    cols=[('Model','Model'),('Configurations','Configs.','i'),('Lowest_cost_count','Lowest cost','i'),('Mean_regret_DKK','Mean regret (DKK)'),('Median_regret_DKK','Median'),('Maximum_regret_DKK','Max.'),('Mean_regret_pct','Mean (\\%)','f2'),('Maximum_regret_pct','Max. (\\%)','f2'),('Lowest_cost_frequency_pct','Lowest-cost freq. (\\%)','f1')],size='scriptsize',star=True)
# ---------------- matched experiments ----------------
LAB = {'Pearson_correlation':'Pearson $r$','DK1_SD_MW':'DK1 SD (MW)','DK2_SD_MW':'DK2 SD (MW)','Aggregate_SD_MW':'Aggregate SD (MW)','Aggregate_P95_MW':'Aggregate P95','Aggregate_P99_MW':'Aggregate P99','Aggregate_P999_MW':'Aggregate P99.9','Aggregate_max_MW':'Aggregate max.','DK1_mean_MW':'DK1 mean','DK2_mean_MW':'DK2 mean'}
def s40(d): return summ(rename_models(d.copy()), 'Specification', ['DK1_mean_MW','DK2_mean_MW','DK1_SD_MW','DK2_SD_MW','Pearson_correlation','Aggregate_SD_MW','Aggregate_P95_MW','Aggregate_P99_MW','Aggregate_P999_MW','Aggregate_max_MW'], LAB)
SUMCOLS=[('Group','Pairing'),('Metric','Statistic'),('Mean','Mean'),('SD','SD'),('Min','Min.'),('P025','P2.5'),('P975','P97.5'),('Max','Max.')]
add(40,'Table_40_*.csv','Diagnostics of the 100 matched permutations of the training sample (summary across replications).',prep=s40,cols=SUMCOLS,size='scriptsize',app=True,
    note='Marginal distributions are preserved exactly in every replication, so the means and standard deviations of each zone are identical across rows.')
add(41,'Table_41_*.csv','Joint empirical statistics against the mean of 100 unrestricted permutations.',
    cols=[('Statistic','Statistic'),('Joint_empirical','Joint'),('Permuted_mean','Perm. mean'),('Permuted_SD','Perm. SD'),('Permuted_P025','P2.5'),('Permuted_P975','P97.5'),('Absolute_change','Change'),('Relative_change_pct','Rel. (\\%)','f2')],size='scriptsize',star=True)
add(42,'Table_42_*.csv','Verification of the reduced solver on the matched scenario sets.',
    cols=[('Sample','Sample'),('Scenarios','Scen.','i'),('Transfer_MW','$F$','i'),('Extensive_cost_DKK','Extensive cost'),('Reduced_cost_DKK','Reduced cost'),('Absolute_cost_difference_DKK','$|\\Delta|$ cost','e'),('Reserve_difference_MW','Reserve diff.','e'),('Balance_residual','Residual','e'),('Validation','Check')],size='scriptsize',star=True,app=True)
def s43(d): return summ(rename_models(d.copy()), 'Specification', ['Pearson_correlation','DK1_reserve_MW','DK2_reserve_MW','Total_reserve_MW','Procurement_cost_DKK','Expected_cost_DKK','Expected_emergency_MWh','Emergency_probability_pct','Iterations','Execution_seconds'],
    {'Pearson_correlation':'Pearson $r$','DK1_reserve_MW':'DK1 reserve (MW)','DK2_reserve_MW':'DK2 reserve (MW)','Total_reserve_MW':'Total reserve (MW)','Procurement_cost_DKK':'Procurement (DKK/h)','Expected_cost_DKK':'Expected cost (DKK/h)','Expected_emergency_MWh':'Emergency (MWh/h)','Emergency_probability_pct':'Emerg. prob. (\\%)','Iterations':'Iterations','Execution_seconds':'Time (s)'})
add(43,'Table_43_*.csv','Optimal reserves under the joint benchmark and 100 unrestricted permutations (summary across replications).',prep=s43,cols=SUMCOLS,size='scriptsize',app=False)
add(44,'Table_44_*.csv','Optimisation summary: joint benchmark against unrestricted permutation.',
    cols=[('Metric','Metric'),('Joint_empirical','Joint'),('Permuted_mean','Perm. mean'),('Permuted_SD','Perm. SD'),('Permuted_P025','P2.5'),('Permuted_P975','P97.5'),('Difference','Diff.'),('Difference_pct','Diff. (\\%)','f2')],size='scriptsize',star=True)
def s45(d): return summ(d.copy(), 'Specification', ['Total_reserve_MW','Annual_total_cost_DKK','Annual_emergency_MWh','Emergency_hours','Maximum_emergency_MWh','Hourly_cost_P999_DKK'],
    {'Total_reserve_MW':'Total reserve (MW)','Annual_total_cost_DKK':'Annual cost (DKK)','Annual_emergency_MWh':'Annual emergency (MWh)','Emergency_hours':'Emergency hours','Maximum_emergency_MWh':'Max. event (MWh)','Hourly_cost_P999_DKK':'P99.9 hourly cost'})
add(45,'Table_45_*.csv','Historical evaluation of the joint benchmark and the permuted policies on 2019 (summary across replications).',prep=s45,cols=SUMCOLS,size='scriptsize',app=True)
def s46(d): return summ(d.copy(), None, ['Reserve_difference_MW','Procurement_difference_DKK','Activation_difference_DKK','Emergency_cost_difference_DKK','Annual_cost_difference_DKK','Emergency_difference_MWh','Emergency_hours_difference','Annual_cost_difference_pct','Emergency_difference_pct'],
    {'Reserve_difference_MW':'Reserve (MW)','Procurement_difference_DKK':'Procurement (DKK/yr)','Activation_difference_DKK':'Activation (DKK/yr)','Emergency_cost_difference_DKK':'Emergency cost (DKK/yr)','Annual_cost_difference_DKK':'Total cost (DKK/yr)','Emergency_difference_MWh':'Emergency (MWh/yr)','Emergency_hours_difference':'Emergency hours','Annual_cost_difference_pct':'Total cost (\\%)','Emergency_difference_pct':'Emergency energy (\\%)'})
add(46,'Table_46_*.csv','Annual economic differences between each permuted policy and the joint benchmark (summary across 100 replications).',prep=s46,
    cols=[('Metric','Difference'),('Mean','Mean'),('SD','SD'),('Min','Min.'),('P025','P2.5'),('P975','P97.5'),('Max','Max.')],size='scriptsize',note='Differences are permuted minus joint.')
add(47,'Table_47_*.csv','Matched economic summary: joint benchmark against permuted policies.',
    cols=[('Metric','Metric'),('Joint_empirical','Joint'),('Permuted_mean','Perm. mean'),('Permuted_SD','Perm. SD'),('Permuted_P025','P2.5'),('Permuted_P975','P97.5'),('Difference','Diff.'),('Difference_pct','Diff. (\\%)','f2')],size='scriptsize',star=True)
add(48,'Table_48_*.csv','Ranking frequencies across the 100 unrestricted replications.',
    cols=[('Outcome','Outcome'),('Replications','Replications','i'),('Total_replications','Total','i'),('Frequency_pct','Frequency (\\%)','f1')],size='scriptsize')
def s49(d): return summ(d[d.Specification=='Permuted_empirical'].copy(), None, ['Flagged_observation_share_pct','Flagged_cost_share_pct','Flagged_emergency_share_pct','Flagged_emergency_hours','Mean_flagged_hourly_cost_DKK','Mean_unflagged_hourly_cost_DKK'],
    {'Flagged_observation_share_pct':'Flagged share of hours (\\%)','Flagged_cost_share_pct':'Flagged share of cost (\\%)','Flagged_emergency_share_pct':'Flagged share of emergency (\\%)','Flagged_emergency_hours':'Flagged emergency hours','Mean_flagged_hourly_cost_DKK':'Mean flagged cost (DKK/h)','Mean_unflagged_hourly_cost_DKK':'Mean unflagged cost (DKK/h)'})
add(49,'Table_49_*.csv','Contribution of the flagged evaluation hours to cost and emergency energy (permuted policies).',prep=s49,
    cols=[('Metric','Measure'),('Mean','Mean'),('SD','SD'),('Min','Min.'),('P025','P2.5'),('P975','P97.5'),('Max','Max.')],size='scriptsize',app=True)
add(50,'Table_50_*.csv','Extreme-observation contribution: joint benchmark against permuted policies.',
    cols=[('Metric','Metric'),('Joint_empirical','Joint'),('Permuted_mean','Perm. mean'),('Permuted_SD','Perm. SD')],size='scriptsize',app=True)
add(51,'Table_51_*.csv','The eleven flagged evaluation hours: forecast errors and policy costs.',
    cols=[('utc_timestamp','UTC hour','t'),('DK1_error_MW','DK1 err.'),('DK2_error_MW','DK2 err.'),('Aggregate_error_MW','Agg. err.'),('Joint_cost_DKK','Joint cost'),('Permuted_mean_cost_DKK','Perm. cost'),('Cost_difference_DKK','$\\Delta$ cost'),('Joint_emergency_MWh','Joint emerg.'),('Permuted_mean_emergency_MWh','Perm. emerg.'),('Emergency_difference_MWh','$\\Delta$ emerg.')],size='scriptsize',star=True)
def s52(d): return summ(d[d.Specification=='Permuted_empirical'].copy(), None, ['Pearson_correlation','DK1_SD_MW','DK2_SD_MW','Aggregate_SD_MW','Aggregate_P95_MW','Aggregate_P99_MW','Aggregate_P999_MW'],LAB)
add(52,'Table_52_*.csv','Diagnostics of the 100 matched permutations of the screened training sample.',prep=s52,
    cols=[('Metric','Statistic'),('Mean','Mean'),('SD','SD'),('Min','Min.'),('P025','P2.5'),('P975','P97.5'),('Max','Max.')],size='scriptsize',app=True)
def s53(d): return summ(d[d.Specification=='Permuted_empirical'].copy(), None, ['Pearson_correlation','DK1_reserve_MW','DK2_reserve_MW','Total_reserve_MW','Expected_cost_DKK','Expected_emergency_MWh','Emergency_probability_pct'],
    {'Pearson_correlation':'Pearson $r$','DK1_reserve_MW':'DK1 reserve (MW)','DK2_reserve_MW':'DK2 reserve (MW)','Total_reserve_MW':'Total reserve (MW)','Expected_cost_DKK':'Expected cost (DKK/h)','Expected_emergency_MWh':'Emergency (MWh/h)','Emergency_probability_pct':'Emerg. prob. (\\%)'})
add(53,'Table_53_*.csv','Optimal reserves for 100 unrestricted permutations of the screened training sample.',prep=s53,
    cols=[('Metric','Statistic'),('Mean','Mean'),('SD','SD'),('Min','Min.'),('P025','P2.5'),('P975','P97.5'),('Max','Max.')],size='scriptsize',app=True)
add(54,'Table_54_*.csv','Training-sample robustness: full against screened training.',
    cols=[('Metric','Metric'),('Full_joint','Full: joint'),('Unflagged_joint','Screened: joint'),('Full_permuted_mean','Full: perm.'),('Unflagged_permuted_mean','Screened: perm.')],size='scriptsize',star=True)
def s55(d): return summ(d.copy(), ['Configuration','Specification'], ['Total_reserve_MW','Mean_hourly_cost_DKK','Emergency_MWh_per_1000_hours'],
    {'Total_reserve_MW':'Reserve (MW)','Mean_hourly_cost_DKK':'Mean cost (DKK/h)','Emergency_MWh_per_1000_hours':'Emerg. (MWh/1,000 h)'})
add(55,'Table_55_*.csv','Four-way robustness evaluation: summary of 404 policy evaluations by configuration and pairing.',prep=s55,
    cols=[('Group','Config. / pairing'),('Metric','Statistic'),('Mean','Mean'),('SD','SD'),('Min','Min.'),('Max','Max.')],size='scriptsize',app=True,
    note='R01 = full training and full evaluation; R02 = full training and screened evaluation; R03 = screened training and full evaluation; R04 = screened training and screened evaluation.')
add(56,'Table_56_*.csv','Consolidated robustness comparison for unrestricted permutation (100 replications per configuration).',
    cols=[('Configuration','Config.'),('Training','Train'),('Evaluation','Eval.'),('Evaluation_hours','Hours','i'),('Joint_reserve_MW','Joint (MW)'),('Permuted_reserve_MW','Perm. (MW)'),('Reserve_difference_MW','$\\Delta q$'),('Hourly_cost_difference_DKK','$\\Delta C$ (DKK/h)'),('Cost_difference_pct','$\\Delta C$ (\\%)'),('Emergency_difference_MWh_per_1000h','$\\Delta U$ (MWh/kh)'),('Emergency_difference_pct','$\\Delta U$ (\\%)'),('Lower_cost_frequency_pct','Cheaper (\\%)','f0')],size='scriptsize',star=True)
add(57,'Table_57_*.csv','Point estimates entering the paired bootstrap.',
    cols=[('Configuration','Config.'),('Training','Train'),('Evaluation','Eval.'),('Evaluation_hours','Hours','i'),('Mean_cost_difference_DKK_h','$\\Delta C$ (DKK/h)'),('Cost_difference_pct','$\\Delta C$ (\\%)'),('Emergency_difference_MWh_per_1000h','$\\Delta U$ (MWh/kh)'),('Emergency_difference_pct','$\\Delta U$ (\\%)')],size='scriptsize')
def p58(d):
    d = d.copy(); d['Interval_excludes_zero'] = d['Interval_excludes_zero'].map({True:'Yes',False:'No'}).fillna('--'); return d
add(58,'Table_58_*.csv','Block-bootstrap results for block lengths of 24, 168 and 336 hours (10,000 circular paired blocks).',prep=p58,
    cols=[('Configuration','Config.'),('Block_length_hours','Block (h)','i'),('Metric','Metric'),('Historical_estimate','Estimate'),('Bootstrap_SE','SE'),('CI_lower_95','2.5\\%'),('CI_upper_95','97.5\\%'),('Interval_excludes_zero','Excl. 0')],size='scriptsize',app=True,star=False)
add(59,'Table_59_*.csv','Primary paired circular block-bootstrap inference (168-hour blocks, 10,000 replications).',prep=p58,
    cols=[('Configuration','Config.'),('Metric','Metric'),('Historical_estimate','Estimate'),('Bootstrap_mean','Boot. mean'),('Bootstrap_SE','SE'),('CI_lower_95','2.5\\%'),('CI_upper_95','97.5\\%'),('Interval_excludes_zero','Excl. 0'),('Negative_replications_pct','Neg. (\\%)','f1')],size='scriptsize',star=True,
    note='The block length column is omitted; every row uses 168-hour blocks. Metrics: cost in DKK/h, emergency energy in MWh per 1,000 hours.')
def p60(d):
    d = d.copy(); d['Interval_excludes_zero'] = d['Interval_excludes_zero'].map({True:'Yes',False:'No'}).fillna('--'); return d
add(60,'Table_60_*.csv','Paired bootstrap contrasts between configurations.',prep=p60,
    cols=[('Description','Contrast'),('Block_length_hours','Block (h)','i'),('Metric','Metric'),('Historical_contrast','Estimate'),('Bootstrap_SE','SE'),('CI_lower_95','2.5\\%'),('CI_upper_95','97.5\\%'),('Interval_excludes_zero','Excl. 0')],size='scriptsize',star=True,app=True)
add(61,'Table_61_*.csv','Accounting verification of the cost decomposition.',
    cols=[('Configuration','Config.'),('Training','Train'),('Evaluation','Eval.'),('Policies_compared','Policies','i'),('Reserve_difference_MW','$\\Delta q$'),('Procurement_difference_DKK_h','Procure. (DKK/h)'),('Emergency_difference_MWh_per_1000h','$\\Delta U$ (MWh/kh)'),('Net_balancing_difference_DKK_h','Net bal. (DKK/h)'),('Observed_cost_difference_DKK_h','Observed $\\Delta C$'),('Reconstructed_cost_difference_DKK_h','Reconstructed'),('Maximum_absolute_residual_DKK','Max. resid.','e'),('Validation','Check')],size='scriptsize',star=True)
def s62(d):
    d = d.copy(); d['Method'] = d['Method'].replace(METH)
    return summ(d, ['Configuration','Method'], ['Total_reserve_MW','Hourly_cost_difference_DKK','Emergency_difference_MWh_per_1000h'], {'Total_reserve_MW':'Reserve (MW)','Hourly_cost_difference_DKK':'$\\Delta C$ (DKK/h)','Emergency_difference_MWh_per_1000h':'$\\Delta U$ (MWh/kh)'})
add(62,'Table_62_*.csv','Calendar-conditioned and unrestricted experiments: summary of 804 policy evaluations.',prep=s62,
    cols=[('Group','Config. / method'),('Metric','Statistic'),('Mean','Mean'),('SD','SD'),('Min','Min.'),('P025','P2.5'),('P975','P97.5'),('Max','Max.')],size='scriptsize',app=True,note='Joint-benchmark rows have zero differences by construction and are shown for completeness.')
def p63(d): d=d.copy(); d['Method']=d['Method'].replace(METH); return d
add(63,'Table_63_*.csv','Summary of calendar-conditioned and unrestricted permutation across the four configurations.',prep=p63,
    cols=[('Configuration','Config.'),('Method','Pairing'),('Total_reserve_MW','Reserve (MW)'),('Reserve_difference_MW','$\\Delta q$'),('Mean_hourly_cost_DKK','Cost (DKK/h)'),('Hourly_cost_difference_DKK','$\\Delta C$'),('Cost_difference_pct','$\\Delta C$ (\\%)'),('Emergency_difference_MWh_per_1000h','$\\Delta U$'),('Emergency_difference_pct','$\\Delta U$ (\\%)'),('Lower_cost_pct','Cheaper (\\%)','f0'),('Higher_emergency_pct','More emerg. (\\%)','f0')],size='scriptsize',star=True)
def p64(d): d=d.copy(); d['Episode_ID']=d['Episode_ID'].astype(str); return d
add(64,'Table_64_*.csv','Inventory of the 39 flagged observations.',prep=p64,
    cols=[('utc_timestamp','UTC hour','t'),('Sample','Sample'),('Affected_zone','Zone'),('DK1_error_MW','DK1 err.'),('DK2_error_MW','DK2 err.'),('Error_direction','Direction'),('Episode_ID','Episode'),('Episode_duration_hours','Dur. (h)','i')],size='scriptsize',star=False,app=True)
def p65(d):
    g = d.groupby(['Zone','Variable']).agg(N=('Verification','count'), match=('Verification', lambda s: (s=='Match').sum()), disc=('Verification', lambda s: (s=='Discrepancy').sum()), mx=('Absolute_difference_MW','max'), zero=('Source_zero','sum')).reset_index(); return g
add(65,'Table_65_*.csv','Verification of the flagged hours against the monthly ENTSO-E source files.',prep=p65,
    cols=[('Zone','Zone'),('Variable','Series'),('N','Comparisons','i'),('match','Match','i'),('disc','Discrepancy','i'),('mx','Max. diff. (MW)'),('zero','Zero in source','i')],size='scriptsize',
    note='The two discrepancies are the DK1 actual-load entries at 15:00 and 16:00 UTC on 1 May 2019, which are zero in the source file.')
add(66,'Table_66_*.csv','Published load against Energinet settlement consumption for the flagged observations.',
    cols=[('utc_timestamp','UTC hour','t'),('Zone','Zone'),('Published_actual_MW','Published'),('Published_forecast_MW','Forecast'),('Settlement_average_MW','Settlement'),('Absolute_difference_MW','$|\\Delta|$ (MW)'),('Reference_P99_MW','Ref. P99'),('P99_exceedance_ratio','Ratio','f2'),('Empirical_percentile','Pctl.','f1')],size='scriptsize',star=True,app=True)
add(67,'Table_67_*.csv','Concentration of emergency balancing energy in the evaluation year.',
    prep=lambda d: d.head(15),
    cols=[('Emergency_rank','Rank','i'),('utc_timestamp','UTC hour','t'),('DK1_error_MW','DK1 err.'),('DK2_error_MW','DK2 err.'),('Emergency_MWh','Emerg. (MWh)'),('System_cost_DKK','Cost (DKK)'),('Emergency_share_pct','Share (\\%)','f2'),('Cumulative_emergency_share_pct','Cum. (\\%)','f2')],size='scriptsize',note='The fifteen largest of 39 emergency hours are shown.')
add(68,'Table_68_*.csv','Influence of each evaluation episode on the unrestricted and calendar cost contrasts.',
    prep=lambda d: d.assign(Method=d.Method.replace(METH)),
    cols=[('Training_sample','Train'),('Method','Pairing'),('Excluded_episode','Episode'),('Episode_date','Date','d'),('Excluded_hours','Hours','i'),('Cost_difference_DKK_h','$\\Delta C$ (DKK/h)'),('Economic_influence_DKK_h','Influence (DKK/h)'),('Emergency_difference_MWh_per_1000h','$\\Delta U$'),('Lower_cost_pct','Cheaper (\\%)','f0'),('Mean_ranking_reversal','Reversal','f2')],size='scriptsize',star=True,app=True)
add(69,'Table_69_*.csv','Influence of each training episode on the joint reserve decision.',
    cols=[('Excluded_episode','Excluded'),('Excluded_hours','Hours','i'),('Optimal_reserve_MW','Reserve (MW)'),('Reserve_change_MW','$\\Delta q$ (MW)'),('Reserve_change_pct','$\\Delta q$ (\\%)','f2'),('Quantile_rank','Rank','i'),('Observations_above_reserve','Above','i'),('Cost_change_DKK_h','$\\Delta C$ (DKK/h)'),('Annual_emergency_MWh','Emerg. (MWh)'),('Emergency_change_MWh','$\\Delta$ emerg.'),('Emergency_hours','Emerg. h','i')],size='scriptsize',star=True,app=True)
add(70,'Table_70_*.csv','Consolidated robustness results.',prep=p63,
    cols=[('Configuration','Config.'),('Method','Pairing'),('Joint_reserve_MW','Joint (MW)'),('Alternative_reserve_MW','Alt. (MW)'),('Reserve_difference_pct','$\\Delta q$ (\\%)'),('Cost_difference_DKK_h','$\\Delta C$ (DKK/h)'),('Procurement_difference_DKK_h','Procure.'),('Activation_difference_DKK_h','Activat.'),('Emergency_cost_difference_DKK_h','Emerg.'),('Emergency_difference_MWh_per_1000h','$\\Delta U$'),('Lower_cost_pct','Cheaper (\\%)','f0'),('Higher_emergency_pct','More emerg. (\\%)','f0')],size='scriptsize',star=True)

# ---------------- rendering ----------------
def fmtcell(v, code, header):
    if code == 'y': return str(int(v))
    if code == 'd': return str(v)[:10]
    if code == 't': return str(v).replace('+00:00','').replace('T',' ')[:16]
    if isinstance(v, str): return v if ('\\' in v or '$' in v) else esc(pretty(v))
    if isinstance(v, (bool, np.bool_)): return 'Yes' if v else 'No'
    return num(v, code)


ROWADAPT = {35,40,41,43,44,46,47,49,50,52,53}
def rowcode(vals):
    v = [abs(float(x)) for x in vals if not pd.isna(x)]
    m = max(v) if v else 0
    if v and all(abs(x-round(x))<1e-9 for x in v) and m < 1e15: return 'i'
    if m < 1e-8: return 'f2'
    if m >= 1e4: return 'i'
    if m >= 10: return 'f1'
    if m >= 1: return 'f2'
    if m >= 0.1: return 'f3'
    return 'f4'

def render(n, sp):
    srcpath = sp['src'] if sp['src'].startswith('/') else ST + sp['src']
    df = pd.read_csv(glob.glob(srcpath)[0])
    if 'Unnamed: 0' in df.columns: pass
    if sp['prep']: df = sp['prep'](df)
    cols = sp['cols']
    heads, codes, aligns = [], [], []
    body = [[] for _ in range(len(df))]
    for c in cols:
        src, head = c[0], c[1]
        code = c[2] if len(c) > 2 else None
        s = df[src]
        if code is None:
            code = autocode(s) if pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s) else 's'
        isnum = code not in ('s','d','t') and pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s)
        if code == 'y': isnum = True
        for i, v in enumerate(s.tolist()):
            cc = code
            if n in ROWADAPT and isnum and code not in ('y','d','t'):
                numcols = [c2[0] for c2 in cols if pd.api.types.is_numeric_dtype(df[c2[0]]) and not pd.api.types.is_bool_dtype(df[c2[0]])]
                cc = rowcode([df[c2].iloc[i] for c2 in numcols])
            body[i].append(fmtcell(v, cc, head))
        heads.append(head if '$' in head or '\\' in head else esc(head)); aligns.append('r' if isnum else 'l')
    tab = 'tabular'
    spec = ''.join(aligns)
    L = []
    if sp['app']:
        # appendix tables: single-column page, split across pages with longtable (no floats, no gaps)
        lab = f'T{n:02d}' if isinstance(n, int) else n
        ncol = len(heads)
        hd = ' & '.join(heads) + ' \\\\'
        L.append('{\\scriptsize\\setlength{\\tabcolsep}{3.2pt}')
        L.append(f'\\begin{{longtable}}{{{spec}}}')
        L.append(f'\\caption{{{sp["cap"]}}}\\label{{tab:{lab}}}\\\\')
        L.append('\\toprule'); L.append(hd + '\\midrule'); L.append('\\endfirsthead')
        L.append(f'\\multicolumn{{{ncol}}}{{l}}{{\\footnotesize\\emph{{Table~\\thetable{{}} (continued)}}}}\\\\')
        L.append('\\toprule'); L.append(hd + '\\midrule'); L.append('\\endhead')
        L.append('\\bottomrule\\endfoot'); L.append('\\bottomrule\\endlastfoot')
        prev = None
        for i, row in enumerate(body):
            if sp.get('rowsep') is not None and i > 0 and row[sp['rowsep']] != prev:
                L.append('\\midrule')
            prev = row[sp['rowsep']] if sp.get('rowsep') is not None else None
            L.append(' & '.join(row) + ' \\\\')
        L.append('\\end{longtable}')
        note = (sp['note'] + ' ' if sp['note'] else '') + "Source: author's calculations."
        L.append(f'\\vspace{{-4pt}}\\par{{\\footnotesize {note}}}\\vspace{{8pt}}}}')
        return '\n'.join(L) + '\n', len(df)
    wide = bool(sp['star'])
    env, place = ('table*' if wide else 'table'), '[!t]'
    if n in (8,9,14): place = '[H]'
    L.append(f'\\begin{{{env}}}{place}')
    lab = f'T{n:02d}' if isinstance(n, int) else n
    L.append(f'\\caption{{{sp["cap"]}}}\\label{{tab:{lab}}}')
    L.append(f'\\centering\\{sp["size"]}')
    L.append('\\begin{adjustbox}{max width=%s}' % ('\\textwidth' if wide else '\\columnwidth'))
    L.append(f'\\begin{{tabular}}{{{spec}}}\\toprule')
    L.append(' & '.join(heads) + ' \\\\\\midrule')
    prev = None
    for i, row in enumerate(body):
        if sp.get('rowsep') is not None and i > 0 and row[sp['rowsep']] != prev:
            L.append('\\midrule')
        prev = row[sp['rowsep']] if sp.get('rowsep') is not None else None
        L.append(' & '.join(row) + ' \\\\')
    L.append('\\bottomrule\\end{tabular}')
    L.append('\\end{adjustbox}')
    arch = "Source: author's calculations." if isinstance(n, int) else ''
    note = (sp['note'] + ' ' if sp['note'] else '') + arch
    L.append(f'\\par\\smallskip{{\\footnotesize {note}}}')
    L.append(f'\\end{{{env}}}')
    return '\n'.join(L) + '\n', len(df)

# group separators for summary tables
for k in (40,43,45,49,52,53,55,62,46):
    pass
SPEC[40]['rowsep']=0; SPEC[43]['rowsep']=0; SPEC[45]['rowsep']=0; SPEC[55]['rowsep']=0; SPEC[62]['rowsep']=0
SPEC[12]['rowsep']=0; SPEC[27]['rowsep']=0; SPEC[28]['rowsep']=0; SPEC[29]['rowsep']=0; SPEC[24]['rowsep']=0; SPEC[30]['rowsep']=0; SPEC[31]['rowsep']=0; SPEC[37]['rowsep']=0; SPEC[63]['rowsep']=0; SPEC[68]['rowsep']=0
SPEC[27]['rowsep']=0

BODY = {8,9,14,1,2,3,4,5,10,11,13,17,18,19,26,28,29,32,36,39,41,44,47,48,56,61,63,65,67,70}
for _n in SPEC: SPEC[_n]['app'] = _n not in BODY

# ---------------- GIS and derived tables ----------------
DER = os.path.join(os.path.dirname(os.path.abspath(OUT)), 'data_derived')
GIS = ROOT + '/04_GIS/Tables/'
def addg(label, src, cap, cols, prep=None, size='scriptsize', star=False, note=''):
    SPEC[label] = dict(src=src, cap=cap, cols=cols, prep=prep, star=star, size=size, app=False, note=note, trans=False, align=None, rowsep=None, mmap=False)
addg('G01', GIS+'Table_Infrastructure_Parameters.csv', 'Parameters of the geographical network extract for Denmark.', [('Parameter','Parameter'),('Value','Value','i'),('Unit','Unit')], note='Source: PyPSA-Eur network extract (Xiong et al., 2026); counts derived from the author\'s GIS processing.')
addg('G02', GIS+'Table_Network_Data_Summary.csv', 'Quality summary of the pan-European network extract before filtering to Denmark.', [('Dataset','Dataset'),('Rows','Rows','i'),('Columns','Columns','i'),('Missing Values','Missing','i'),('Duplicate Rows','Duplicates','i')], note='Source: PyPSA-Eur network extract (Xiong et al., 2026).')
addg('G03', GIS+'Table_Connectivity_Validation.csv', 'Topological validation: every connection starts and ends at a known node.', [('Infrastructure','Infrastructure'),('Total Connections','Connections','i'),('Unmatched Start Nodes','Unmatched start','i'),('Unmatched End Nodes','Unmatched end','i')], note='Source: PyPSA-Eur network extract (Xiong et al., 2026).')
addg('G04', DER+'/gis_international.csv', 'International connections of the Danish network by partner country and technology.', [('partner','Partner'),('Tech','Technology'),('N','Connections','i'),('MW','Nominal rating (MW / MVA)'),('kV','Voltage (kV)','i')], note='AC ratings are thermal ratings in MVA; DC ratings are nominal transfer capacities in MW. Source: author\'s GIS processing of the extract.')
def pv(d):
    d = d.copy(); main = d[d.voltage.isin([220, 400])].copy(); main['voltage'] = main.voltage.astype(int).astype(str)
    dc = d[~d.voltage.isin([220, 400])]
    rows = [main, pd.DataFrame([dict(voltage='HVDC stations', Nodes=dc.Nodes.sum(), Lines=np.nan, km=np.nan, mean_km=np.nan, snom_mean=np.nan, r=np.nan, x=np.nan)])]
    out = pd.concat(rows, ignore_index=True)
    tot = dict(voltage='All', Nodes=out.Nodes.sum(), Lines=out.Lines.sum(), km=out.km.sum(), mean_km=np.nan, snom_mean=np.nan, r=np.nan, x=np.nan)
    return pd.concat([out, pd.DataFrame([tot])], ignore_index=True)
addg('G05', DER+'/gis_voltage_summary.csv', 'Domestic network by voltage level.', [('voltage','Voltage (kV)','s'),('Nodes','Nodes','i'),('Lines','AC lines','i'),('km','Route length (km)'),('mean_km','Mean length (km)'),('snom_mean','Mean rating (MVA)'),('r','Mean $r$ ($\\Omega$)'),('x','Mean $x$ ($\\Omega$)')], prep=pv, note='Nodes at 300--525~kV are converter stations of direct-current links. $r$ and $x$ are series resistance and reactance per line. Source: author\'s GIS processing of the extract.')

def prot(d):
    d = d.copy()
    f = lambda v: num(v, 'f1')
    d['rng'] = [f"{f(l)} to {f(h)}" for l, h in zip(d.dC_lo, d.dC_hi)]
    d['fit'] = d.Train_years.str.replace('--', '--')
    return d
addg('ROT', DER+'/rolling_origin.csv', 'Rolling-origin evaluation: policies fitted on all earlier years and evaluated on the next year ($F=100$~MW; permutations unrestricted).',
     [('Training','Training'),('fit','Fit years'),('Test_year','Test','y'),('Evaluation','Evaluation'),('joint_q','Joint (MW)','f1'),('perm_q','Perm. (MW)','f1'),('joint_cost','Joint cost','f1'),('dC','$\\Delta C$','f1'),('rng','Range of $\\Delta C$'),('lower_cost_pct','Cheaper (\\%)','i'),('dEm','$\\Delta U$','f1')],
     prep=prot, star=True, size='scriptsize', note='Costs are in DKK per hour; $\\Delta C$ is the mean cost of the 100 permuted policies minus that of the joint policy, and the range gives the 2.5th and 97.5th percentiles across the 100 permutations. ``Cheaper'' is the share of permuted policies that cost less than the joint policy. $\\Delta U$ is the difference in emergency energy in MWh per 1,000 hours. Joint and Perm. are the reserve purchases. Screened training removes the 28 flagged hours; screened evaluation removes the flagged hours of the test year. Source: author\'s calculations.')
def x01(d):
    d = d.copy(); d['Method'] = d['Method'].replace(METH)
    d['dq'] = d['Reserve_difference_MW']; d['dU'] = d['Emergency_difference_MWh_per_1000h']/1000
    d['bstar'] = 300 - 3*d['dq']/d['dU']
    d['Emergency_cost_difference_DKK_h'] = d['Emergency_cost_difference_DKK_h']
    return d
addg('X01', ST+'Table_70_*.csv', 'Cost components of the matched contrasts and fixed-policy break-even emergency prices.', [('Configuration','Config.'),('Method','Pairing'),('Procurement_difference_DKK_h','Procurement'),('Activation_difference_DKK_h','Activation'),('Emergency_cost_difference_DKK_h','Emergency'),('Net_balancing_difference_DKK_h','Net balancing'),('Cost_difference_DKK_h','Total $\\Delta C$'),('bstar','$b^*$ (DKK/MWh)','i')], prep=x01, size='scriptsize', note='Components in DKK/h (alternative minus joint). The break-even price $b^*=a-c_1\\Delta q/\\Delta U$ of Equation~(12) uses unrounded contrasts with $a=300$ and $c_1=3$ DKK.')

meta = {}
for n in sorted(SPEC, key=str):
    CUR[0] = n
    tex, nrows = render(n, SPEC[n])
    lab = f'T{n:02d}' if isinstance(n, int) else n
    open(f'{OUT}/{lab}.tex', 'w').write(tex)
    meta[str(n)] = dict(rows=nrows, app=SPEC[n]['app'], caption=SPEC[n]['cap'])
json.dump(meta, open(OUT + '/tables_meta.json', 'w'), indent=1)
print(len(SPEC), 'tables written;', sum(1 for m in meta.values() if m['app']), 'flagged appendix by default')

import collections
print([w for w in WARN if abs(w[1])>1e-9]); print('ROUNDING-TO-ZERO cells by table:', dict(collections.Counter(w[0] for w in WARN)))
