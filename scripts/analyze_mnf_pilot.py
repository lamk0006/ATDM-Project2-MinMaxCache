"""Create pilot performance plots from the original MinMaxCache results CSV."""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

parser=argparse.ArgumentParser()
parser.add_argument('csv',type=Path)
parser.add_argument('--out',type=Path,default=Path('.'))
args=parser.parse_args()
args.out.mkdir(parents=True,exist_ok=True)
df=pd.read_csv(args.csv).sort_values('query #')
assert df['query #'].tolist()==list(range(50)), 'Expected exactly queries 0–49'
t=df['Time (sec)']
assert t.notna().all() and (t>=0).all()
q=df['query #']
for filename,y,ylabel,title in [
 ('mnf_400k_query_latency.png',t,'Execution time (s)','MinMaxCache: per-query execution time'),
 ('mnf_400k_cumulative_time.png',t.cumsum(),'Cumulative execution time (s)','MinMaxCache: cumulative execution time')]:
    fig,ax=plt.subplots(figsize=(8,3.5),layout='constrained')
    ax.plot(q,y,marker='o',markersize=3,linewidth=1.3)
    ax.set(xlabel='Query number',ylabel=ylabel,title=title,xlim=(0,49),ylim=(0,None))
    ax.grid(True,alpha=.25)
    fig.savefig(args.out/filename,dpi=300)
    plt.close(fig)
print('Queries:',len(t),'Total seconds:',t.sum(),'Mean:',t.mean(),'Median:',t.median(),'Min:',t.min(),'Max:',t.max())
