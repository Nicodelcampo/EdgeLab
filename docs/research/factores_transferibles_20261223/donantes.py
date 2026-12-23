"""Donantes = toda regla con ventaja bruta estable en el taller (gane o no neto). Efecto de cada factor, y paso a reglas que no lo aportaron; inferencia por dia."""
from factores import *; import ideas as ID
def juntar():
    d=pd.read_pickle(AQ+'/../equipo/patas.pkl'); d=d[d.m.isin(IDX+['CL','GC','6E','HG','SI','NG'])&(d.ent>=t('0930'))].copy(); L=[d]
    for m in IDX+['CL','GC','6E','HG','SI','NG']:
        X=M(m)
        for q in ID.IDEAS:
            if m not in q['mk']: continue
            for v,p in enumerate(q['ps']):
                try: o=q['fn'](X,p)
                except Exception: continue
                e=np.broadcast_to(np.asarray(o.get('e',0)),(X.n,)); 
                if np.median(e)<PN(m).T0+5: continue
                s,g,c=motor.corre(X,o,0)
                if len(s)<30: continue
                i=np.isin(X.ses,s); L.append(pd.DataFrame(dict(regla=f"I{q['n']}_{v}",m=m,ses=s,g=g,c=c,lado=np.broadcast_to(np.nan_to_num(np.asarray(o['s'],float)),(X.n,))[i],ent=e[i],sal=0)))
    d=pd.concat(L).reset_index(drop=True); d=d[d.lado!=0].reset_index(drop=True); d['net']=d.g-d.c; d['ex']=examen(d.ses); F=pd.concat([fac(d[d.m==i],i) for i in d.m.unique()]).sort_index(); d=pd.concat([d,F],axis=1); d.to_pickle(AQ+'/donantes2.pkl'); return d,list(F)
if __name__=='__main__':
    x=pd.read_pickle(AQ+'/../equipo/patas.pkl'); X=M('NQ'); p=pd.Series(np.arange(X.n),X.ses)
    for r in('FS_T','FS_R','FS_A20'):
        f=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{r[3:]}.pkl'); f=f[f.fecha.isin(X.ses)]; et=pd.to_datetime(f.entry_time_utc,utc=True).dt.tz_convert('America/New_York'); e=((et.dt.hour*60+et.dt.minute-1080)%1440).to_numpy(); j=p.reindex(f.fecha).to_numpy(int); print(r,'coincide apertura del minuto anotado',np.mean(np.abs(f.entry_price.to_numpy()-X.A[j,e,0])<.6).round(2),'| del anterior',np.mean(np.abs(f.entry_price.to_numpy()-X.A[j,e-1,0])<.6).round(2),'| min%5',np.bincount(e%5))
    d,N=juntar(); T=d[~d.ex]; G=[]
    for r,q in T.groupby('regla'):
        D=dia(q.ses,q.g); y=D.index.to_numpy()//10000
        if len(q)>=100 and tt(D)>1 and D[y%2==0].mean()>0 and D[y%2==1].mean()>0: G.append(r)
    print('reglas medidas',d.regla.nunique(),'donantes con bruto estable',len(G),'de ellas netas positivas',sum(T[T.regla==r].net.mean()>0 for r in G)); fam=lambda r:r.split('_')[0] if r[0]=='I' else r
    rk={r:d[d.regla==r][N].rank(pct=True).sub(.5).fillna(0) for r in G}
    def ef(r): q=T[T.regla==r]; R=rk[r].loc[q.index]; y=((q.g-q.g.mean())/q.g.std()).to_numpy(); return pd.Series({n:tt(dia(q.ses,R[n].to_numpy()*y)) if R[n].abs().sum()>0 and len(np.unique(R[n]))>2 else np.nan for n in N})
    E=pd.DataFrame({r:ef(r) for r in G}).T; E.to_pickle(AQ+'/efectos2.pkl')
    al=[]
    for r in G:     # peso con las demas FAMILIAS solamente
        W=E.loc[[q for q in G if fam(q)!=fam(r)]]; w=(W.sum()/W.notna().sum()**.5).fillna(0); w=w.where(w.abs()>1.5,0); q=d[d.regla==r]; s=(rk[r]*w).sum(axis=1); u=s[~q.ex].quantile([1/3,2/3]); al.append(pd.DataFrame(dict(regla=r,m=q.m,ses=q.ses,ex=q.ex,net=q.net,g=q.g,ter=np.where(s>u.iloc[1],2,np.where(s<u.iloc[0],0,1)))))
    A=pd.concat(al); A.to_pickle(AQ+'/transferencia.pkl')
    for nm_,ex in(('taller',False),('examen',True)):
        a=A[A.ex==ex]; print('\n'+nm_,'bruto/neto por op segun puntaje ajeno (bajo, medio, alto):',a.groupby('ter').g.mean().round(4).tolist(),a.groupby('ter').net.mean().round(4).tolist()); h=a[a.ter!=1]; n=h.groupby('regla').g.transform('size'); v=(h.ter-1)*(h.g-h.groupby('regla').g.transform('mean'))/h.groupby('regla').g.transform('std'); print(' alto-bajo, t por dia',round(tdia(h.ses,v),2),'| reglas que mejoran',round((a[a.ter==2].groupby('regla').g.mean()>a[a.ter==0].groupby('regla').g.mean()).mean(),2),'| netas positivas: bajo',round((a[a.ter==0].groupby('regla').net.mean()>0).mean(),2),'alto',round((a[a.ter==2].groupby('regla').net.mean()>0).mean(),2))
    z=pd.DataFrame(dict(t_comb=E.sum()/E.notna().sum()**.5,pct_mismo_signo=(np.sign(E)==np.sign(E.sum())).sum()/E.notna().sum(),n=E.notna().sum())); print(z.sort_values('t_comb').round(2).to_string())
