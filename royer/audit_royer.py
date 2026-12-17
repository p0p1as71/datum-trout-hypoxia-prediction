#!/usr/bin/env python3
"""Independent audit of delivered Royer v0.2 evidence (read-only inputs).
Requires NumPy and pandas. Does not read original Zenodo ZIP or decode Parquet.
"""
import argparse, csv, hashlib, json, platform
from pathlib import Path
import numpy as np
import pandas as pd

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def close(a,b):
    if not np.allclose(a,b,rtol=1e-10,atol=1e-10,equal_nan=True):
        raise ValueError(f'numeric mismatch: {a} versus {b}')

def audit(root, code=None):
    e=json.loads((root/'evidence.json').read_text())
    for name,m in e['tables'].items():
        for ext in ('csv','parquet'):
            if digest(root/f'{name}.{ext}') != m[f'{ext}_sha256']:
                raise ValueError(f'{name}.{ext}: hash mismatch')
        with (root/f'{name}.csv').open(newline='') as f:
            if sum(1 for _ in csv.reader(f))-1 != m['rows']:
                raise ValueError(f'{name}: row count mismatch')
    if code is not None and digest(code)!=e['code_sha256']:
        raise ValueError('script hash mismatch')
    a=pd.read_csv(root/'endpoints.csv')
    f=pd.read_csv(root/'forecasts.csv')
    s=pd.read_csv(root/'summary.csv')
    assert len(a)==696 and len(f)==2481 and len(s)==18
    assert a.time.is_unique and f[['origin','horizon_h','method']].duplicated().sum()==0
    assert not s[['horizon_h','method','threshold']].duplicated().any()
    hour=pd.to_datetime(a.time)
    for k,offset in [('in',18),('out',0)]:
        raw=pd.to_datetime(a[f'TIME_raw_{k}'])
        assert raw.equals(pd.to_datetime(a[f'TIME_{k}']))
        assert raw.equals(pd.to_datetime(a[f'time_observed_{k}']))
        assert (raw-hour).eq(pd.Timedelta(seconds=offset)).all()
        assert raw.is_unique
    assert hour.diff().iloc[1:].eq(pd.Timedelta(hours=1)).all()
    xin=a['ODO.mg.L_in'].to_numpy()
    y=a['ODO.mg.L_out'].to_numpy()
    assert np.isfinite(xin).all() and np.isfinite(y).all()
    close(xin-y,a.delta_od_mg_l)
    for name,col in [('ODO.mg.L_in',xin),('ODO.mg.L_out',y),('delta_od_mg_l',xin-y)]:
        close([col.min(),col.mean(),col.max()],[e['endpoint_stats'][name][k] for k in ('min','mean','max')])
    cut=int(.6*len(y))
    assert cut==e['train_rows']
    thresholds={'illustrative_6mg_l':6.,'training_p05':float(np.quantile(y[:cut],.05))}
    close(thresholds['training_p05'],e['thresholds']['training_p05'])
    i=np.arange(len(y))
    ys=pd.Series(y)
    X=pd.DataFrame({'const':1.,**{f'lag_{lag}':ys.shift(lag) for lag in (0,1,2,3,6,12,24)},'sin':np.sin(i*np.pi/12),'cos':np.cos(i*np.pi/12)}).to_numpy()
    checked=0
    max_delta=0.
    for h in (1,3,6):
        origin=np.arange(cut,len(y)-h)
        tr=np.arange(24,cut-h)
        beta=np.linalg.lstsq(X[tr],y[tr+h],rcond=None)[0]
        for method,p in [('persistence',y[origin]),('trend',y[origin]+h*(y[origin]-y[origin-1])),('ols',X[origin]@beta)]:
            q=f[(f.horizon_h==h)&(f.method==method)].sort_values('origin')
            assert np.array_equal(q.origin,origin)
            close(q.actual,y[origin+h]); close(q.predicted,p)
            max_delta=max(max_delta,float(np.max(abs(q.predicted-p))))
            for threshold,u in thresholds.items():
                ss=s[(s.horizon_h==h)&(s.method==method)&(s.threshold==threshold)].iloc[0]
                events=[j for j in range(len(y)) if y[j]<u and (j==0 or y[j-1]>=u)]
                # Full leading-window eligibility used in the original protocol.
                eligible=[j for j in events if cut+h<=j<=origin[-1]+1]
                alarms=[int(j) for j,v in zip(origin,p) if y[j]>=u and v<u]
                leads=[max(j-k for k in alarms if j-h<=k<j) for j in eligible if any(j-h<=k<j for k in alarms)]
                groups=[]
                for alarm in alarms:
                    if groups and alarm==groups[-1][-1]+1: groups[-1].append(alarm)
                    else: groups.append([alarm])
                false=sum(not any(k<j<=k+h for k in group for j in events) for group in groups)
                d=p-y[origin+h]
                computed=[u,np.abs(d).mean(),np.sqrt(np.mean(d*d)),len(eligible),len(leads),len(leads)/len(eligible) if eligible else np.nan,np.mean(leads) if leads else np.nan,false,len(origin)/168]
                close(computed,ss[['threshold_mg_l','mae','rmse','episodes','detected','recall','mean_lead_h','false_alarm_groups','exposure_weeks']].to_numpy(float))
                checked+=1
    return {'audit':'PASS','scope':'CSV numeric recalculation from received derived endpoints; SHA256 of CSV and Parquet bytes; not an original ZIP rerun or independent Parquet decode','python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'source_doi':e['source_doi'],'source_md5_recorded':e['source_md5'],'source_sha256_recorded':e['source_sha256'],'code_sha256_match':code is not None,'six_file_hashes_match':True,'pairs':len(a),'forecast_rows_recalculated':len(f),'summary_rows_recalculated':checked,'max_absolute_prediction_difference_mg_l':max_delta,'dataset_start':str(hour.iloc[0]),'dataset_end':str(hour.iloc[-1]),'train_rows':cut,'test_rows':len(a)-cut,'threshold_mg_l':thresholds,'delta_signs':{'in_gt_out':int((xin>y).sum()),'in_lt_out':int((xin<y).sum()),'equal':int((xin==y).sum())},'out_below_6_all_rows':int((y<6).sum()),'in_below_6_all_rows':int((xin<6).sum()),'parquet_semantic_check':'reported passed by original execution; independent decode unavailable','limits':['Source SHA256 recorded in evidence, original ZIP not supplied to audit.','Original execution lacks dependency versions in evidence.','No physical clock correction, source instrument validation or independent field validation.','No external validation; threshold is relative, not biological hypoxia. Persistence cannot generate a pre-crossing alarm under this rule.','Finite CSV decimal precision; numeric tolerance 1e-10.']}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('evidence_dir',type=Path)
    p.add_argument('--code',type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.evidence_dir,a.code),indent=2))
