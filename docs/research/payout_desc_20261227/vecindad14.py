"""Promedio de todas las fechas comparables por evento, misma tolerancia de 10 pb."""
from impulso14 import DIR, pd, con_movimiento


def medir(g):
    filas=[]
    for (m,e,s),h in g.groupby(["mercado","anio","lado"]):
        c=h[~h.evento]
        for a in h[h.evento].itertuples():
            y=c[(c.mov-a.mov).abs()<=10]
            if len(y):
                filas.append(dict(mercado=m,anio=e,lado=s,sesion=a.sesion,controles=len(y),
                                  neto=a.neto,control=y.neto.mean(),dif=a.neto-y.neto.mean()))
    return pd.DataFrame(filas)


if __name__=="__main__":
    v=medir(con_movimiento())
    v.to_csv(DIR/"VECINDAD14.csv",index=False)
    print(v.groupby([v.anio>=2020,"mercado","lado"]).dif.agg(["size","mean"]))
