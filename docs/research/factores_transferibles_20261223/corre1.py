import sys; from multiprocessing import Pool
def uno(a):
    mod,k,ex=a; m=__import__(mod); por,mk,f,fam=m.F[k]; r,o=m.mide(mk,f,examen_=ex); r.update(p=k,fam=fam); return r,o
if __name__=='__main__':
    mod=sys.argv[1]; m=__import__(mod); K=[k for k in m.F if len(sys.argv)<3 or any(k.startswith(q) for q in sys.argv[2].split(','))]
    from vara import pd,AQ
    # agrupa por mercado-trabajador: 2 procesos
    with Pool(2) as p: R=p.map(uno,[(mod,k,False) for k in K],chunksize=max(1,len(K)//2+1))
    d=pd.DataFrame([r for r,_ in R]).set_index('p'); pd.set_option('display.width',260); print(d.drop(columns=['fam']).round(3).to_string()); pd.to_pickle({k:o for k,(_,o) in zip(K,R)},f'{AQ}/ops_{mod}.pkl'); d.to_pickle(f'{AQ}/res_{mod}.pkl')
