"""35 rasgos del ES/mercado al cierre previo contra el resultado de cada pata; p corregido por el maximo de los 35 con rasgos corridos."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from rbase import *
from filtros import rasgos
D=pd.read_pickle('patas_swing.pkl').reindex(FE); F=rasgos(X['ES']); NM=list(F); G=np.array([pct(F[f],500)-.5 for f in NM]); G=np.nan_to_num(G)
mismo={'IBS_swing','IBS_miedo','NOCHE_DIA','NOCHE_DIA_1s','IBS_miedo_1s','FX_rezagados'}   # anotadas en el dia de la senal: rasgo del mismo cierre; el resto entra despues: rasgo de la vispera
rg=np.random.default_rng(4); KS=rg.integers(60,N-60,200)
def ts(y,A):
    k=np.flatnonzero(np.isfinite(y)&(y!=0)&DES); w=(y[k]-y[k].mean())*A[:,k]; M_=np.zeros((len(A),len(U))); np.add.at(M_.T,IU[k],w.T); return M_.mean(1)/(M_.std(1,ddof=1)+1e-12)*len(U)**.5,M_
R=[]
for c in D:
    y=D[c].to_numpy(); A=G if c in mismo else np.c_[np.zeros((len(G),1)),G[:,:-1]]
    if c[:3]=='FS_' or c=='ORB_ctx': y=np.where(FE<20180101,0,y)
    T0,M0=ts(y,A); mx=np.array([np.abs(ts(y,np.roll(A,k,1))[0]).max() for k in KS])
    for j in np.argsort(-abs(T0))[:3]: R.append(dict(pata=c,rasgo=NM[j],t=T0[j],ta=t(M0[j][ET]),ex=t(M0[j][~ET]),p_max=np.mean(mx>=abs(T0[j])),dias=int(((y!=0)&DES).sum())))
print(pd.DataFrame(R).round(2).to_string(index=False)); print(len(D.columns)*len(NM),'pares')
