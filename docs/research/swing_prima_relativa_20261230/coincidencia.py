"""Corte posterior por mínimos coincidentes. Sólo DESC, K68: excluye."""
from control import cargar,operar,resumen,pd,np,D,INDICES


def medir_cruce():
    a,m=cargar(True)
    filas=[];series=[]
    a["v"]=np.select([a.fin==h for h in [1,2,3]],[a["r"+str(h)] for h in [1,2,3]])
    a["cf"]=a.groupby(["mercado","mes"]).v.transform("mean")
    a["ca"]=a.groupby("sesion").v.transform("mean")
    for mercado in INDICES:
        for nombre,ok in [("propio",a.d7),("ambos",a.d7&a.otro),("solo_propio",a.d7&~a.otro),
                          ("solo_otro",~a.d7&a.d7_ok&a.otro),("ambos_sin_prima",a.d7&a.otro)]:
            q=a[(a.mercado==mercado)&ok&((a.prima>0)|(nombre=="ambos_sin_prima"))]
            x=operar(a,mercado+"_"+nombre,q.sort_values("pos"))
            x["control_fecha"]=x.cf
            x["control_activo"]=x.ca
            series.append(x)
            for etapa,ini,fin in [("todo",2008,2027),("inicio",2008,2018),("medio",2018,2022),("reciente",2022,2027)]:
                mm=m[(m>=ini*100)&(m<fin*100)]
                y=x[x.mes.isin(mm)]
                filas.append(dict(mercado=mercado,regla=nombre,etapa=etapa,faltan=(~y.completo).sum(),
                                  **resumen(y[y.completo],mm)))
    pd.DataFrame(filas).to_csv(D/"CRUCE.csv",index=False,float_format="%.6f")
    pd.concat(series).to_csv(D/"CRUCE_OPS.csv.gz",index=False,float_format="%.8f",compression={"method":"gzip","mtime":0})


if __name__=="__main__":
    medir_cruce()
