"""Robustez posterior de la tanda 38. Sólo DESC, sin escoger nuevas reglas."""
from estabilidad38 import BASE,pd,np,D


def main():
    archivos=["38","38B","38C","38D","38E","38F"]
    t=pd.concat([pd.read_csv(BASE/f"RESUMEN{k}.csv") for k in archivos],ignore_index=True)
    base=t.iloc[0]
    t["epocas"]=(t[["antes","medio_delta","actual"]]>0).sum(axis=1)
    t["cumple"]=(t.delta>0)&(t.dd<base.dd)&(t.ops>=4)&(t.ops*38>=100)&(t.sin5_delta>0)&(t.adverso>base.adverso)&(t.epocas>=2)
    t.to_csv(BASE/"COMPARACION38.csv",index=False,float_format="%.6f")
    panel=pd.read_csv(D/"PANEL_DESC.csv.gz")
    meses=np.unique(panel.loc[panel.sesion>=20080101,"sesion"]//100)
    x=pd.read_csv(BASE/"OPS38F.csv.gz").query("completo and not cancelada")
    a=pd.read_csv(BASE/"OPS38.csv.gz").query("completo and regla=='base'")
    # Bloques de tres meses observados consecutivos de DESC, sin acceder a meses reservados.
    rng=np.random.default_rng(381)
    arr=rng.integers(0,len(meses)-2,(10000,(len(meses)+2)//3))
    idx=(arr[:,:,None]+np.arange(3)).reshape(10000,-1)[:,:len(meses)]
    filas=[];anual=[]
    for k,b in x.groupby("regla"):
        cambios=b.groupby("sesion").neto.sum().subtract(a.groupby("sesion").neto.sum(),fill_value=0)
        d=cambios.groupby(cambios.index//100).sum().reindex(meses,fill_value=0)
        boot=d.to_numpy()[idx].mean(axis=1)
        mk=b.groupby("mercado").neto.sum()-a.groupby("mercado").neto.sum()
        anual.append(d.groupby(d.index//100).sum().rename(k))
        filas.append(dict(regla=k,media=d.mean(),lo3=np.quantile(boot,.025),hi3=np.quantile(boot,.975),
                          sin_pistas=cambios.drop([20240723,20241030],errors="ignore").sum(),
                          sin_abril=cambios.drop([20250407],errors="ignore").sum(),**mk.to_dict()))
    pd.DataFrame(filas).to_csv(BASE/"BLOQUES38.csv",index=False,float_format="%.5f")
    pd.concat(anual,axis=1).to_csv(BASE/"ANUAL38.csv",float_format="%.5f")


if __name__=="__main__":
    main()
