#!/usr/bin/env python3
"""Exploratory simulations. No operational control. / Simulaciones exploratorias."""
from pathlib import Path
import argparse, hashlib, json, itertools, platform, tempfile
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
NSTEP=7*24*4; TH=6.; H=(4,12,24)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def starts(a): return np.flatnonzero(a & ~np.r_[False,a[:-1]])
def groups(a):
    z=np.r_[False,a,False].astype(int);return zip(np.flatnonzero(np.diff(z)==1),np.flatnonzero(np.diff(z)==-1))
def l02():
    rows=[]; profiles=[]; Q=10.; B=564.; q=np.array([.65,.35])*Q; cin=8.
    for demand,bot,axial,mix,add in itertools.product((100,160,220),(.35,.8),('uniform','upstream'),(0.,.2,1.),(0.,1.)):
        total=B*demand/3600.; key=f'{demand}-{bot}-{axial}-{mix}-{add}'
        for n in (1,2,5,10,20,40):
            c=np.array([cin,cin]); x=(np.arange(n)+.5)/n; w=np.ones(n) if axial=='uniform' else 2*(1-x);w/=w.sum();m=mix*Q/n
            arr=[c.copy()]; A=np.array([[q[0]+m,-m],[-m,q[1]+m]])
            for i in range(n):
                injection=q*add if i==n//2 else np.zeros(2)
                sink=total*w[i]*np.array([1-bot,bot]);c=np.linalg.solve(A,q*c+injection-sink);arr.append(c.copy())
            arr=np.array(arr); outlet=float(q@c/Q); expected=cin+add-total/Q; residual=abs(q@c-Q*cin-Q*add+total)/max(total,1e-12)
            assert residual<.001
            minimum=float(arr.min()); rows.append(dict(scenario=key,demand_mg_kg_h=demand,bottom_share=bot,axial=axial,mixing_ratio=mix,addition_equiv_mg_l=add,n=n,mixed_outlet=outlet,minimum=minimum,overestimate=outlet-minimum,bottom_outlet=c[1],residual=residual,physical=minimum>=0))
            if n==40:
                for i,(top,botv) in enumerate(arr): profiles.append(dict(scenario=key,x=i/n,top=top,bottom=botv))
    df=pd.DataFrame(rows); ref=df[df.n==40].set_index('scenario').minimum;df['delta_to_n40']=abs(df.minimum-df.scenario.map(ref));return df,pd.DataFrame(profiles)

def series(rng,kind):
    t=np.arange(NSTEP); y=8.5+.35*np.sin(2*np.pi*t/96-.8); noise=np.zeros(NSTEP)
    for i in range(1,NSTEP): noise[i]=.8*noise[i-1]+rng.normal(0,.05)
    y+=noise
    if kind!='clean':
        for d in range(7):
            onset=d*96+int(rng.integers(16,56));amp=rng.uniform(2.2,3.2); duration=16 if kind=='gradual' else 1
            for i in range(duration+16):
                j=onset+i
                if j>=NSTEP:break
                frac=(i+1)/duration if i<duration else 1-(i-duration+1)/16
                y[j]-=amp*frac
    return y

def features(y,idx):
    return np.column_stack([np.ones(len(idx)),*[y[idx-l] for l in (0,1,4,8,16)],np.sin(2*np.pi*idx/96),np.cos(2*np.pi*idx/96)])
