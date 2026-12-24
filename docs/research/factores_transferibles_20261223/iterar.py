"""Tres iteraciones automaticas por regla: V1 base; V2 + el factor que sugiere la matriz (mitad buena); V3 + los tres mejores combinados (mejor tercio).
Controles con el mismo trato: 'propio' (los factores que mejor le fueron a ella en el taller) y 'azar' (sorteados). Umbrales del taller. Congela y no mira el examen."""
from sug import *; import glob
def base_ops():
    a=pd.concat([pd.read_pickle(f) for f in glob.glob(AQ+'/gen_*.pkl')],ignore_index=True); a['ori']='gen'; b=pd.concat([pd.read_pickle(AQ+'/donantes2.pkl'),pd.read_pickle(AQ+'/mano.pkl')],ignore_index=True); b['ori']='rep'; b['e']=b.ent; k='regla m ses g c lado e ex ori'.split()+FN; d=pd.concat([a[k],b[k]],ignore_index=True); d['ex']=d.ex.astype(bool); return d
def filaid(d): return d.regla+np.where(d.ori=='rep','|rep|','|')+d.m
IDXS=['ES','NQ','YM','RTY']
def canastas(d):   # cada regla se mira en indices juntos, en NQ solo (menor costo) y en materias
    for (r,o),q in d.groupby(['regla','ori'],sort=False):
        for n,ms in(('IDX',IDXS),('NQ',['NQ']),('COM',['CL','GC','HG','SI','NG','6E'])):
            s=q[q.m.isin(ms)]
            if n=='IDX' and s.m.nunique()<2: continue
            if len(s)>=200: yield f'{r}|{o}|{n}',s
def selec(s,ta,fs,sg_,frac):   # puntaje = suma de lugares (del taller, por mercado) con su signo; queda la fraccion alta
    p=np.zeros(len(s)); 
    for f,g in zip(fs,sg_):
        v=np.zeros(len(s))
        for m in s.m.unique():
            k=(s.m==m).to_numpy(); x=s[f].to_numpy(float)[k]; b=np.sort(x[ta[k]&np.isfinite(x)]); v[k]=np.where(np.isfinite(x),(np.searchsorted(b,x,'left')+np.searchsorted(b,x,'right'))/2/max(len(b),1)-.5,0) if len(b)>20 else 0
        p+=g*v
    return p>=np.quantile(p[ta],1-frac)
def med(s,n_): 
    if len(s)<20: return [len(s)]+[np.nan]*6
    y=(s.g-s.c); D=dia(s.ses,y); a=D.index.to_numpy()//10000; return [len(s),len(s)/n_,s.g.mean(),y.mean(),tt(D),tdia(s.ses,s.g),tt(D[a>=2020])]
CO='n mes bruto neto t t_b t20'.split()
def congelar():
    d=base_ops(); D=pd.read_pickle(AQ+'/stats.pkl'); X=D['real']; ta=np.flatnonzero(~np.isin(D['mes'],list(EXA))); rng=np.random.default_rng(0); b,se=ef(X,ta); P=modelos(X,ta,False,rng); pos=pd.Series(np.arange(len(X['filas'])),X['filas']); plan=[]
    for n,s in canastas(d):
        t_=s[~s.ex]; g=dia(t_.ses,t_.g); y=g.index.to_numpy()//10000
        mano=n.startswith('P_')
        if len(t_)<120 or not mano and (not tt(g)>1.3 or not(g[y%2==0].mean()>0 and g[y%2==1].mean()>0)): continue
        ix=pos.reindex(pd.unique(filaid(s))).dropna().astype(int).to_numpy()
        if not len(ix): continue
        ok=np.isfinite(b[ix]).any(0); prop=np.nan_to_num((np.nan_to_num(b[ix]/se[ix])).sum(0)/len(ix)**.5); r=dict(canasta=n)
        for k,p in(('matriz',P['firma'][ix].mean(0)),('propio',prop)):
            q=np.where(ok,p,0); o=[]; 
            for j in np.argsort(-np.abs(q)):   # evita repetir factores casi iguales
                if q[j]==0: break
                if all(abs(np.corrcoef(np.nan_to_num(t_[FN[j]].rank(pct=True)-.5),np.nan_to_num(t_[FN[i]].rank(pct=True)-.5))[0,1])<.6 for i in o): o.append(j)
                if len(o)==3: break
            r[k]=[(FN[j],float(np.sign(q[j]))) for j in o]
        c=[j for j in range(len(FN)) if ok[j]]; r['azar']=[[(FN[j],float(rng.choice([-1,1]))) for j in rng.choice(c,min(3,len(c)),replace=False)] for _ in range(6)]; plan.append(r)
    pd.to_pickle(plan,AQ+'/plan.pkl'); return d,plan
def medir_plan(d,plan,exa):
    S=dict(canastas(d)); R=[]; NM=len(EXA) if exa else 144-len(EXA)
    for r in plan:
        s=S[r['canasta']]; ta=~s.ex.to_numpy(); lado=s.ex.to_numpy()==exa; R.append((r['canasta'],'V1','-',*med(s[lado],NM)))
        for k in('matriz','propio'):
            f=r[k]
            if len(f)<3: continue
            for v,(nf,fr) in dict(V2=(1,.5),V3=(3,1/3)).items(): R.append((r['canasta'],v,k,*med(s[lado&selec(s,ta,[a for a,_ in f[:nf]],[b for _,b in f[:nf]],fr)],NM)))
        for v,(nf,fr) in dict(V2=(1,.5),V3=(3,1/3)).items(): R.append((r['canasta'],v,'azar',*np.nanmean([med(s[lado&selec(s,ta,[a for a,_ in f[:nf]],[b for _,b in f[:nf]],fr)],NM) for f in r['azar']],axis=0)))
    return pd.DataFrame(R,columns=['canasta','v','quien']+CO)
def resumen(R): return R.groupby(['v','quien']).agg(canastas=('n','size'),n=('n','median'),bruto=('bruto','mean'),neto=('neto','mean'),t=('t','mean'),pos=('neto',lambda x:(x>0).mean()),pos_mejorada=('t',lambda x:(x>1).mean()))
if __name__=='__main__':
    d,plan=congelar(); print('reglas base elegidas',len(plan)); R=medir_plan(d,plan,False); R.to_pickle(AQ+'/iter_taller.pkl'); print(resumen(R).round(4).to_string())
    x=R[(R.quien=='matriz')&(R.v=='V3')].sort_values('t').tail(22); pl={r['canasta']:r['matriz'] for r in plan}; x['factores']=[' '.join(('+' if g>0 else '-')+f for f,g in pl[c]) for c in x.canasta]; print(x.drop(columns=['v','quien']).round(3).to_string())
