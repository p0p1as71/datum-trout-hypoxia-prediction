#!/usr/bin/env python3
"""Independent source aggregation, model and metrics check for L03-E03."""
import argparse,csv,hashlib,json,math
from collections import defaultdict
from datetime import datetime,timedelta
from pathlib import Path
import numpy as np
DT=timedelta(minutes=5)
LAGS=(0,12,24,36,72,144,288)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def close(a,b):
    if b is None or b=="":assert a is None,(a,b)
    else:assert a is not None and math.isclose(float(a),float(b),rel_tol=1e-8,abs_tol=1e-8),(a,b)
def raw(path,cut=None):
    rows=defaultdict(set)
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            t=datetime.fromisoformat(r["timestamp"])
            if cut is not None and t>=cut:continue
            rows[t].add((r["node_id"],float(r["temp_c"]),float(r["ph"]),float(r["do_mgL"]),r["events"]))
    buckets=defaultdict(list)
    for t,rr in rows.items():
        if len(rr)!=1:continue
        v=next(iter(rr))[3]
        if not math.isfinite(v) or v<0:continue
        k=t.replace(minute=t.minute//5*5,second=0,microsecond=0)+DT
        if cut is not None and k>cut:continue
        buckets[k].append(v)
    t=min(buckets);end=max(buckets);series={}
    while t<=end:
        vv=buckets[t];series[t]=math.fsum(vv)/len(vv) if len(vv)>=30 else None;t+=DT
    return series
def read_series(p):
    with p.open(newline="") as f:
        return {datetime.fromisoformat(t):float(v) if v else None for t,v in list(csv.reader(f))[1:]}
def candidate(s,h):
    result=[]
    for t,v in s.items():
        lag=[s.get(t-k*DT) for k in LAGS]
        if any(z is None for z in lag) or any(s.get(t+k*DT) is None for k in range(h+1)):continue
        phase=2*math.pi*(t.hour*60+t.minute)/1440
        result.append((t,[1,*lag,math.sin(phase),math.cos(phase)],s[t+h*DT]))
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument("sources",type=Path);p.add_argument("results",type=Path);a=p.parse_args()
    e=json.loads((a.results/"evidence.json").read_text())
    for name,m in e["inputs"].items():assert sha(a.sources/name)==m["sha256"]
    for name,m in e["outputs"].items():assert sha(a.results/name)==m["sha256"]
    with (a.sources/"raw_readings_new.csv").open(newline="") as f:cut=min(datetime.fromisoformat(r["timestamp"]) for r in csv.DictReader(f))
    train=raw(a.sources/"raw_readings.csv",cut);test=raw(a.sources/"raw_readings_new.csv")
    for name,ss in [("offline",train),("live",test)]:
        expected=read_series(a.results/f"{name}.csv");assert ss.keys()==expected.keys()
        for k,v in ss.items():close(v,expected[k])
    with (a.results/"forecasts.csv").open(newline="") as f: ff={(datetime.fromisoformat(r["origin"]),int(float(r["horizon_h"])*12),r["method"]):(float(r["predicted"]),float(r["actual"])) for r in csv.DictReader(f)}
    with (a.results/"summary.csv").open(newline="") as f: qq={(int(float(r["horizon_h"])*12),r["method"],r["threshold"]):r for r in csv.DictReader(f)}
    n=0;m=0
    for h in (12,36,72):
        tr=candidate(train,h);te=candidate(test,h)
        X=np.array([x for _,x,_ in tr]);Y=np.array([y for _,_,y in tr])
        # independent least-squares via orthogonal QR rather than direct SVD
        Q,R=np.linalg.qr(X);beta=np.linalg.solve(R,Q.T@Y)
        te_times=[t for t,_,_ in te];ix=set(te_times)
        for method in ("persistence","trend","ols"):
            preds={}
            for t,x,y in te:
                pred=test[t] if method=="persistence" else test[t]+h/12*(test[t]-test[t-12*DT]) if method=="trend" else float(np.dot(x,beta))
                z,actual=ff[(t,h,method)];close(pred,z);close(y,actual);preds[t]=pred;n+=1
            err=[pred-test[t+h*DT] for t,pred in preds.items()]
            for key,u in e["thresholds"].items():
                s=qq[(h,method,key)]
                crossings=[t for t,v in test.items() if v is not None and v<u and test.get(t-DT) is not None and test[t-DT]>=u]
                eligible=[t for t in crossings if all(t-i*DT in ix for i in range(1,h+1))]
                alarms=[t for t,pred in preds.items() if test[t]>=u and pred<u]
                alset=set(alarms);lead=[]
                for t in eligible:
                    av=[i for i in range(1,h+1) if t-i*DT in alset]
                    if av:lead.append(max(av)/12)
                groups=[]
                for t in alarms:
                    if groups and groups[-1][-1]==t-DT:groups[-1].append(t)
                    else:groups.append([t])
                false=sum(not any(t<j<=t+h*DT for t in g for j in crossings) for g in groups)
                metrics={"mae":math.fsum(abs(x) for x in err)/len(err),"rmse":math.sqrt(math.fsum(x*x for x in err)/len(err)),
                         "origins":len(te),"episodes":len(eligible),"detected":len(lead),"recall":len(lead)/len(eligible) if eligible else None,
                         "mean_lead_h":math.fsum(lead)/len(lead) if lead else None,"alarm_points":len(alarms),"false_alarm_groups":false,
                         "exposure_weeks":len(te)/2016,"false_per_week":false/(len(te)/2016)}
                for k,v in metrics.items():close(v,s[k])
                m+=1
    assert n==len(ff) and m==len(qq)
    print(json.dumps({"audit":"PASS","source_files_sha256":len(e["inputs"]),"output_files_sha256":len(e["outputs"]),"offline_grid_recomputed":len(train),"live_grid_recomputed":len(test),"forecasts_recomputed":n,"metric_rows_recomputed":m,"independent_method":"stdlib aggregation and explicit timestamp lookup; QR least-squares; independent alarm groups and event loop","scope":"Integrity and numeric reproduction, not field or biological validation."},indent=2))
if __name__=="__main__":main()
