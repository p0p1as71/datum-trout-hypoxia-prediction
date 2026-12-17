#!/usr/bin/env python3
"""Read-only exploratory L03-E03 forecasting test of published tilapia measurements."""
import hashlib,json,argparse,tempfile,platform
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
import pandas as pd
COMMIT="d95207b6f129c3de1f426ec90eed5a38f46832b8"
FILES={"raw_readings.csv":("data/raw/offline/raw_readings.csv","2c0eed3dcda3d338f48e643f35dbc07b3664264f"),
       "raw_readings_new.csv":("data/raw/live/raw_readings_new.csv","24682fcec080ddefbfc1bdf3ab1a480f68559701"),
       "aggregated_data.csv":("data/processed/aggregated_data.csv","10bcf13124fb02a2ab8d1183bdcab3394fba1f70")}
LAGS=(0,12,24,36,72,144,288)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def blob(p):
    b=Path(p).read_bytes();return hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
def raw(p):
    d=pd.read_csv(p);assert set(d)=={"timestamp","node_id","temp_c","ph","do_mgL","events"}
    assert d.node_id.nunique()==1
    d["t"]=pd.to_datetime(d.timestamp,format="mixed",errors="raise")
    assert d.t.notna().all()
    return d
def series(d,cut=None):
    original=len(d);orig_min=str(d.t.min());orig_max=str(d.t.max())
    if cut is not None:d=d[d.t<cut].copy()
    removed_after=original-len(d)
    d=d.sort_values("t")
    before=len(d);d=d.drop_duplicates(subset=["t","node_id","temp_c","ph","do_mgL","events"]);identical=before-len(d)
    conflict=d.t.duplicated(keep=False);nconf=int(conflict.sum());d=d[~conflict].copy()
    v=pd.to_numeric(d.do_mgL,errors="raise");valid=np.isfinite(v)&(v>=0)
    invalid=int((~valid).sum());d=d.loc[valid].copy()
    assert d.t.is_unique and d.t.is_monotonic_increasing
    agg=d.set_index("t")["do_mgL"].resample("5min",label="right",closed="left").agg(["mean","count"])
    y=agg["mean"].where(agg["count"]>=30)
    assert y.index.is_unique
    q=dict(raw_original_rows=original,raw_original_start=orig_min,raw_original_end=orig_max,
           excluded_at_or_after_live_start=removed_after,identical_duplicate_rows_removed=identical,
           conflicting_timestamp_rows_removed=nconf,invalid_do_rows=invalid,used_raw_rows=len(d),
           grid_windows=len(y),valid_windows=int(y.notna().sum()),invalid_windows=int(y.isna().sum()),
           min_valid_mean=float(y.min()),max_valid_mean=float(y.max()),valid_mean_below_6=int((y<6).sum()),
           start_window_close=str(y.index[0]),end_window_close=str(y.index[-1]))
    return y,q
def features(y):
    idx=y.index;phase=2*np.pi*(idx.hour*60+idx.minute)/1440
    return np.column_stack([np.ones(len(y)),*[y.shift(k) for k in LAGS],np.sin(phase),np.cos(phase)])
def origins(y,h):
    X=features(y);v=y.to_numpy(float);cand=np.arange(len(y)-h)
    # Full future coverage is an eligibility check, NOT a forecast input.
    future_ok=pd.Series(np.isfinite(v).astype(int)).rolling(h+1,min_periods=h+1).sum().to_numpy()[cand+h]==h+1
    ok=np.isfinite(X[cand]).all(axis=1)&future_ok
    return cand[ok],X
def groups(ix):
    if not len(ix):return []
    return np.split(ix,np.flatnonzero(np.diff(ix)!=1)+1)
def evaluate(y,idx,f,h,u):
    v=y.to_numpy(float);low=np.isfinite(v)&(v<u)
    crossing=np.flatnonzero(low & np.r_[False,np.isfinite(v[:-1])&(v[:-1]>=u)])
    ix=set(idx.tolist());events=[e for e in crossing if all(k in ix for k in range(e-h,e))]
    aidx=idx[(v[idx]>=u)&(f<u)]
    leads=[(e-min(k for k in aidx if e-h<=k<e))/12 for e in events if any(e-h<=k<e for k in aidx)]
    false=sum(not any(k<e<=k+h for k in group for e in crossing) for group in groups(aidx))
    err=f-v[idx+h]
    return dict(mae=float(np.abs(err).mean()),rmse=float(np.sqrt((err**2).mean())),
                origins=len(idx),episodes=len(events),detected=len(leads),recall=len(leads)/len(events) if events else None,
                mean_lead_h=float(np.mean(leads)) if leads else None,alarm_points=len(aidx),false_alarm_groups=false,
                exposure_weeks=len(idx)/2016,false_per_week=false/(len(idx)/2016))
