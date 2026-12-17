#!/usr/bin/env python3
"""Read-only exploratory endpoint/forecast audit of Royer Zenodo 7309038.
Version 0.2: preserve original timestamps and validate the 18-second IN/OUT offset.
Not a reconstruction of CD-KF, respiration or spatial profiles."""
from pathlib import Path
import argparse,hashlib,zipfile,io,json,tempfile
from datetime import datetime, timezone
import numpy as np,pandas as pd
EXPECTED='f7571e6edc47bb8421205ce2161b0f20'
DEFAULT=Path('/home/jovyan/informes/L01-fuentes-7i29k748/originales/royer_7309038.zip')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def align_hourly(data):
    """Derived hourly key; fail closed unless the observed 18 s offset is exact."""
    frames={k:data[k].copy().sort_values('time') for k in ('IN','OUT')}
    for k,d in frames.items():
        if len(d)!=696 or d.time.isna().any() or not d.time.is_unique:
            raise ValueError(f'{k}: invalid timestamp count or uniqueness')
        if not (d.time.diff().dropna()==pd.Timedelta(hours=1)).all():
            raise ValueError(f'{k}: non-hourly cadence')
        d['time_observed']=d['time']
        d['time']=d['time_observed'].dt.floor('h')
        expected_seconds=18 if k=='IN' else 0
        if not ((d.time_observed-d.time)==pd.Timedelta(seconds=expected_seconds)).all():
            raise ValueError(f'{k}: unexpected offset from hourly grid')
        if not d.time.is_unique:
            raise ValueError(f'{k}: duplicated hourly key')
    if not np.array_equal(frames['IN'].time.to_numpy(),frames['OUT'].time.to_numpy()):
        raise ValueError('Hourly keys differ between IN and OUT')
    x=frames['IN'].merge(frames['OUT'],on='time',suffixes=('_in','_out'),validate='one_to_one').sort_values('time').reset_index(drop=True)
    if len(x)!=696 or not ((x.time_observed_in-x.time_observed_out)==pd.Timedelta(seconds=18)).all():
        raise ValueError('Unexpected pair count or timestamp offset')
    alignment={'method':'floor to hour, exact observed offsets required','in_offset_s':18,'out_offset_s':0,'paired_rows':len(x),'unmatched_in':0,'unmatched_out':0,'original_timestamps_preserved':True,'interpretation':'Same nominal hour, not simultaneous physical measurement. Clock-offset cause unknown.'}
    return x,alignment