def l03():
    kinds=('clean','gradual','abrupt'); training=[]; testing=[]
    for seed,n,store in ((2026121501,20,training),(2026121502,30,testing)):
        rng=np.random.default_rng(seed)
        for k in kinds:
            for j in range(n):store.append((k,j,series(rng,k)))
    rows=[]; times=[]; preds=[]
    for split,data in [('train',training),('test',testing)]:
        for k,j,y in data:
            times.extend(dict(split=split,kind=k,rep=j,t=i,od=v) for i,v in enumerate(y))
    for h in H:
        idx=np.arange(16,NSTEP-h);X=np.concatenate([features(y,idx) for _,_,y in training]);target=np.concatenate([y[idx+h] for _,_,y in training]);beta=np.linalg.lstsq(X,target,rcond=None)[0]
        for k,j,y in testing:
            onset=starts(y<TH); onsets=onset[(onset>=idx[0]+h)&(onset<=idx[-1]+1)];
            for method,p in [('persistence',y[idx]),('trend',y[idx]+h*(y[idx]-y[idx-4])/4),('ols',features(y,idx)@beta)]:
                error=p-y[idx+h]; alert=(y[idx]>=TH)&(p<TH); aidx=idx[alert];lead=[]
                for e in onsets:
                    cand=aidx[(aidx>=e-h)&(aidx<e)]
                    if len(cand):lead.append((e-cand.min())/4)
                false=0
                # Only origins with fully observable horizon; events in that horizon, including boundary events.
                for a,b in groups(alert):
                    if not any(np.any((onset>t)&(onset<=t+h)) for t in idx[a:b]):false+=1
                rows.append(dict(kind=k,rep=j,hours=h/4,method=method,origins=len(idx),mae=np.abs(error).mean(),rmse=np.sqrt(np.mean(error**2)),episodes=len(onsets),detected=len(lead),lead_sum=sum(lead),false_alarm_groups=false,exposure_weeks=len(idx)/NSTEP))
                if j==0:
                    preds.extend(dict(kind=k,rep=j,hours=h/4,method=method,t=int(t),pred=float(v),actual=float(a),alert=bool(al)) for t,v,a,al in zip(idx,p,y[idx+h],alert))
    d=pd.DataFrame(rows); agg=d.groupby(['kind','hours','method'],sort=True).agg(series=('rep','count'),mae=('mae','mean'),rmse=('rmse',lambda x:np.sqrt(np.mean(x*x))),episodes=('episodes','sum'),detected=('detected','sum'),lead_sum=('lead_sum','sum'),false_alarm_groups=('false_alarm_groups','sum'),exposure_weeks=('exposure_weeks','sum')).reset_index();agg['recall']=agg.detected/agg.episodes.replace(0,np.nan);agg['mean_lead_h']=agg.lead_sum/agg.detected.replace(0,np.nan);agg['false_per_week']=agg.false_alarm_groups/agg.exposure_weeks;return d,agg,pd.DataFrame(times),pd.DataFrame(preds)

def sustained(a,n=4):return np.convolve(a.astype(int),np.ones(n,dtype=int),'full')[:len(a)]==n

def l04():
    rng=np.random.default_rng(2026121503);rows=[]; times=[]
    for kind in ('clean','drift','spike','stuck','missing','common_drift'):
        for j in range(30):
            y=series(rng,'gradual' if j%2==0 else 'abrupt');a=y+rng.normal(0,.04,NSTEP);b=y+rng.normal(0,.04,NSTEP);start=192;end=480;sign=rng.choice((-1,1));label=np.zeros(NSTEP,dtype=bool)
            if kind in ('drift','common_drift'):
                drift=sign*np.linspace(0,.5,end-start);a[start:end]+=drift;label[start:end]=True
                if kind=='common_drift':b[start:end]+=drift
            elif kind=='spike':end=start+4;a[start:end]+=sign*1.2;label[start:end]=True
            elif kind=='stuck':end=start+32;a[start:end]=a[start-1];label[start:end]=True
            elif kind=='missing':end=start+32;a[start:end]=np.nan;label[start:end]=True
            delta=np.abs(np.diff(a,prepend=a[0])); rules=(delta>.6)|sustained(delta==0,4)|~np.isfinite(a); pair=rules|sustained(np.abs(a-b)>.3,4)
            # Alert group counted false only if it never overlaps labelled fault (including recovery transitions counted separately).
            for name,al in [('single',rules),('redundant',pair)]:
                candidates=np.flatnonzero(al&label);false=sum(not label[x:z].any() for x,z in groups(al));rows.append(dict(kind=kind,rep=j,method=name,episodes=int(label.any()),detected=int(len(candidates)>0),delay_h=(candidates[0]-start)/4 if len(candidates) else np.nan,false_groups=false,clean_weeks=(~label).sum()/NSTEP))
            times.extend(dict(kind=kind,rep=j,t=i,true_od=y[i],sensor_a=a[i],sensor_b=b[i],fault=bool(label[i]),single_alert=bool(rules[i]),redundant_alert=bool(pair[i])) for i in range(NSTEP))
    d=pd.DataFrame(rows);agg=d.groupby(['kind','method']).agg(series=('rep','count'),episodes=('episodes','sum'),detected=('detected','sum'),mean_delay_h=('delay_h','mean'),false_groups=('false_groups','sum'),clean_weeks=('clean_weeks','sum')).reset_index();agg['recall']=agg.detected/agg.episodes.replace(0,np.nan);agg['false_per_clean_week']=agg.false_groups/agg.clean_weeks;return d,agg,pd.DataFrame(times)

def compute():
    a,b=l02();c,d,e,f=l03();g,h,i=l04();return dict(L02_scenarios=a,L02_profiles=b,L03_replicates=c,L03_summary=d,L03_series=e,L03_example_predictions=f,L04_replicates=g,L04_summary=h,L04_series=i)

