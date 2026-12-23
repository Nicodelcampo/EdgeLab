import pandas as pd,numpy as np,itertools,sys
L={**pd.read_pickle('libro_0.pkl'),**pd.read_pickle('libro_1.pkl')}; B=pd.read_pickle('bloques.pkl')
CL={'IND':['ES','NQ','YM','RTY'],'EUR':['D_DEUIDXEUR','D_FRAIDXEUR','D_GBRIDXGBP'],'JAP':['NKD'],'METAL':['GC','SI','HG'],'ENER':['CL','NG'],'BONO':['ZN','ZB'],'FXUSD':['6E','6B','D_AUDUSD','D_NZDUSD','D_USDCAD','D_USDCHF','6J'],'FXJPY':['D_EURJPY','D_GBPJPY','D_AUDJPY']}
FO=[k[0] for k in L['ES'] if k[1]==1]; KS=[int(k) for k in np.random.default_rng(11).choice(np.arange(7,330),24,replace=False)]
def cubo(m,col='n'):      # dias x formas x lado(largo,corto), 0 si no opero; y mascara de DESC
    d=B[m].index; o=np.zeros((len(d),len(FO),2)); 
    for i,f in enumerate(FO):
        for j,s in enumerate((1,-1)): o[:,i,j]=np.nan_to_num(L[m][(f,s)][col].reindex(d).to_numpy(float))
    ok=L[m][('sesion',1)].reindex(d).g.notna().to_numpy(); return d.to_numpy(),o,ok
def clase(c,col='n'):     # apila mercados de la clase alineados por fecha; bloque propio de cada mercado
    D=np.unique(np.concatenate([B[m].index for m in CL[c]])); bl=list(dict.fromkeys(b for m in CL[c] for b in B[m])); S=np.zeros((len(CL[c]),len(D),len(bl)),'int8'); Y=np.zeros((len(CL[c]),len(D),len(FO),2)); ok=np.zeros((len(CL[c]),len(D)),bool)
    for q,m in enumerate(CL[c]):
        d,o,k=cubo(m,col); i=np.searchsorted(D,d); Y[q,i]=o; ok[q,i]=k; S[q,i]=B[m].reindex(columns=bl,fill_value=0).to_numpy()
    return D,bl,S,Y,ok
def corrido(S,k): return np.roll(S,k,1) if k else S
def pnl(s,Y): return np.einsum('mdb,mdf->dbf',(s>0).astype('f4'),Y[...,0])+np.einsum('mdb,mdf->dbf',(s<0).astype('f4'),Y[...,1])     # dia x bloque x forma, suma de mercados
def est(P,n):    # t por dia con operacion
    s=P.sum(0); q=(P**2).sum(0); m=s/n; v=np.maximum(q/n-m*m,1e-12); return m,m/np.sqrt(v)*np.sqrt(n)
if __name__=='__main__':
    R=[]
    for c in CL:
        D,bl,S,Y,ok=clase(c); D0,_,_,Yb,_=clase(c,'g'); S=S*ok[...,None]; a=D//10000; act=(S!=0).any(0); n=act.sum(0)[:,None].clip(1); nm=(S!=0).sum((0,1))[:,None].clip(1)
        m,t=est(pnl(S,Y),n); mb,tb=est(pnl(S,Yb),n); T=[]
        for k in KS: s=corrido(B_:=S,k)*ok[...,None]; T.append(pnl(s,Yb).sum(0)/np.maximum((s!=0).sum((0,1)),1)[:,None])
        T=np.array(T); br=pnl(S,Yb).sum(0)/nm; z=(br-T.mean(0))/T.std(0); P=pnl(S,Y)
        for w,(A) in {'t_12_18':(a>=2012)&(a<2019),'t_19_26':a>=2019}.items(): locals()[w]=est(P[A],np.maximum(act[A].sum(0)[:,None],1))[1]
        meses=len(np.unique(D[ok.any(0)]//100))
        for i,b in enumerate(bl):
            for j,f in enumerate(FO): R.append((c,b,f,int(act[:,i].sum()),nm[i,0]/meses,br[i,j],P[:,i,j].sum()/nm[i,0],t[i,j],tb[i,j],z[i,j],t_12_18[i,j],t_19_26[i,j]))
    r=pd.DataFrame(R,columns='clase razon forma dias ops_mes bruto neto t tb z t12_18 t19_26'.split()); r=r[r.dias>=30]; r.to_pickle('solas.pkl'); pd.set_option('display.width',230); pd.set_option('display.max_colwidth',60)
    print('celdas',len(r),'| z>2',(r.z>2).sum(),'esperable',round(.023*len(r)),'| z<-2',(r.z<-2).sum(),'| t neto>2',(r.t>2).sum(),' t>3',(r.t>3).sum())
    print(r.groupby('clase').apply(lambda g:pd.Series(dict(n=len(g),z_media=g.z.mean(),z2=(g.z>2).mean(),t2=(g.t>2).mean(),neto_pos=(g.neto>0).mean()))).round(3).to_string())
    print(r.groupby('forma').apply(lambda g:pd.Series(dict(z_media=g.z.mean(),z2=(g.z>2).mean(),t2=(g.t>2).mean(),neto=g.neto.mean()))).round(3).to_string())
    x=r[(r.t>2)&(r.z>1.7)&(r.t19_26>1)]; print(x.sort_values('t',ascending=False).drop_duplicates(['clase','razon']).round(2).head(45).to_string(index=False))
