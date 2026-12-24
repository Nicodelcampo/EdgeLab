from corre import *
A={}
for k in(0,1): A|=pd.read_pickle(f'acu_{k}.pkl')
R=[];DI={}
for q in IDEAS:
    for v,p in enumerate(q['ps']):
        L=[A[(q['n'],v,m)] for m in q['mk'] if (q['n'],v,m) in A]; d=junta([x[0] for x in L])
        if len(d)<40: R.append(dict(n=q['n'],v=v,fam=q['fam'],nombre=q['nombre'],p=str(p),N=len(d))); continue
        r=med(d); pl=[]
        for k in range(1,len(K)+1):
            z=junta([x[k] for x in L]); 
            if len(z)>30: D=(z.g-z.c).groupby(z.s).sum(); pl.append((tt(D),z.g.mean()))
        pl=np.array(pl); mc=[(b-c).mean() for b,c in ((x[0][1],x[0][2]) for x in L) if len(b)>15]
        ns=len(np.unique(np.concatenate([M(m).ses[M(m).desc] for m in q['mk']]))) if False else 2700
        R.append(dict(n=q['n'],v=v,fam=q['fam'],nombre=q['nombre'],p=str(p),N=r.pop('n'),**r,tpl=np.nanmean(pl[:,0]),z=(r['t']-np.nanmean(pl[:,0]))/np.nanstd(pl[:,0]),bpl=np.nanmean(pl[:,1]),mk_pos=np.mean(np.array(mc)>0),nm=len(mc),opsmes=len(d)/d.s.nunique()*0+len(d)/129,maxpl=np.nanmax(pl[:,0]))); DI[(q['n'],v)]=(d.g-d.c).groupby(d.s).sum()
R=pd.DataFrame(R); R.to_pickle('res.pkl'); pd.to_pickle(DI,'diario.pkl')
pd.set_option('display.width',250,'display.max_colwidth',70); r=R.dropna(subset=['t'])
print('variantes medidas',len(r),'| t neto>2:',(r.t>2).sum(),'| z>2',(r.z>2).sum(),'esperable por azar ~',round(len(r)*.023,1),'| bruto t>2',(r.tb>2).sum(),'bruto t<-2',(r.tb<-2).sum()); print('dos mitades t>1:',((r.tpar>1)&(r.timp>1)).sum())
print('primera variante sola: t>2',((r.v==0)&(r.t>2)).sum(),'z>2',((r.v==0)&(r.z>2)).sum(),'de',(r.v==0).sum())
c=['n','v','nombre','p','N','opsmes','bruto','costo','neto','t','tpar','timp','neto21','t21','z','mk_pos','nm']
print(r.sort_values('t',ascending=False)[c].head(40).round(3).to_string(index=False))
print('\nmejor bruto sin pagar costo'); print(r[(r.t<1)&(r.z>1.8)].sort_values('tb',ascending=False)[c+['tb']].head(20).round(3).to_string(index=False))
print(R[R.t.isna()][['n','v','nombre','N']].to_string(index=False))
