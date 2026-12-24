"""El 37,92 % de Astra supone persistencia 0,6 por fecha. Cuanto hay en las series reales, y cuanto falla la prueba con ruido real y un veto al azar (nulo exacto)."""
import sys,numpy as np,pandas as pd; from scipy.stats import t as T; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.holdout import a5_bloque; g=np.random.default_rng(5)
def prueba(d): n=d.shape[1]; s=d.std(1,ddof=1); z=np.divide(d.mean(1)*n**.5,s,out=np.zeros_like(s),where=s>0); return ((z>T.isf(.05/9,n-1)).all(-1)).any(-1)
for rho in (0,.05,.1,.2,.4,.6):       # reproduce el caso «un nulo, otro favorable» con distinta persistencia
    c=0
    for _ in range(16):
        x=g.normal(size=(250,60,8,2))+g.normal(size=(250,60,1,1))
        for j in range(1,60): x[:,j]=rho*x[:,j-1]+(1-rho**2)**.5*x[:,j]
        x[...,1]+=2; c+=prueba(np.concatenate((x,x.mean(2,keepdims=True)),2)).sum()
    print('persistencia',rho,'falsas promociones',round(c/4000*100,1),'%')
L={}
for k in 'A1 A20 C E F N P Q R S T V W'.split():
    y=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl')[['fecha','bruto','neto']]; y['fecha']=y.fecha.astype(int); y=y[(y.fecha<20261001)&y.fecha.map(lambda f:a5_bloque(int(f))=='DESC')]; L[k]=y.groupby('fecha').neto.sum()
X=pd.DataFrame(L).sort_index(); r={k:round(float(v.dropna().autocorr(1)),3) for k,v in X.items()}; print('autocorrelacion real entre dias operados',r,'media',round(np.mean(list(r.values())),3)); q={k:round(float((v.dropna()**2).autocorr(1)),2) for k,v in X.items()}; print('de los cuadrados',q)
Y=X.fillna(0); Y=(Y-Y.mean())/Y.std(); V=Y[['W','V','T','Q','S','F','P','A1']].to_numpy(); N=len(V); m=(X[['W','V','T','Q','S','F','P','A1']].notna()).to_numpy()
for n in (60,250,800):
    for p in (.05,.2):
        c=0; M=4000
        for _ in range(M//200):
            i=(g.integers(0,N,(200,1))+np.arange(n))%N; v=V[i]*np.where(m[i],1,0); a=(g.random(v.shape)<p); b=(g.random(v.shape)<p); x=np.stack((-v*a,-v*a+v*b),-1); c+=prueba(np.concatenate((x,x.mean(2,keepdims=True)),2)).sum()
        print(f'ruido real, veto al azar de {p:.0%}, {n} fechas: falsas promociones {c/M*100:.2f} % (limite 5 %)')
