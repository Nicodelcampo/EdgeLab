"""Control aparte: fechas DESC, base y parcial rehechos desde las operaciones, y tamaño según contextos (2 contra 3) y lado."""
import sys; sys.dont_write_bytecode=True
from motor import *
T=pd.read_pickle('ops.pkl'); D=cargar(); meses=sorted({d['fe']//100 for d in D}); f=set().union(*[set(o.fecha) for o in T.values()])
assert all(a5_bloque(int(x))=='DESC' for x in f) and max(f)<20261001; print('fechas',min(f),max(f),'variantes',len(T)-1)
def linea(n,fe,r):
    m=pd.Series(r).groupby(np.asarray(fe)//100).sum().reindex(meses,fill_value=0.); print(f'{n:34s} n {len(r):4d} R/op {np.mean(r):+.3f} R/mes {m.mean():.2f} Sh {m.mean()/m.std()*12**.5:.2f} meses en rojo {(m<0).mean():.2f}'); return m
for k in('base','parcial50_2R'): linea(k,T[k].fecha.to_numpy(),(T[k].bruto-T[k].costo).to_numpy())
O=[]
for d in D:
    libre=-1
    for m,s,n,p in senales(d):
        if m<libre: continue
        st=.4*d['atr']; g,fin,_=salir(d,m,s,p,st); libre=fin; O.append((d['fe'],s,n,d['base_ctx']+int(s*d['noche']>.1),(g-C1)/st))
O=pd.DataFrame(O,columns='fe s n c R'.split()); assert np.allclose(O.R,(T['base'].bruto-T['base'].costo))
for n,q in(('2 contextos',O.c==2),('3 contextos',O.c==3),('largos',O.s>0),('cortos',O.s<0),('rango 15',O.n==3),('rango 60',O.n==12)): linea(n,O.fe[q].to_numpy(),O.R[q].to_numpy())
w=np.where(O.c==3,1.5,.75); b=linea('base',O.fe.to_numpy(),O.R.to_numpy()); linea('1,5 con 3 y 0,75 con 2',O.fe.to_numpy(),O.R.to_numpy()*w)
S=lambda r:(lambda m:m.mean()/m.std()*12**.5)(pd.Series(r).groupby(O.fe.to_numpy()//100).sum().reindex(meses,fill_value=0.))
rng=np.random.default_rng(3); z=S(O.R.to_numpy()*w); pl=np.array([S(O.R.to_numpy()*rng.permutation(w)) for _ in range(1000)]); print('placebo del tamano por contextos: p',(pl>=z).mean())
for y in(0,1): q=(O.fe//10000)%2==y; print('anos','pares' if y==0 else 'impares','R/op con 2:',round(O.R[q&(O.c==2)].mean(),3),'con 3:',round(O.R[q&(O.c==3)].mean(),3))
