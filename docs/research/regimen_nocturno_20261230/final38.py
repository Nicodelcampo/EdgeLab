"""Comparación final de órdenes. K68: excluye, sólo DESC."""
import sys
from estabilidad38 import panel,cartera,marcas,evaluar,guardar,pd,np,BASE,presion
from limite38 import extraer


def combinar(b,p,f,modo):
    x=b.join(f.add_prefix("ord_"),on=["mercado","sesion"],validate="one_to_one")
    usa=x.completo & (x.nivel<2)
    doble=presion(x,"doble") & usa
    espera=doble & (modo=="espera")
    corta=doble & (modo=="cancela")
    limite=usa & ~espera
    cancela=corta & ~x.ord_llena.eq(True)
    x["senal"]=x.sesion
    x["salida_plan"]=x.salida
    x["cancelada"]=cancela
    x["precio_entrada"]=np.select([espera,limite],[x.apertura,x.ord_precio],x.p)
    x["ejecutada"]=pd.to_datetime(x.sesion.astype(str)+" 15:55")
    x.loc[usa,"ejecutada"]=pd.to_datetime(x.loc[usa,"ord_cuando"])
    x.loc[espera,"ejecutada"]=pd.to_datetime(x.loc[espera,"ord_hora_espera"])
    x.loc[corta,"manana"]=True
    x.loc[corta,"fin"]=1
    x.loc[corta,"salida"]=x.fin1
    x.loc[corta,"hora_salida"]="09:30"
    x.loc[corta,"precio_salida"]=x.apertura
    x.loc[corta,"piso_am"]=x.ord_minimo_am
    x["intra"]=x.ejecutada.dt.strftime("%Y%m%d").astype(int).eq(x.salida)
    x["bruto"]=(x.precio_salida-x.precio_entrada)*x.mult
    x["neto"]=x.bruto-x.costo
    x["adverso"]=x.bruto-x.estres
    x["pb"]=1e4*x.neto/(x.precio_entrada*x.mult)
    entrada=np.select([espera,limite],[x.am1,x.ord_tarde1],x.demora)
    salida=np.select([x.manana,x.fin==1,x.fin==2],[x.am1,x.retardo1,x.retardo2],x.retardo3)
    x["tarde"]=np.where(corta & ~x.ord_llena_tarde.eq(True),0,(salida-entrada)*x.mult-x.costo)
    x["dos_ticks"]=np.where(corta & ~x.ord_llena2.eq(True),0,
        (x.precio_salida-np.where(limite,x.ord_dos_ticks,x.precio_entrada))*x.mult-x.costo)
    x["primero"]=np.where(espera,x.ord_minimo_espera,x.ord_minimo)
    x.loc[usa,"peor"]=np.minimum.reduce([x.primero,np.where(x.fin>=2,x.bajo2,np.inf),
                                       np.where(x.fin>=3,x.bajo3,np.inf)])[usa]
    x.loc[corta,"peor"]=x.piso_am
    x["excursion"]=(np.minimum(x.peor,x.precio_salida)-x.precio_entrada)*x.mult-x.costo
    t=x[~cancela].copy()
    t["p"]=t.precio_entrada
    temp=p.copy()
    y=x[usa & ~corta]
    temp.loc[pd.MultiIndex.from_arrays([y.mercado,y.pos+1]),"minimo"]=y.primero.to_numpy()
    z=marcas(t,temp)
    x.loc[cancela,["ejecutada"]]=pd.NaT
    x.loc[cancela,["precio_entrada","precio_salida"]]=np.nan
    x.loc[cancela,["bruto","neto","adverso","costo","pb","excursion"]]=0
    return x,z


def main():
    a,m,p=panel()
    base=cartera(a,"base")
    dos=cartera(a,"dos")
    if "--m1" in sys.argv:
        extraer(pd.concat([base,dos]).drop_duplicates(["mercado","sesion"]))
    f=pd.read_csv(BASE/"EJECUCION38.csv.gz").query("plazo=='am' and frac==0.25").set_index(["mercado","sesion"])
    ops=[];series=[];filas=[]
    for b,suf in [(base,""),(dos,"_2")]:
        for modo in ["limite","espera","cancela"]:
            k=modo+suf
            x,z=combinar(b,p,f,modo)
            t=x[~x.cancelada]
            r=evaluar(t,base,m,z)
            r["demora"]=x[x.completo].tarde.sum()
            filas.append(dict(regla=k,canceladas=x.cancelada.sum(),intra=t[t.completo].intra.sum(),
                              dos_ticks=x[x.completo].dos_ticks.sum(),**r))
            ops.append(x.assign(regla=k))
            series.append(z.assign(regla=k))
    conjunto=pd.concat(ops)
    guardar((conjunto,pd.concat(series),pd.DataFrame(filas)),"38F")
    y=conjunto[(conjunto.regla=="espera") & conjunto.completo].copy()
    y["via"]=np.select([y.nivel==2,presion(y,"doble"),y.ord_llena.eq(True)],
                        ["lunes","esperar_apertura","limite"],"rescate")
    y["limite"]=y.ord_limite.where(y.via.isin(["limite","rescate"]))
    y["salida_ny"]=pd.to_datetime(y.salida.astype(str)+" "+y.hora_salida)
    y["señal"]=y.nivel.map({0:"D7",1:"IBS",2:"Lunes"})
    y["variacion_entrada"]=(y.p-y.precio_entrada)*y.mult
    cols="sesion mercado contrato señal via limite ejecutada precio_entrada salida_ny precio_salida bruto costo neto adverso tarde dos_ticks variacion_entrada".split()
    y.sort_values(["ejecutada","mercado"])[cols].to_csv(BASE/"CARTERA38.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    main()
