"""Generate full-scale MNF plots and extract the exact workload for baseline replay."""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

p = argparse.ArgumentParser()
p.add_argument('csv', nargs='?', default='mnf_20m_minmax_results.csv')
p.add_argument('--out', default='.')
a = p.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
d = pd.read_csv(a.csv).sort_values('query #')
assert d['query #'].tolist() == list(range(50)), 'Expected 50 distinct queries'
t = d['Time (sec)']
assert t.notna().all() and (t >= 0).all()
for name, y, ylabel in [('query_latency', t, 'Query latency (s)'), ('cumulative_time', t.cumsum(), 'Cumulative latency (s)')]:
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.plot(d['query #'], y, marker='o', markersize=3, linewidth=1.3, label='MinMaxCache')
    ax.set(xlabel='Query index', ylabel=ylabel, title='MNF — 20 million records, PostgreSQL', xlim=(0,49))
    ax.grid(axis='y', alpha=.25); ax.legend(); fig.tight_layout()
    fig.savefig(out / f'mnf_20m_{name}.png', dpi=200); plt.close(fig)
d[['query #','from','to','width','height']].to_csv(out/'mnf_20m_workload.csv', index=False)
print(t.describe()); print('Total seconds:', t.sum())