def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=DEFAULT);p.add_argument('--output-root',type=Path,default=Path('/home/jovyan/informes'));a=p.parse_args()
    assert hashlib.md5(a.source.read_bytes()).hexdigest()==EXPECTED,'Source identity mismatch'
    data={}
    with zipfile.ZipFile(a.source) as z:
        assert z.testzip() is None
        for k in ('IN','OUT'):
            members=[i for i in z.namelist() if Path(i).name==k+'.csv'];assert len(members)==1
            df=pd.read_csv(io.BytesIO(z.read(members[0])));assert len(df)==696 and set(df)=={'TIME','ODO.mg.L','Temp.C','VAKI_WEIGHT_g','LEO_BIOMASS_kg'},'Unexpected schema'
            df['TIME_raw']=df.TIME.astype(str);df['time']=pd.to_datetime(df.TIME,errors='raise',format='mixed');assert df.time.notna().all() and df.time.is_unique
            df=df.sort_values('time');assert (df.time.diff().dropna()==pd.Timedelta(hours=1)).all(),'Time grid not hourly'
            for col in ['ODO.mg.L','Temp.C','VAKI_WEIGHT_g','LEO_BIOMASS_kg']:assert np.isfinite(df[col]).all()
            assert (df['ODO.mg.L']>=0).all();data[k]=df
    x,alignment=align_hourly(data)
    x['delta_od_mg_l']=x['ODO.mg.L_in']-x['ODO.mg.L_out']
    y=x['ODO.mg.L_out'].to_numpy();t=np.arange(len(y));cut=int(.6*len(y));thresholds={'illustrative_6mg_l':6.,'training_p05':float(np.quantile(y[:cut],.05))};rows=[];preds=[]
    def feat(i):return np.column_stack([np.ones(len(i)),*[y[i-l] for l in (0,1,2,3,6,12,24)],np.sin(2*np.pi*i/24),np.cos(2*np.pi*i/24)])
    for h in (1,3,6):
        tr=np.arange(24,cut-h);te=np.arange(cut,len(y)-h);assert tr.max()+h<cut and te.min()>=cut
        beta=np.linalg.lstsq(feat(tr),y[tr+h],rcond=None)[0]
        for name,f in [('persistence',y[te]),('trend',y[te]+h*(y[te]-y[te-1])),('ols',feat(te)@beta)]:
            for k,u in thresholds.items():
                low=y<u;onset=np.flatnonzero(low & ~np.r_[False,low[:-1]]);events=onset[(onset>=cut+h)&(onset<=te[-1]+1)];al=(y[te]>=u)&(f<u);aidx=te[al];lead=[(e-aidx[(aidx>=e-h)&(aidx<e)].min()) for e in events if np.any((aidx>=e-h)&(aidx<e))];d=np.diff(np.r_[False,al,False].astype(int));false=sum(not any(np.any((onset>i)&(onset<=i+h)) for i in te[a:b]) for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)))
                rows.append(dict(horizon_h=h,method=name,threshold=k,threshold_mg_l=u,mae=np.mean(abs(f-y[te+h])),rmse=np.sqrt(np.mean((f-y[te+h])**2)),episodes=len(events),detected=len(lead),recall=len(lead)/len(events) if len(events) else np.nan,mean_lead_h=np.mean(lead) if len(lead) else np.nan,false_alarm_groups=false,exposure_weeks=len(te)/168))
            preds.extend(dict(origin=int(i),horizon_h=h,method=name,predicted=v,actual=y[i+h]) for i,v in zip(te,f))
    out=Path(tempfile.mkdtemp(prefix='L02-L03-Royer-',dir=a.output_root));tables={'endpoints':x,'forecasts':pd.DataFrame(preds),'summary':pd.DataFrame(rows)}
    meta={'version':'0.2','temporal_alignment':alignment,'classification':'exploratory_public_dataset','utc':datetime.now(timezone.utc).isoformat(),'source_doi':'10.5281/zenodo.7309038','source_md5':EXPECTED,'source_sha256':sha(a.source),'code_sha256':sha(__file__),'license':'CC BY 4.0','rows':len(x),'train_rows':cut,'thresholds':thresholds,'limits':'One site; nominal-hour pairs separated by 18 seconds; endpoint data only; no spatial or field hypoxia validation; no independently measured respiration; no CD-KF reproduction. P05 is a relative low-DO event, not biological hypoxia.','tables':{}}
    import pyarrow as pa,pyarrow.parquet as pq,duckdb
    for k,d in tables.items():
        csv=out/(k+'.csv');pp=out/(k+'.parquet');d.to_csv(csv,index=False,float_format='%.12g');t=pa.Table.from_pandas(d,preserve_index=False);pq.write_table(t,pp,compression='zstd');assert t.equals(pq.read_table(pp));
        with duckdb.connect(':memory:') as con:
            con.register('expected',t);con.read_parquet(str(pp)).create_view('actual');assert all(con.execute(f'SELECT count(*) FROM (SELECT * FROM {i} EXCEPT ALL SELECT * FROM {j})').fetchone()[0]==0 for i,j in [('expected','actual'),('actual','expected')])
        meta['tables'][k]={'rows':len(d),'csv_sha256':sha(csv),'parquet_sha256':sha(pp),'arrow':True,'duckdb':True}
    meta['endpoint_stats']={c:{'min':float(x[c].min()),'mean':float(x[c].mean()),'max':float(x[c].max())} for c in ('ODO.mg.L_in','ODO.mg.L_out','delta_od_mg_l')};(out/'evidence.json').write_text(json.dumps(meta,indent=2)+'\n');print('ROYER VERIFIED',out);print('ALIGNMENT:',json.dumps(alignment));print(json.dumps(meta['endpoint_stats']));print(tables['summary'].to_string(index=False));print('EVIDENCE:',out/'evidence.json')
if __name__=='__main__':main()
