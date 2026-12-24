import sys,io,contextlib; s=open('lectura.py',encoding='utf8').read(); s=s[:s.index("print('operaciones',len(D)")]; exec(s)
f=pd.to_datetime(W.ses.astype(str)); print('fechas en semana de cambio de contrato',int((f.dt.month.isin([3,6,9,12])&f.dt.day.between(8,21)).sum()),'de',N,'| meses presentes',sorted(f.dt.month.unique()))
Q=[]; T=[]; S=[]; F=[]
for r in K:
    v,q=fila(r); o=q==0; Q.append(q.mean()); T.append(tt(v)); F.append(y[~o].mean()-y[o].mean()); c=np.bincount(i[o],D.z[o],N); S.append(c.mean()/c.std()*252**.5)
Q,T,S,F=map(np.array,(Q,T,S,F)); cen=lambda v:(1+(np.abs(v[1:]-np.median(v[1:]))>=abs(v[0]-np.median(v[1:]))).sum())/len(v)
print(f'cerca real {Q[0]:.3f} placebo {Q[1:].mean():.3f} | t real {T[0]:.2f} placebo {np.median(T[1:]):.2f} p centrado {cen(T):.3f} | dif real {F[0]:+.3f} placebo {F[1:].mean():+.3f}+-{F[1:].std():.3f}')
print(f'Sharpe sin las cercanas {S[0]:.2f}; placebo mediana {np.median(S[1:]):.2f} p5-p95 {np.percentile(S[1:],[5,95]).round(2)}; supera {np.mean(S[1:]>=S[0]):.0%} de placebos lo igualan')
ob=D.groupby('ses').size(); v,q=fila(0); u=q>0; a=np.bincount(mod,u,mod.max()+1)/np.bincount(mod); r=u-a[mod]; B=[]
for _ in range(2000): c=np.bincount(g.integers(0,N,N),minlength=N)[i]; B.append((c*y)[u].sum()/c[u].sum()-(c*y)[~u].sum()/c[~u].sum())
print('dif real, intervalo 95 % remuestreando fechas',np.percentile(B,[2.5,97.5]).round(3)); print('sin un anio por vez',{int(z):round(float(y[u&(W.ses.to_numpy()[i]//10000!=z)].mean()-y[~u&(W.ses.to_numpy()[i]//10000!=z)].mean()),3) for z in range(2018,2026)})
nw=(D['m']!='W').to_numpy(); t2=np.array([tt(fila(k,sel=nw)[0]) for k in K]); print('sin W: t real',t2[0].round(2),'p centrado',round(cen(t2),3))
