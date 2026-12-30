"""Extremos y demora M1 de la noche. Sólo DESC. K68: excluye."""
from lunes37 import pd,np,BASE,preparar
from barras import leer


def extraer():
    a,_=preparar()
    series=[]
    for mercado,g in a[a.completo].groupby("mercado"):
        b=leer(mercado,2008)
        t=b.index.hour*60+b.index.minute
        r=g[["mercado","sesion","fin1","p","apertura","demora"]].copy()
        for minuto,col,fecha in [(955,"p","sesion"),(956,"demora","sesion"),(570,"apertura","fin1"),(571,"am1","fin1")]:
            v=r[fecha].map(b[t==minuto].set_index("ses").open)
            if col in r:
                np.testing.assert_allclose(r[col],v,rtol=0,atol=1e-7,equal_nan=True)
            else:
                r[col]=v
        tarde=b[(t>=955)&(t<1020)].groupby("ses").low.min()
        noche=b[(t>=1080)|(t<570)].groupby("ses").low.min()
        r["piso_am"]=np.minimum(r.sesion.map(tarde),r.fin1.map(noche))
        print(mercado,len(r),r.isna().sum().to_dict(),flush=True)
        series.append(r)
        del b
    pd.concat(series).to_csv(BASE/"PRECIOS38.csv.gz",index=False,compression={"method":"gzip","mtime":0})


if __name__=="__main__":
    extraer()
