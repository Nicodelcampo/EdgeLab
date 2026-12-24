"""Reúne toda operación guardada en el repo en un formato común (estrategia, mercado, fecha, x), sólo DESC. x = resultado neto en la unidad propia."""
import subprocess,re,sys,pickle,glob,os
import numpy as np,pandas as pd
sys.path.insert(0,'.')
from edgelab.holdout import a5_bloque
S='E:/EdgeLab-turnos/flujo_20261222/matriz/'
fs=[f for f in subprocess.run(['git','ls-files','docs/research'],capture_output=True,text=True,encoding='utf-8').stdout.split('\n') if re.search(r'\.(csv|csv\.gz)$',f) and re.search(r'ops|oper|trade',f.lower()) and 'HOLDOUT' not in f.upper() and 'archive' not in f and '/forward/' not in f and '/fw2026' not in f and 'PLACEBO' not in f.upper()]
if len(sys.argv)>1: fs=[f for f in fs if sys.argv[1] in f]
FE=['fecha','dia','ses','entrada','entry_time_utc','k_us']; X=['R','neto','pnl_neto_pts']; cache={}
def bl(d):
    if d not in cache:
        try: cache[d]=a5_bloque(int(d))
        except Exception: cache[d]='X'
    return cache[d]
out=[]; mal=[]
for f in fs:
    try: d=pd.read_csv(f,low_memory=False)
    except Exception as e: mal.append((f,'lee')); continue
    fe=next((c for c in FE if c in d),None); x=next((c for c in X if c in d),None)
    if fe is None or x is None or len(d)<30: mal.append((f,'columnas')); continue
    v=d[fe]
    if fe=='k_us': t=pd.to_datetime(pd.to_numeric(v,errors='coerce'),unit='us',errors='coerce')
    elif pd.api.types.is_numeric_dtype(v) and v.dropna().between(19900101,20261001).all(): t=pd.to_datetime(v.astype('Int64').astype(str),errors='coerce')
    else: t=pd.to_datetime(v.astype(str),errors='coerce',utc=True,format='mixed').dt.tz_localize(None)
    td=(t.dt.normalize().where(t.dt.hour<18,t.dt.normalize()+pd.Timedelta('1D')) if t.notna().any() else t)
    k=pd.to_numeric(td.dt.strftime('%Y%m%d'),errors='coerce')
    d=d.assign(_k=k,_x=pd.to_numeric(d[x],errors='coerce')).dropna(subset=['_k','_x']); d['_k']=d._k.astype(int); d=d[d._k<20261001]; d=d[d._k.map(bl)=='DESC']
    if 'nulo' in d: d=d[~d.nulo.astype(str).str.lower().isin(['true','1','1.0'])]      # corridas de control: no son estrategias
    if 'clase' in d: d=d[d.clase.astype(str).str.upper().isin(['EVENTO','SENAL','EV'])] if d.clase.astype(str).str.upper().eq('EVENTO').any() else d
    g=[c for c in('regla','variante','definicion','celda','codigo','clave','modulo','familia','inst','mercado','sym','indice','simbolo','ejecucion','origen_sel','tf') if c in d and d[c].nunique()<=60]+[c for c in('estrategia',) if c in d]
    base=f[14:].replace('.csv.gz','').replace('.csv','')
    for kk,z in (d.groupby(g,dropna=False) if g else [((),d)]):
        kk=kk if isinstance(kk,tuple) else (kk,)
        if len(z)>=60: out.append(pd.DataFrame(dict(est=base+'|'+'|'.join(map(str,kk)),camp=f.split('/')[2],fecha=z._k.to_numpy(),x=z._x.to_numpy())))
A=pd.concat(out,ignore_index=True); A.to_pickle(S+('ops_parte.pkl' if len(sys.argv)>1 else 'ops_repo.pkl'))
print('archivos',len(fs),'descartados',len(mal),'estrategias',A.est.nunique(),'campañas',A.camp.nunique(),'ops',len(A)); print(A.groupby('camp').est.nunique().sort_values(ascending=False).head(45).to_string())
