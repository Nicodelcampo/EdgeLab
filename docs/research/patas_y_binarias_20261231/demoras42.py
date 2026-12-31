"""Fragilidad a demora en fechas comunes de DESC. K68: spot, sin empalmes."""
from tokio41 import D,a5_bloque,pd,np

PAGOS=(50,60,70,75,80,90,92)


def comparar(x):
    v=x.pivot(index="sesion",columns="demora",values="cambio")[[1,2,5]]
    if not all(a5_bloque(s)=="DESC" for s in v.index):
        raise ValueError("Sólo DESC")
    z=v.dropna()
    if z.empty:
        raise ValueError("No hay fechas con las tres demoras")
    for criterio in ("1s","2s","5s","uniforme","peor"):
        if criterio=="uniforme":
            a=z.to_numpy()
        elif criterio=="peor":
            a=z.min(axis=1).to_numpy()[:,None]
        else:
            a=z[int(criterio[0])].to_numpy()[:,None]
        aciertos=(a>0).mean(axis=1)
        empates=(a==0).mean(axis=1)
        for empate in ("devuelto","perdido"):
            perdida=1-aciertos-(empates if empate=="devuelto" else 0.)
            for pct in PAGOS:
                ev=aciertos*(pct/100)-perdida
                mitad=z.index<20230101
                yield dict(demora=criterio,empate=empate,pago=pct,n=len(z),faltan=len(v)-len(z),
                    acierto=aciertos.mean(),iguales=empates.mean(),
                    equilibrio=100*perdida.mean()/aciertos.mean() if aciertos.sum() else np.nan,
                    ev=ev.mean(),hasta22=ev[mitad].mean() if mitad.any() else np.nan,
                    desde23=ev[~mitad].mean() if (~mitad).any() else np.nan,
                    faltan_pierden=(ev.sum()-(len(v)-len(z)))/len(v))


def main():
    j=pd.read_csv(D/"TICKS41.csv.gz").query("minuto==55 and plazo in [5,300]").copy()
    j["grupo"]=np.where(j.clase=="control","control","pago")
    j=j.rename(columns=dict(mid="cambio")).assign(par="USDJPY")
    e=pd.read_csv(D/"EUROPA41.csv.gz").query("evento=='Londres' and plazo==300")
    claves=["par","grupo","plazo"]
    filas=[]
    for k,g in pd.concat([j,e],ignore_index=True).groupby(claves):
        filas.extend(dict(zip(claves,k),**r) for r in comparar(g))
    pd.DataFrame(filas).to_csv(D/"DEMORAS42.csv",index=False,float_format="%.8f")


if __name__=="__main__":
    main()
