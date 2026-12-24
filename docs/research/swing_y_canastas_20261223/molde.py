import numpy as np,pandas as pd; g=np.random.default_rng(7); D=pd.read_pickle('patas_swing.pkl'); D=D[D.index>=20180101]; W=dict(TRZ=['FS_T','FS_R','FS_Z'],TRZ_ORB=['FS_T','FS_R','FS_Z','ORB_ctx'],TRZ_ORB_dos=['FS_T','FS_R','FS_Z','ORB_ctx','IBS_miedo_1s','NOCHE_DIA_1s'],PROPIAS=['ORB_ctx','IBS_miedo_1s','NOCHE_DIA_1s'],PROPIAS_cal=['ORB_ctx','IBS_miedo_1s','NOCHE_DIA_1s','FIN_DE_MES_FX_ida','INVENTARIO_GAS','CREDITO'])
m=D.index//100; Um=np.unique(m); J=g.integers(0,len(Um),(3000,16))
for n,c in W.items():
    z=(D[c]/D[c].std()).sum(axis=1); z=z/z.std()
    for des in(1.,.5,0.):
        q=(z-(1-des)*z.mean()).to_numpy(); B=[q[m==u] for u in Um]; o=[]
        for r in(.35,.5,.7,.9):
            R=[];tt=[]
            for j in J:
                v=np.maximum(np.concatenate([B[i] for i in j])[:252]*r,-2); s=np.cumsum(v); p=np.minimum(np.maximum.accumulate(np.r_[0,s[:-1]])-4,0); mal=np.flatnonzero(s<=p); bi=np.flatnonzero((s>=6)&(np.maximum.accumulate(v)<=.4*s)); a=mal[0] if len(mal) else 999; b=bi[0] if len(bi) else 999; R.append(b<a); tt.append(b if b<a else np.nan)
            o.append(f'{r}%: {np.mean(R):.0%} en {np.nanmedian(tt):.0f}r')
        print(f'{n:12s} ventaja x{des}',' | '.join(o),flush=True)
