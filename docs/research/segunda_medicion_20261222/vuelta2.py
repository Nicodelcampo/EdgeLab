src=open('modelo.py',encoding='utf-8').read().split("R={}; pr={}")[0].replace('tr,te=a<t,a==t','tr,te=(a<t)&(a>=t-3),a==t').replace('LAM=(30,','LAM=(30,').replace('A0=2012','A0=2012'); exec(src)
PP=[]; rng=np.random.default_rng(5)
for h in (600,660,750,840):
    d=D[D.h==h].sort_values(['f','s']); X,y,a=prep(d); p,um,el=ridge(X,y,a); r=a>=2022
    print(f'{h//60}:{h%60:02d} corr 22-26 {np.corrcoef(p[r],y[r])[0,1]:+.3f}'); print('   todas ',fila(ops(d,p))); print('   fuerte',fila(ops(d,p,um)))
    b0=ops(d,p,um); b0=b0[b0.f>=20220101].bruto.mean(); g=d.groupby('s').indices; n=len(d); Z=[]
    for _ in range(200):
        c=rng.uniform(.03,.97); X2=X.copy()
        for i in g.values(): X2[i]=np.roll(X[i],int(c*len(i)),0)
        q,u2,_=ridge(X2,y,a,lam=el); o=ops(d,q,u2); Z.append(o[o.f>=20220101].bruto.mean())
    print(f'   placebo 22-26 bruto fuerte {b0:+.1f} vs {np.mean(Z):+.1f} p {(np.sum(np.array(Z)>=b0)+1)/201:.3f}',flush=True)
    PP.append(pd.DataFrame(dict(f=d.f,s=d.s,h=h,pos=np.sign(p),y=d.y*d.uu,co=d.co)))
P=pd.concat(PP); W=P.pivot_table(index=['f','s'],columns='h',values='y'); seg=W-W.shift(-1,axis=1).fillna(0); P=P.merge(seg.stack().rename('seg').reset_index(),on=['f','s','h']); print('COMBINADA',fila(combo(P)))
T={}
for v in V:
    T[v]=[]
    for i,j in((2006,2017),(2018,2021),(2022,2026)):
        k=D[(D.a>=i)&(D.a<=j)]; T[v].append(np.mean([k[k.h==h][[v,'y']].corr().iloc[0,1] for h in (600,660,750,840)]))
print(pd.DataFrame(T,index=['06-17','18-21','22-26']).T.round(3).to_string())
