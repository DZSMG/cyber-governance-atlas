"""Build S5 supplemental tables locally. Never edit candidate inputs or the sealed preview."""
from pathlib import Path
import argparse, csv, hashlib, json
import numpy as np
import pandas as pd
repo=Path(__file__).resolve().parents[2]
root=repo.parent
s2=root/'interim_v24/s2_r01'
import os
run_name=os.environ.get('CGA_S3_RUN','s3_r05')
if not run_name.startswith('s3_') or not run_name.replace('_','').isalnum():
 raise ValueError('Invalid S3 workspace name')
workspace=root/'interim_v24'/run_name
s3=workspace/'main/data'
src=workspace/'delivery/main'
here=Path(__file__).parent
from collections import Counter
def rows(p):
 with p.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def original(x):return repo/'data/interim/item1c_v2'/f"{x['cik']}_{x['accession']}.txt"
def cell(x):return ''.join(str(int(x[k]=='True')) for k in ['reports_to_disclosed','freq_quarterly'])
def select(main,pending):
 risks={r['accession']:r['risks'] for r in pending}
 selected=[]
 for c in ['11','10','01','00']:
  for size in ['Large','Mid','Small']:
   for edge in [True,False]:
    pool=[x for x in main if cell(x)==c and x['size_bucket'].startswith(size) and x['review']==('pending_review' if edge else 'v3')]
    def key(x):
     risk=risks.get(x['accession'],'')
     return (edge and 'multiple_roles' not in risk and 'compound' not in risk,hashlib.sha256(('S5|'+x['accession']).encode()).hexdigest())
    x=min(pool,key=key);selected.append((x,risks.get(x['accession'],'ordinary')))
 return selected

def load(f):
 return pd.read_csv(f,dtype={'cik':str},low_memory=False)
def js(p):return json.loads(p.read_bytes())
def tabulate(d):
 counts={}
 for size,block in [('all',d),*d.groupby('size_bucket')]:
  counts[size]={a+b:int(((block.reports_to_disclosed==bool(int(a)))&(block.freq_quarterly==bool(int(b)))).sum()) for a in '10' for b in '10'}
  assert sum(counts[size].values())==len(block)
 return counts
def agreement(d,features):
 # R6 ranks all companies together. Also re-rank each size group separately.
 m=d.maturity_score.reset_index(drop=True)
 a=d[features].astype(float).to_numpy()
 z=(a-a.mean(0))/a.std(0)
 pc=pd.Series(z @ np.linalg.svd(z,full_matrices=False)[2][0])
 if pc.corr(m,method='spearman')<0:pc=-pc
 variants=[pd.Series(a.mean(1)),((d.score_organization+d.score_process)/2).reset_index(drop=True),pc]
 def band(s):return pd.qcut(s.rank(method='first'),3,labels=False)
 result=[]
 for label,score in zip(['checklist','org_process','pc1'],variants):
  for group,ix in [('all',m.index),*d.reset_index(drop=True).groupby('size_bucket').groups.items()]:
   ref=band(m.loc[ix]);new=band(score.loc[ix]);k=int((new==ref).sum())
   result.append(dict(score=label,group=group,n=len(ix),k=k,same=round(100*k/len(ix),1),spearman=round(float(score.loc[ix].corr(m.loc[ix],method='spearman')),4)))
 return result
def length_panel(d,site):
 usable=d[d.text_usable]
 p=usable[usable.groupby("cik").cohort.transform("nunique")==3]
 y=[p[p.cohort==key].set_index('cik').sort_index() for key in ('Y1','Y2','Y3')]
 assert all(len(i)==2146 and i.index.is_unique and i.index.equals(y[0].index) for i in y)
 a,_,b=y
 assert (a.words>0).all() and (b.words>0).all()
 result=[]
 for threshold in [10,20]:
  delta=100*(b.words-a.words); cutoff=threshold*a.words
  groups={'shorter':delta< -cutoff,'stable':delta.abs()<=cutoff,'longer':delta>cutoff}
  assert sum(int(mask.sum()) for mask in groups.values())==2146
  for metric in site['change']:
   k=metric['source_key']
   assert not a[k].isna().any() and not b[k].isna().any()
   x=a[k].astype(int);z=b[k].astype(int)
   assert np.isclose(round(100*float((z-x).mean()),1),metric['net'])
   for name,mask in groups.items():
    n=int(mask.sum()); x1=int(x[mask].sum());x3=int(z[mask].sum())
    result.append(dict(cutoff=threshold,metric=metric['f'],group=name,n=n,y1=x1,y3=x3,p1=round(100*x1/n,1),p3=round(100*x3/n,1),pp=round(100*(x3-x1)/n,1)))
 return result
def build(dest):
 site=js(src/'site.json');reg=js(src/'register.json')
 base=load(s2/'main.csv');strict=load(s2/'strict.csv')
 assert base.cik.is_unique and strict.cik.is_unique
 assert (base.reports_to_disclosed==(base.reports_to!='Unspecified')).all()
 assert (base.freq_quarterly==(base.board_reporting_freq=='quarterly_or_more')).all()
 counts=tabulate(base)
 for r in site['supervisor_quarterly']:
  group='all' if r['group']=='all' else next(k for k in counts if k[0].lower()==r['group'][0].lower())
  code=str(int(r['supervisor']))+str(int(r['quarterly']))
  assert counts[group][code]==r['k'] and sum(counts[group].values())==r['n']
 sample=select(rows(s2/'main.csv'),rows(s2/'review_queue.csv'))
 notes=rows(here/'audit.csv');assert len(notes)==len(sample)==24
 for (x,risk),review in zip(sample,notes):
  assert x['accession']==review['accession'] and x['ticker']==review['ticker'] and risk==review['risk'] and review['cell']==cell(x)
  assert hashlib.sha256(original(x).read_bytes()).hexdigest()==review['sha256']
 statuses=Counter(i['status'] for i in notes)
 keys=list(load(s3/'output/russell3000/change_vs_noise_v3.csv').query("tier=='结论'").feature)
 assert len(keys)==11 and base.cik.is_monotonic_increasing
 scores=agreement(base,keys)
 assert [v['same']for v in scores if v['group']=='all']==[b['baseline'] for b in reg['baselines'] if b['rec_id']=='R6']
 panel=length_panel(load(s3/'curated/russell3000_v3/disclosures.csv'),site)
 before,after,pair=[r for r in rows(s3/'output/russell3000/events_descriptive_v3.csv') if r['section'].startswith('prior_incident_mentioned')]
 event={k:[int(r['k']),int(r['n'])] for k,r in zip(['before','after','pair'],[before,after,pair])}
 assert event=={'before':[8,50],'after':[25,48],'pair':[4,14]}
 payload=dict(event=event,counts=counts,strict=tabulate(strict),review=dict(statuses),sample=len(sample),pending=int((base.review=='pending_review').sum()),scores=scores,features=keys,length=panel)
 dest.mkdir(exist_ok=True,parents=True)
 for title,table in [('length',panel),('weights',scores)]:
  with (dest/(title+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=table[0]);w.writeheader();w.writerows(table)
 (dest/'s5.json').write_bytes((json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode())
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('dest',type=Path)
 d=ap.parse_args().dest
 if d.exists():raise SystemExit('Use a fresh output folder')
 build(d)
