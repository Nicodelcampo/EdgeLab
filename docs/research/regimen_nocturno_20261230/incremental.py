"""Diferencias emparejadas por mes y contribución de operaciones desplazadas."""
from transferencia import BASE,pd,np,D


def main():
    panel=pd.read_csv(D/"PANEL_DESC.csv.gz")
    meses=np.unique(panel.loc[panel.sesion>=20080101,"sesion"]//100)
    x=pd.read_csv(BASE/"LIMITES_OPS.csv.gz").query("completo and tope==4")
    y=pd.read_csv(BASE/"OPS.csv.gz").query("completo and modo=='paralela'")
    rng=np.random.default_rng(351)
    muestras=rng.integers(len(meses),size=(10000,len(meses)))
    filas=[]
    def evaluar(nombre,b,a):
        def mensual(o):
            return o.groupby(o.sesion//100).neto.sum().reindex(meses,fill_value=0)
        def nuevas(o,p):
            idx=["sesion","mercado"]
            return o[~o.set_index(idx).index.isin(p.set_index(idx).index)]
        mas,menos=nuevas(b,a),nuevas(a,b)
        d=mensual(b)-mensual(a)
        assert np.isclose(d.sum(),mas.neto.sum()-menos.neto.sum())
        lo,hi=np.quantile(d.to_numpy()[muestras].mean(axis=1),[.025,.975])
        filas.append(dict(cambio=nombre,agrega=len(mas),suma=mas.neto.sum(),desplaza=len(menos),
                          resta=menos.neto.sum(),total=d.sum(),mes=d.mean(),p025=lo,p975=hi,
                          sin3=d.sort_values().iloc[:-3].sum(),reciente=d[d.index>=202201].sum()))
    for k in ["d7","ibs10","lunes","dos","fuera","union"]:
        q=y[y.regla==k]
        evaluar("prima_"+k,q[q.regimen=="pos"],q[q.regimen=="todo"])
    for b,a in [("pareja","d7"),("union","pareja")]:
        evaluar(b+"-"+a,x[x.regla==b],x[x.regla==a])
    pd.DataFrame(filas).to_csv(BASE/"INCREMENTAL.csv",index=False,float_format="%.3f")


if __name__=="__main__":
    main()
