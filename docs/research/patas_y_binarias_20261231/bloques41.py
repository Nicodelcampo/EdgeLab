"""Sólo DESC. Sensibilidad por bloques mensuales de las dos duraciones señaladas."""
from tokio41 import D,np,pd


def medir():
    x=pd.read_csv(D/"TICKS41.csv.gz").query("minuto==55 and plazo in [5,300]").dropna(subset=["mid"])
    x["ev"]=np.where(x.mid>0,.9,np.where(x.mid<0,-1.,0.))
    x["grupo"]=np.where(x.clase=="control","control","pago")
    filas=[]
    for (plazo,lat),g in x.groupby(["plazo","demora"]):
        z=g.groupby([g.sesion//100,"grupo"]).ev.agg(["sum","count"]).unstack(fill_value=0)
        idx=np.random.default_rng(41).integers(len(z),size=(10000,len(z)))
        def remuestreo(k):
            return z["sum",k].to_numpy()[idx].sum(axis=1)/z["count",k].to_numpy()[idx].sum(axis=1)
        pago=remuestreo("pago")
        dif=pago-remuestreo("control")
        a=g[g.grupo=="pago"]
        anual=a.groupby(a.sesion//10000).ev.mean()
        filas.append(dict(plazo=plazo,demora=lat,meses=len(z),positivos=(anual>0).sum(),anios=len(anual),
            bajo=np.quantile(pago,.025),alto=np.quantile(pago,.975),
            diferencia_baja=np.quantile(dif,.025),diferencia_alta=np.quantile(dif,.975)))
    pd.DataFrame(filas).to_csv(D/"BLOQUES41.csv",float_format="%.6f",index=False)


if __name__=="__main__":
    medir()
