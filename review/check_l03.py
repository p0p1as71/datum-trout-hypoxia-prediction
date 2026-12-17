#!/usr/bin/env python3
"""Post-hoc sensitivity: require uninterrupted 24-h history, and quantify evaluation coverage. Uses verified derived grids; no tuning."""
import argparse,csv,hashlib,json,math,sqlite3
from pathlib import Path
import numpy as np
from datetime import datetime
p=argparse.ArgumentParser();p.add_argument('run',type=Path);a=p.parse_args();root=a.run
meta=json.loads((root/'evidence.json').read_text());
for name,m in meta['outputs'].items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==m['sha256']
def read(name):
 r=list(csv.reader((root/(name+'.csv')).open()))[1:];return [datetime.fromisoformat(x[0]) for x in r],np.array([float(x[1]) if x[1] else np.nan for x in r])
def assess(t,y,h,strict):
 feat=[];available=[]
 for i in range(288,len(y)-h):
  lag=[y[i-k] for k in (0,12,24,36,72,144,288)]
  if not np.isfinite(lag).all():continue
  if strict and not np.isfinite(y[i-288:i+1]).all():continue
  available.append(i)
  if not np.isfinite(y[i:i+h+1]).all():continue
  ph=2*math.pi*(t[i].hour*60+t[i].minute)/1440
  feat.append((i,[1,*lag,math.sin(ph),math.cos(ph)]))
 return np.array([i for i,_ in feat]),np.array([x for _,x in feat]),len(available)
def groups(ix):
 g=[]
 for k in ix:
  if g and g[-1][-1]==k-1:g[-1].append(k)
  else:g.append([k])
 return g
trt,tr=read('offline');tet,te=read('live');res=[]
for strict in (False,True):
 for h in (12,36,72):
  i,X,ntr=assess(trt,tr,h,strict);j,Z,nte=assess(tet,te,h,strict);assert len(i)>2*X.shape[1]
  q,r=np.linalg.qr(X);assert np.linalg.matrix_rank(r)==X.shape[1];b=np.linalg.solve(r,q.T@tr[i+h]);
  for method,f in [('persistence',te[j]),('trend',te[j]+h/12*(te[j]-te[j-12])),('ols',Z@b)]:
   for threshold,u in meta['thresholds'].items():
    crossing=[k for k in range(1,len(te)) if np.isfinite(te[k-1:k+1]).all() and te[k-1]>=u and te[k]<u]; idx=set(j);eligible=[k for k in crossing if all(i in idx for i in range(k-h,k))];alarms=j[(te[j]>=u)&(f<u)];leads=[max((k-i for i in alarms if k-h<=i<k),default=0)/12 for k in eligible];false=sum(not any(i<k<=i+h for i in group for k in crossing) for group in groups(alarms));err=f-te[j+h]
    res.append(dict(history='full_24h' if strict else 'exact_lags',hours=h/12,method=method,threshold=threshold,train=len(i),train_available=ntr,origins=len(j),origins_with_causal_features=nte,excluded_future_gaps=nte-len(j),all_observed_crossings=len(crossing),eligible=len(eligible),detected=int(sum(x>0 for x in leads)),false_groups=false,mae=float(np.mean(abs(err))),rmse=float(np.sqrt(np.mean(err**2))),negative_predictions=int((f<0).sum())))
orig={(float(s['horizon_h']),s['method'],s['threshold']):s for s in csv.DictReader((root/'summary.csv').open())}
for row in res:
 if row['history']=='exact_lags':
  s=orig[(row['hours'],row['method'],row['threshold'])]
  for k,o in [('origins','origins'),('eligible','episodes'),('detected','detected'),('false_groups','false_alarm_groups'),('mae','mae'),('rmse','rmse')]:assert math.isclose(row[k],float(s[o]),abs_tol=1e-8,rel_tol=1e-8),(row,s)
with sqlite3.connect(':memory:') as con:
 con.execute('create table series (split text, t text, od real)')
 con.executemany('insert into series values (?,?,?)',[(n,t.isoformat(),float(v) if np.isfinite(v) else None) for n,ts,ys in [('offline',trt,tr),('live',tet,te)] for t,v in zip(ts,ys)])
 sql=con.execute('select split,count(*),count(od),sum(od<6),min(od) from series group by split order by split').fetchall()
print(json.dumps(dict(audit='PASS',scope='post-hoc sensitivity, derived grids, QR and SQL; no tuning or changed original result',sqlite_grid_summary=sql,results=res,versions={'numpy':np.__version__,'sqlite':sqlite3.sqlite_version},original_hashes_verified=len(meta['outputs'])),indent=2))
