"""K68: intrasesión. Mismo universo ES, misma presión y stop que en 20."""
from calendario20 import panel,preparar,pd,np,DIR,azar,exigir_desc,leer
from m1 import salida,costos


def retraso(x):
    b=leer("ES",2008).between_time("10:33","12:32")
    b=b[b.ses.isin(x.sesion)]
    assert b.groupby("ses").size().eq(120).all()
    v=costos.tick_value_usd("MES")
    tick=costos.tick_size("MES")
    r=int((240-costos.friccion_rt_usd("MES"))/v)
    o=b[["open","high","low"]].to_numpy().reshape(-1,120,3)
    assert np.array_equal(b.ses.unique(),x.sesion)
    return [salida(*u.T,l,r,tick,v)[0] for u,l in zip(o,x.NQ)]


def evaluar():
    x=preparar(panel(),"NQ")
    exigir_desc(x.sesion)
    x["neto_nq"]=np.where(x.NQ>0,x.largo,x.corto)-x.costo
    x["demora"]=retraso(x)-x.costo
    x["entra"]=x.pareja!=0
    x["extra"]=x.neto_nq-x.groupby(["mes","franja","NQ"]).neto_nq.transform("mean")
    x["contraste"]=x.groupby(["mes","franja","NQ"]).entra.transform("nunique")>1
    x["delta"]=np.where(x.entra,0,-x.neto_nq)
    x["larga"]=x.largo-x.costo
    x["corta"]=x.corto-x.costo
    x["etapa"]=np.where(x.anio<2020,"anterior","reciente")
    x.groupby(["etapa","centro","NQ","CL"]).agg(n=("sesion","size"),larga=("larga","mean"),
        corta=("corta","mean"),seguir_nq=("neto_nq","mean")).to_csv(DIR/"SIGNOS21.csv",float_format="%.5f")
    filas=[]
    for periodo,g in [("anterior",x[x.anio<2020]),("reciente",x[x.anio>=2020]),
                      ("pausa",x[x.anio.between(2023,2025)]),*x[x.anio>=2020].groupby("anio")]:
        for z,h in [("total",g),("centro",g[g.centro]),("bordes",g[~g.centro])]:
            y=h[h.entra]
            filas.append(dict(periodo=periodo,zona=z,n=len(h),n_pareja=len(y),n_con_control=y.contraste.sum(),
              nq=h.neto_nq.mean(),pareja=y.neto_nq.mean(),descartadas=h[~h.entra].neto_nq.mean(),
              total_nq=h.neto_nq.sum(),total_pareja=y.neto_nq.sum(),delta=h.delta.sum(),
              p_delta=azar(h.groupby("mes").delta.sum()),extra=y.extra.mean(),
              p_extra=azar(y.groupby("mes").extra.sum()),demora=y.demora.mean()))
    pd.DataFrame(filas).to_csv(DIR/"APORTE21.csv",index=False,float_format="%.6f")
    a=x[(x.anio>=2020)&x.entra]
    pd.DataFrame([dict(excluido=j,n=len(g),neto=g.neto_nq.mean(),estres=(g.neto_nq+g.costo-g.adverso).mean(),
                  sin5=g.neto_nq.sort_values().iloc[:-5].mean()) for j in range(2020,2027)
                  for g in [a[a.anio!=j]]]).to_csv(DIR/"ESTABILIDAD21.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    evaluar()
