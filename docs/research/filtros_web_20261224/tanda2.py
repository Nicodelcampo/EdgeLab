"""Segunda tanda: ideas leidas en Substack y ventanas vecinas de la previa. Misma vara (300 corrimientos de fecha, solo DESC)."""
import prueba as pb; from prueba import *
def nuevos(m):
    z=PN(m); X=z.X; P=X.P.astype(float); at=X.atr; n=X.n; hi,lo=X.hi.astype(float),X.lo.astype(float); c=P[:,-1]; r=np.nan_to_num((P[:,-1]-P[:,0])/P[:,0]); niv=np.cumsum(r); G=filtros(m)['gap'][0]; u,d=np.where(G>0,G,0),np.where(G<0,-G,0); O={}
    k=ro(np.nan_to_num(u),40,'sum')/np.maximum(ro(np.nan_to_num(d),40,'sum'),1e-9); O['momento_gaps']=(np.concatenate([[np.nan],np.diff(ro(k,20))]),1); O['saldo_gaps_10']=(ro(np.nan_to_num(G),10,'sum'),1)
    tr=(hi-lo)/P[:,0]; sd=ro(niv,20,'std'); O['squeeze_diario']=(pr(2*sd/(1.5*ro(tr,20))),0)
    h=(hi-P[:,0])/P[:,0]+niv-r; l=(lo-P[:,0])/P[:,0]+niv-r; up=np.r_[0,np.diff(h)]; dn=np.r_[0,-np.diff(l)]; e=lambda x:pd.Series(np.nan_to_num(x)).ewm(alpha=1/14).mean().to_numpy(); a,b=e(np.where((up>dn)&(up>0),up,0)),e(np.where((dn>up)&(dn>0),dn,0)); O['adx14']=(pr(e(np.abs(a-b)/np.maximum(a+b,1e-12))),0); O['di_lado']=(pr((a-b)/np.maximum(a+b,1e-12)),1)
    for x,y in(('0630','0730'),('0730','0830'),('0825','0835'),('0830','0900'),('0900','0930'),('0915','0930'),('0800','0930')): O[f'tramo_{x}_{y}']=(tramo(m,x,y),1)
    q=P[:,t('0830'):t('0930')+1]; O['limpieza_previa']=(np.abs(q[:,-1]-q[:,0])/np.maximum(np.abs(np.diff(q,axis=1)).sum(1),1e-9),0)
    return O
if __name__=='__main__':
    pd.set_option('display.width',260); pb.filtros=nuevos
    D=modulos() if sys.argv[1]=='mod' else tendencia('NQ',20180000,20261001); mide(D,'NQ',sys.argv[1])
