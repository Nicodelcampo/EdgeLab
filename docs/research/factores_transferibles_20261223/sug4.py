"""Iteracion 4: la evidencia de un factor se cuenta por MES comun a todas las reglas, no por cantidad de reglas. Prueba en los dos sentidos (taller->examen y examen->taller)."""
from sug import *
def comun(X,m,sub=None):      # efecto comun de cada factor por clase, con error entre meses
    b,se=ef(X,m); f,mk,cl,s=meta(X); T=np.zeros((2,b.shape[1])); B=T.copy(); n=X['n'][:,m]; mu=X['yv'][:,m].sum(1)/np.maximum(n.sum(1),1); e=X['xy'][:,m]-X['x'][:,m]*mu[:,None]
    for c in(0,1):
        q=cl==c; w=1/np.maximum(X['xx'][q][:,m].sum(1),1.)**.5; a=(e[q]*w[:,None]).sum(0); d=(X['xx'][q][:,m]*w[:,None]).sum(0); bb=a.sum(0)/np.maximum(d.sum(0),1e-9); r=a-bb*d; s_=np.sqrt((r**2).sum(0))/np.maximum(d.sum(0),1e-9); B[c]=bb; T[c]=bb/np.maximum(s_,1e-9)
    return B,T,cl
def mod4(X,m,rng):
    P=modelos(X,m,False,rng); B,T,cl=comun(X,m); K=np.clip(1-1.5**2/np.maximum(T**2,1e-9),0,1); b,se=ef(X,m); P={k:P[k] for k in('firma','propio','mezcla_firma')}; P['dia']=B[cl]*K[cl]; P['firma_dia']=P['firma']*K[cl]; s2=np.nan_to_num(se,nan=9)**2; res=np.nan_to_num(b)-P['dia']; t2=.05**2; P['dia_mas_propio']=P['dia']+res*t2/(t2+s2)*np.isfinite(b)*K[cl]**.5; return P
def eva(X,tr,te):
    P=mod4(X,tr,np.random.default_rng(0)); b,se=ef(X,te); g=X['g'][:,tr].sum(1); R={}
    f,mk,cl,s=meta(X)
    for k,p in P.items():
        ok=np.isfinite(p)&np.isfinite(b)&(p!=0); W=1/(se**2+.1**2); d,_=mejora(X,te,p); top=np.where(ok,np.abs(p),-1); u=np.sort(top[ok])[-max(20,ok.sum()//20)]; j=top.argmax(1); i=np.arange(len(j)); v=top[i,j]>0; R[k]=dict(corr=(W*p*b)[ok].sum()/np.sqrt((W*p*p)[ok].sum()*(W*b*b)[ok].sum()),top5=d[(top>=u)&ok].mean(),una_x_regla=d[i[v],j[v]].mean(),reglas_con_sugerencia=v.mean())
    return pd.DataFrame(R).T
if __name__=='__main__':
    D=pd.read_pickle(AQ+'/stats.pkl'); X=D['real']; ex=np.isin(D['mes'],list(EXA)); ta,te=np.flatnonzero(~ex),np.flatnonzero(ex); pd.set_option('display.width',200)
    A=comun(X,ta); E=comun(X,te); z=pd.DataFrame(dict(idx_taller=A[1][0],idx_examen=E[1][0],com_taller=A[1][1],com_examen=E[1][1]),FN); print('t del efecto comun, contado por mes'); print(z.sort_values('idx_taller').round(1).to_string()); print('acuerdo entre mitades, indices',np.corrcoef(z.idx_taller,z.idx_examen)[0,1].round(2),'materias',np.corrcoef(z.com_taller,z.com_examen)[0,1].round(2))
    print('\ntaller -> examen'); print(eva(X,ta,te).round(4).to_string()); print('\nexamen -> taller'); print(eva(X,te,ta).round(4).to_string()); print('\nplacebos (media de 3, dos sentidos)'); print((sum(eva(Y,ta,te)+eva(Y,te,ta) for Y in D['plac'])/6).round(4).to_string())