def figures(tables,out):
    p=out/'figures';p.mkdir()
    for lang in ('es','en'):
        es=lang=='es';d=tables['L02_profiles'];fig,ax=plt.subplots(figsize=(8,4.6))
        for scenario,label in [('160-0.8-uniform-0.2-0.0','sin aporte / no addition'),('160-0.8-uniform-0.2-1.0','aporte medio / mid addition')]:
            x=d[d.scenario==scenario];ax.plot(x.x,x.top,label=('superficie / surface, '+label));ax.plot(x.x,x.bottom,'--',label=('fondo / bottom, '+label))
        ax.set(xlabel='Posición relativa' if es else 'Relative position',ylabel='OD (mg/L)' if es else 'DO (mg/L)',title='L02 · Perfil simulado de dos capas' if es else 'L02 · Simulated two-layer profile');ax.grid(alpha=.25);ax.legend(fontsize=8);fig.tight_layout();fig.savefig(p/f'L02_{lang}.png',dpi=150);plt.close(fig)
        d=tables['L03_summary'];fig,axs=plt.subplots(1,2,figsize=(10,4.5));
        for a,k in zip(axs,('gradual','abrupt')):
            for m in ('persistence','trend','ols'):
                x=d[(d.kind==k)&(d.method==m)];a.plot(x.hours,x.mae,marker='o',label=m)
            a.set(title=k,xlabel='Horas' if es else 'Hours',ylabel='MAE (mg/L)');a.grid(alpha=.25);a.legend()
        fig.suptitle('L03 · Pronóstico simulado' if es else 'L03 · Synthetic forecasting');fig.tight_layout();fig.savefig(p/f'L03_{lang}.png',dpi=150);plt.close(fig)
        d=tables['L04_summary'];d=d[d.kind!='clean'];fig,ax=plt.subplots(figsize=(9,4.5));k=['drift','spike','stuck','missing','common_drift'];x=np.arange(len(k));
        for j,m in enumerate(('single','redundant')):
            vals=d[d.method==m].set_index('kind').loc[k,'recall'];ax.bar(x+(j-.5)*.35,vals,width=.35,label=m)
        ax.set_xticks(x,k,rotation=12);ax.set_ylim(0,1.05);ax.set(ylabel='Recall',title='L04 · Detección simulada de episodios' if es else 'L04 · Synthetic event detection');ax.legend();fig.tight_layout();fig.savefig(p/f'L04_{lang}.png',dpi=150);plt.close(fig)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output-root',type=Path,default=ROOT);args=ap.parse_args();out=Path(tempfile.mkdtemp(prefix='run-',dir=args.output_root));print(out,flush=True)
    a=compute();b=compute();assert a.keys()==b.keys()
    for k in a:pd.testing.assert_frame_equal(a[k],b[k],check_exact=True)
    assert len(a['L02_scenarios'])==432 and len(a['L03_summary'])==27 and len(a['L04_summary'])==12
    meta={'classification':'exploratory_synthetic','utc':datetime.now(timezone.utc).isoformat(),'versions':{'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'matplotlib':matplotlib.__version__},'code_sha256':sha(__file__),'protocol_sha256':sha(ROOT/'PROTOCOL_ES_EN.md'),'deterministic_repeat':True,'tables':{},'parquet':'pending_dependencies'}
    try:import pyarrow as pa,pyarrow.parquet as pq,duckdb
    except ImportError:pa=None
    if pa:meta['versions'].update(pyarrow=pa.__version__,duckdb=duckdb.__version__);meta['parquet']='verified'
    for name,d in a.items():
        p=out/(name+'.csv');d.to_csv(p,index=False,float_format='%.12g');m={'rows':len(d),'csv_sha256':sha(p)}
        if pa:
            t=pa.Table.from_pandas(d,preserve_index=False); pp=out/(name+'.parquet');pq.write_table(t,pp,compression='zstd');assert t.equals(pq.read_table(pp));
            with duckdb.connect(':memory:') as con:
                con.register('expected',t);con.read_parquet(str(pp)).create_view('actual');assert all(con.execute(f'SELECT count(*) FROM (SELECT * FROM {i} EXCEPT ALL SELECT * FROM {j})').fetchone()[0]==0 for i,j in [('expected','actual'),('actual','expected')])
            m.update(parquet_sha256=sha(pp),arrow=True,duckdb=True)
        meta['tables'][name]=m
    figures(a,out);meta['figures']={p.name:sha(p) for p in (out/'figures').glob('*.png')};(out/'evidence.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps({k:v['rows'] for k,v in meta['tables'].items()}));print('REPEAT OK; PARQUET:',meta['parquet'])
if __name__=='__main__':main()
