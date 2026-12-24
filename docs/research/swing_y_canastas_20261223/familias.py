from motor2 import *
r=lambda k:matriz(lambda x:(x.c-prev(x.c,k))/x.atr); xs=lambda A,I:(lambda B:(B-np.nanmean(B,0)))(np.where(np.isfinite(A[I]),A[I],np.nan))
rk=lambda x:pct(x,250); G={'US':IND,'GLOB':IND+EU+AS,'COM':COM,'BON':BON,'FXF':FXF,'FXD':FXD,'FUT':IND+COM+BON+FXF+['NKD']}
def lleno(A,I): Z=np.zeros((len(MS),N)); Z[I]=np.nan_to_num(A); return Z
def tstat(k): 
    d=RC/Ap; return np.array([pd.Series(z).rolling(k,min_periods=k//2).mean()/pd.Series(z).rolling(k,min_periods=k//2).std()*k**.5 for z in d])
F={}
R1,R5,R20,R60,R120,R250=[r(k) for k in(1,5,20,60,120,250)]; T60,T120,T250=[tstat(k) for k in(60,120,250)]; rng=matriz(lambda x:(x.hd-x.ld)/x.atr); vol=matriz(lambda x:x.vol/mov(x.vol,20)); IB=matriz(lambda x:x.ibs); noche=matriz(lambda x:(x.o-x.ap)/x.atr); dia=matriz(lambda x:(x.c-x.o)/x.atr); tarde=matriz(lambda x:(x.c-x.c1200)/x.atr)
sg=np.sign; tend=sg(R250)
for g,ms in G.items():
    I=i_(ms)
    F[g,'tend250',5]=np.clip(T250/2,-1,1); F[g,'tend60_250_acuerdo',5]=np.where(sg(R60)==tend,tend,0)
    F[g,'retroceso5_en_tend250',5]=np.where((tend>0)&(R5<-1.5),1.,np.where((tend<0)&(R5>1.5),-1.,0))
    F[g,'retroceso5_solo_largo',5]=np.where((tend>0)&(R5<-1.5),1.,0)
    F[g,'retroceso1_ibs_tend',3]=np.where((tend>0)&(IB<.2),1.,np.where((tend<0)&(IB>.8),-1.,0))
    F[g,'contra_dia_violento',3]=-sg(dia)*((rng>1.1)&(vol>1.2))
    F[g,'sigue_dia_violento',10]=sg(dia)*((rng>1.1)&(vol>1.2))
    F[g,'contra_noche_dia_opuestos',2]=np.where((sg(noche)!=sg(dia))&(np.abs(noche)>.3)&(np.abs(dia)>.3),sg(noche),0)
    F[g,'tarde_contra',2]=-np.clip(tarde/.5,-1,1)
    F[g,'max250_cerca',10]=(matriz(lambda x:(x.c-mov(x.c,250,'max'))/x.atr)>-1)*1.
    F[g,'min250_cerca',10]=(matriz(lambda x:(x.c-mov(x.c,250,'min'))/x.atr)<1)*-1.
    F[g,'compresion_sigue20',10]=np.where(matriz(lambda x:rk(mov((x.hd-x.ld),5)/x.atr))<.15,sg(R20),0)
    if len(ms)>=3:
        F[g,'xs_rev5',5]=lleno(-np.clip(xs(R5,I)/2,-1,1),I); F[g,'xs_rev1',2]=lleno(-np.clip(xs(R1,I),-1,1),I); F[g,'xs_mom120',10]=lleno(np.clip(xs(R120,I)/6,-1,1),I); F[g,'xs_mom250',20]=lleno(np.clip(xs(R250,I)/8,-1,1),I); F[g,'xs_rev20',10]=lleno(-np.clip(xs(R20,I)/3,-1,1),I); F[g,'xs_ibs',1]=lleno(-np.clip(xs(IB,I)*2,-1,1),I)
# calendario
s=pd.Series(1,DIA); mm=pd.Series(FE//100); ult=mm.groupby(mm).cumcount(ascending=False).to_numpy(); pri=mm.groupby(mm).cumcount().to_numpy()
cal=dict(ult4=(ult<=4)&(ult>=1),prim3=(ult==0)|(pri<2),mitad=(pri>=8)&(pri<=11),lunes=DIA.dayofweek==4,martes=DIA.dayofweek==0,miercoles=DIA.dayofweek==1,jueves=DIA.dayofweek==2,viernes=DIA.dayofweek==3)
for g,ms in G.items():
    for c,z in cal.items(): F[g,'cal_'+c,1]=np.tile(np.asarray(z)*1.,(len(MS),1))
rows=[dict(z=k[0],r=k[1],H=k[2],**medir(S,k[2],G[k[0]],30)) for k,S in F.items()]; D=pd.DataFrame(rows); D.to_pickle('familias.pkl'); print(len(D)); D['min']=np.minimum(D.ta.abs(),D.ex.abs())*np.where(np.sign(D.ta)==np.sign(D.ex),1,0); show(D[(D['min']>1)|(D.sh.abs()>.5)].sort_values('sh',ascending=False).to_dict('records'))
