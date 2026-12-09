"""Compare the two recorded MNF 20M runs; run from anywhere in this repository."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
base = root / "results"
figures = root / "figures"
figures.mkdir(exist_ok=True)
mm = pd.read_csv(base / 'mnf_20m_minmax_results.csv').rename(columns={'query #':'query','Time (sec)':'MinMaxCache'})
m4 = pd.read_csv(base / 'mnf_20m_m4_results.csv').rename(columns={'time_sec':'M4'})
keys = ['query','from','to','width']
assert len(mm) == len(m4) == 50
assert set(mm['query']) == set(m4['query']) == set(range(50))
assert not mm[keys+['MinMaxCache']].isna().any().any()
assert not m4[keys+['M4']].isna().any().any()
d = mm[keys+['MinMaxCache']].merge(m4[keys+['M4']], on=keys, validate='one_to_one').sort_values('query')
assert len(d) == 50 and (d[['MinMaxCache','M4']] > 0).all().all()
print(d[['MinMaxCache','M4']].describe())
totals = d[['MinMaxCache','M4']].sum()
print('Totals:',totals.to_dict(), 'ratio:', totals.M4/totals.MinMaxCache)
d.to_csv(base/'mnf_20m_matched_comparison.csv', index=False)
fig, ax = plt.subplots(figsize=(8,3.6))
for method in ['MinMaxCache','M4']:
    ax.plot(d['query'],d[method],label=method,linewidth=1.4,marker='.',markersize=3)
ax.set(xlabel='Query number',ylabel='Execution time (s)',title='MNF 20M — matched query intervals',xlim=(0,49),ylim=(0,None))
ax.legend();ax.grid(alpha=.2);fig.tight_layout();fig.savefig(figures/'mnf_20m_comparison_latency.png',dpi=220);plt.close(fig)
fig, ax = plt.subplots(figsize=(7,3.2))
bars = ax.bar(totals.index,totals.values)
ax.bar_label(bars,fmt='%.2f s',padding=4)
ax.set(ylabel='Total execution time (s)',title='MNF 20M — total latency across 50 queries',ylim=(0, max(totals)*1.16))
ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);fig.tight_layout();fig.savefig(figures/'mnf_20m_comparison_total.png',dpi=220);plt.close(fig)
