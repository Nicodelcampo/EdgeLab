from base import *
HO=(600,660,750,840); F=[]
MM={s:cargar(s) for s in SY}
for s,M in MM.items():
    u=atr(M); o=M.primera(M.O,570,5); c1=M.previo(M.primera(M.O,955,5)); n0=M.primera(M.O,-360,15); mal=M.empalme|~M.contigua
    nz=lambda x: np.where(mal,np.nan,x)
    hL,lL=M.rango(180,570); ib=M.previo(S._ibs(M,'apertura_1555')); oy=M.previo(o); u30=M.previo(M.primera(M.O,930,5)); f5=(M.primera(M.O,575,5)-o)/u
    H,L=M.H[:,M.col(570):M.col(960)],M.L[:,M.col(570):M.col(960)]; hay=np.isfinite(H).sum(1)>300
    hh=np.where(hay,np.where(np.isfinite(H),H,-np.inf).argmax(1),np.nan); ll=np.where(hay,np.where(np.isfinite(L),L,np.inf).argmin(1),np.nan); ph,pl=M.previo(hh),M.previo(ll)
    vix=S._de_la_vispera(M,S._cboe()['vix_close']); vr=pd.Series(vix).rolling(250,min_periods=60).rank(pct=True).to_numpy()-.5
    for h in HO:
        p=M.C[:,M.col(h)-3:M.col(h)]; p=pd.DataFrame(p).ffill(axis=1).to_numpy()[:,-1]; ent=M.primera(M.O,h,5); sal=M.primera(M.O,955,5)
        hr,lr=M.rango(570,h); tw=np.nanmean(M.C[:,M.col(570):M.col(h)],1); d=(p-o)/u; am=pd.Series(np.abs(d)).rolling(14,min_periods=10).mean().shift(1).to_numpy()
        x=dict(dia=d,gap=nz((o-c1)/u),noche=(o-n0)/u,media=(p-tw)/u,ult30=(p-M.primera(M.O,h-30,5))/u,ini5=f5,londres=(p-(hL+lL)/2)/(hL-lL),pos=(p-lr)/(hr-lr)-.5,
          rango=(hr-lr)/u*np.sign(d),ibs1=ib-.5,dia1=(c1-oy)/u,cola1=(c1-u30)/u,tarde1=nz(((pl>=330)*1.-(ph>=330)*1.)),ruido=np.sign(d)*np.maximum(np.abs(d)/am-1,0),dia_vix=d*vr,ibs_vix=(ib-.5)*vr)
        F.append(pd.DataFrame(dict(f=M.ses,s=s,h=h,y=(sal-ent)/u,uu=u/ent*1e4,co=fr(s)/ent*1e4,**x)))
D=pd.concat(F,ignore_index=True); D['rel']=D.dia-D.groupby(['f','h']).dia.transform('mean'); V=[c for c in D.columns if c not in('f','s','h','y','uu','co')]
D[V]=D[V].replace([np.inf,-np.inf],np.nan); D=D[np.isfinite(D.y)&np.isfinite(D.uu)&np.isfinite(D.dia)].copy(); D['a']=D.f//10000; D.to_pickle('panel.pkl'); print(len(D),V,D[V].isna().mean().round(3).to_dict())
