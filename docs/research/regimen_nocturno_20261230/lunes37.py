"""Tanda 37. DESC, K68: excluye por calendario. Plan en PLAN37.md."""
from riesgo import curva,limitar,preparar,operar,medir,pd,np,BASE,D


def candidatos(a,k):
    base=a.positiva & (a.d7|a.ibs10)
    lunes=a.lunes & ((k=="todos_lunes") | ((k=="lunes_pos") & a.positiva)
                     | ((k in ("principal","reserva")) & ~a.positiva))
    ok=base|lunes
    if k=="union":
        ok=a.union&a.positiva
    if k=="d7":
        ok=a.d7&a.positiva
    q=a[ok].copy()
    q["nivel"]=np.select([q.d7&q.positiva,q.ibs10&q.positiva],[0,1],default=2)
    campos=["pos","nq","ibs","orden"]
    asc=[True,False,True,True]
    if k not in ("d7","pareja","union"):
        campos.insert(1,"nivel")
        asc.insert(1,True)
    return q.sort_values(campos,ascending=asc)


def con_reserva(q,tope):
    ocupadas={}
    ids=[]
    for i,r in q.iterrows():
        ocupadas={s:f for s,f in ocupadas.items() if f>=r.pos}
        if r.mercado in ocupadas or len(ocupadas)>=tope-int(r.nivel!=0):
            continue
        ids.append(i)
        ocupadas[r.mercado]=r.pos+r.fin
    return q.loc[ids]


def comparar(x,ref,m):
    def completas(t):
        return t[t.completo].set_index(["sesion","mercado"])
    b,a=completas(x),completas(ref)
    nuevas=b[~b.index.isin(a.index)]
    perdidas=a[~a.index.isin(b.index)]
    def dif(col):
        return b[col].groupby(level=0).sum().subtract(a[col].groupby(level=0).sum(),fill_value=0)
    dias=dif("neto")
    meses=dias.groupby(dias.index//100).sum().reindex(m,fill_value=0)
    anios=meses.groupby(meses.index//100).sum()
    assert np.isclose(dias.sum(),nuevas.neto.sum()-perdidas.neto.sum())
    lo,hi=np.quantile(np.random.default_rng(37).choice(meses.to_numpy(),(10000,len(m))).mean(axis=1),[.025,.975])
    return dict(agrega=len(nuevas),suma=nuevas.neto.sum(),desplaza=len(perdidas),resta=perdidas.neto.sum(),
                aporte=dias.sum(),adverso=dif("adverso").sum(),sin5_delta=dias.sort_values().iloc[:-5].sum(),
                peor_exclusion=anios.sum()-anios.max(),antes=anios[anios.index<2018].sum(),
                medio_delta=anios[anios.index.isin(range(2018,2022))].sum(),
                actual=anios[anios.index>=2022].sum(),lo=lo,hi=hi)


def main():
    a,m=preparar()
    panel=pd.read_csv(D/"PANEL_DESC.csv.gz").set_index(["mercado","pos"])
    filas=[];ops=[];curvas=[]
    for tope in (2,4):
        for k in ["pareja","d7","union","prioridad","principal","todos_lunes","lunes_pos","reserva"]:
            q=candidatos(a,k)
            b=con_reserva(q,tope) if k=="reserva" else limitar(q,tope)
            x=pd.concat([operar(a,k,g) for _,g in b.groupby("mercado")]).sort_values("pos")
            assert len(x)==len(b)
            if k=="pareja": ref=x
            z=curva(x,panel)
            ops.append(x.assign(tope=tope))
            curvas.append(z.assign(regla=k,tope=tope))
            filas.append(dict(regla=k,tope=tope,dd=z.dd.max(),cota=z.dd_cota.max(),peor_dia=z.neto.min(),
                              retorno_dd=z.neto.sum()/z.dd.max(),**medir(x,m),**comparar(x,ref,m)))
    pd.DataFrame(filas).to_csv(BASE/"LUNES.csv",index=False,float_format="%.5f")
    pd.concat(curvas).to_csv(BASE/"MARCAS37.csv.gz",compression={"method":"gzip","mtime":0})
    pd.concat(ops).to_csv(BASE/"OPS37.csv.gz",index=False,compression={"method":"gzip","mtime":0})


if __name__=="__main__":
    main()
