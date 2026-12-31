"""Verificación de riesgo por minuto en las mismas operaciones. Sólo DESC. K68: excluye."""
from estabilidad38 import BASE,pd,np
from barras import leer
from panel import exigir_desc


def cambios(b,x):
    partes=[]
    fechas=[]
    for r in x.itertuples():
        i=b.index.get_loc(pd.Timestamp(r.ejecutada))
        j=b.index.get_loc(pd.Timestamp(str(r.salida)+" "+r.hora_salida))
        assert i<j and b.open.iloc[j]==r.precio_salida
        tramo=b.iloc[i:j+1]
        assert tramo.low.iloc[0]<=r.precio_entrada or np.isclose(tramo.open.iloc[0],r.precio_entrada)
        # La última marca corresponde al open de salida. No se incluye el resto de su vela.
        v=tramo.close.to_numpy().copy()
        v[-1]=r.precio_salida
        pnl=(v-r.precio_entrada)*r.mult-r.costo
        assert np.isclose(pnl[-1],r.neto)
        partes.append(pd.Series(np.diff(pnl,prepend=0.),index=tramo.index))
        fechas.append((r.sesion,r.mercado,len(v),tramo.index.to_series().diff().max().total_seconds()/60))
    return pd.concat(partes),fechas


def main():
    x=pd.read_csv(BASE/"OPS38F.csv.gz").query("completo and not cancelada and regla in ['espera','cancela']")
    b=pd.read_csv(BASE/"OPS38.csv.gz").query("completo and regla=='base'").copy()
    b["precio_entrada"]=b.p
    b["ejecutada"]=b.sesion.astype(str)+" 15:55"
    x=pd.concat([b,x])
    exigir_desc(x.sesion)
    exigir_desc(x.salida)
    series={k:[] for k in x.regla.unique()}
    log=[]
    for mercado,q in x.groupby("mercado"):
        barras=leer(mercado,2008)
        for k,y in q.groupby("regla"):
            deltas,fechas=cambios(barras,y)
            series[k].append(deltas)
            log.extend([(k,*f) for f in fechas])
        del barras
    resumen=[];tramos=[]
    for k,s in series.items():
        pnl=pd.concat(s).groupby(level=0).sum().sort_index().cumsum()
        assert np.isclose(pnl.iloc[-1],x[x.regla==k].neto.sum())
        dd=pnl.cummax().clip(lower=0)-pnl
        hasta=dd.idxmax()
        inicio=pnl.loc[:hasta].idxmax()
        resumen.append(dict(regla=k,neto=pnl.iloc[-1],dd_m1=dd.max(),inicio=inicio,hasta=hasta,
                            beneficio_sobre_dd=pnl.iloc[-1]/dd.max()))
        tramos.append(pd.DataFrame(dict(capital=pnl,dd=dd)).groupby(pnl.index.date).agg(
            cierre=("capital","last"),minimo=("capital","min"),maximo=("capital","max"),caida=("dd","max")).assign(regla=k))
    pd.DataFrame(resumen).to_csv(BASE/"RIESGO38.csv",index=False,float_format="%.5f")
    pd.concat(tramos).to_csv(BASE/"INTRADIA38.csv",float_format="%.5f",index_label="fecha_ny")
    pd.DataFrame(log,columns=["regla","senal","mercado","barras","intervalo_max_min"]).to_csv(BASE/"COBERTURA38.csv",index=False)


if __name__=="__main__":
    main()