def main():
    p=argparse.ArgumentParser();p.add_argument("--source-dir",required=True,type=Path);p.add_argument("--output-root",required=True,type=Path);a=p.parse_args()
    inputs={}
    for name,(path,expected) in FILES.items():
        f=a.source_dir/name
        if blob(f)!=expected:raise ValueError(f"{name}: Git blob mismatch")
        inputs[name]={"git_blob":expected,"sha256":sha(f),"bytes":f.stat().st_size,"url":f"https://raw.githubusercontent.com/AhmedTheNetCoder/DO-Forecasting-Tilapia-Dataset/{COMMIT}/{path}"}
    train0=raw(a.source_dir/"raw_readings.csv");test0=raw(a.source_dir/"raw_readings_new.csv")
    train,qtrain=series(train0,test0.t.min());test,qtest=series(test0)
    # Exclude an incomplete offline window if its close is past first live timestamp.
    late=train.index>test0.t.min()
    qtrain["additional_windows_excluded_for_boundary"]=int((late&train.notna()).sum());train=train.loc[~late]
    qtrain.update(grid_windows=len(train),valid_windows=int(train.notna().sum()),invalid_windows=int(train.isna().sum()),valid_mean_below_6=int((train<6).sum()),min_valid_mean=float(train.min()),max_valid_mean=float(train.max()),end_window_close=str(train.index[-1]))
    assert len(train)>0 and train.index.max()<test.index.min()
    threshold={"illustrative_6mg_l":6.,"offline_p05":float(train.quantile(.05))}
    results=[]; forecasts=[]; fits=[]
    for h in (12,36,72):
        tr,Xtr=origins(train,h);te,Xte=origins(test,h)
        p=Xtr.shape[1];rank=int(np.linalg.matrix_rank(Xtr[tr])) if len(tr) else 0
        if len(tr)<2*p or rank!=p or not len(te):
            fits.append({"horizon_h":h/12,"train_origins":len(tr),"test_origins":len(te),"rank":rank,"status":"INSUFFICIENT"})
            continue
        vt=train.to_numpy(float);v=test.to_numpy(float)
        beta=np.linalg.lstsq(Xtr[tr],vt[tr+h],rcond=None)[0]
        fits.append({"horizon_h":h/12,"train_origins":len(tr),"test_origins":len(te),"rank":rank,"status":"evaluated","coefficients":beta.tolist()})
        for method,f in [("persistence",v[te]),("trend",v[te]+(h/12)*(v[te]-v[te-12])),("ols",Xte[te]@beta)]:
            for k,u in threshold.items():results.append(dict(horizon_h=h/12,method=method,threshold=k,threshold_mg_l=u,**evaluate(test,te,f,h,u)))
            forecasts.extend(dict(origin=str(test.index[t]),horizon_h=h/12,method=method,predicted=float(z),actual=float(v[t+h])) for t,z in zip(te,f))
    if not results: raise ValueError("No eligible forecast horizon; preserve failure, no scoring")
    out=Path(tempfile.mkdtemp(prefix="L03-E03-Tilapia-",dir=a.output_root))
    outputs={}
    for name,d in {"summary":pd.DataFrame(results),"forecasts":pd.DataFrame(forecasts),"offline":train.to_frame("do_mean"),"live":test.to_frame("do_mean")}.items():
        f=out/f"{name}.csv";d.to_csv(f,index=(name in ("offline","live")),float_format="%.12g");outputs[f.name]={"rows":len(d),"sha256":sha(f)}
    agg=pd.read_csv(a.source_dir/"aggregated_data.csv");tt=pd.to_datetime(agg.timestamp)
    meta={"study":"L03-E03","classification":"exploratory external method replication; different species; refitted models","utc":datetime.now(timezone.utc).isoformat(),
          "source_doi":"10.3390/s26134242","source_commit":COMMIT,"source_license":"CC BY 4.0 per repository","inputs":inputs,
          "source_aggregate_excluded":{"observed_rows":len(agg),"documented_rows":3041,"start":str(tt.min()),"end":str(tt.max()),"reason":"date and row count mismatch"},
          "quality":{"offline":qtrain,"live":qtest},"thresholds":threshold,"fits":fits,"outputs":outputs,
          "code_sha256":sha(__file__),"protocol_sha256":sha(Path(__file__).with_name("PROTOCOL_L03_E03_ES_EN.md")),
          "versions":{"python":platform.python_version(),"numpy":np.__version__,"pandas":pd.__version__},
          "limitations":"No biological hypoxia labels; no trout field validation; low DO only. Training offline before first live time; source aggregate discrepancy and offline timestamps beyond live start retained in evidence. No tuning on live."}
    (out/"evidence.json").write_text(json.dumps(meta,indent=2)+"\n")
    print("L03 E03",out);print(json.dumps(meta["quality"],indent=2));print(json.dumps(fits,indent=2));print(pd.DataFrame(results).to_string(index=False))
if __name__=="__main__":main()
