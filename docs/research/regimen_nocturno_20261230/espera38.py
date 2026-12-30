"""Entrada programada a las 09:30 de la siguiente rueda. K68: excluye. Sólo DESC."""
import sys
from estabilidad38 import panel,cartera,marcas,evaluar,guardar,BASE,pd,np,presion
from barras import leer

MODOS=["esperar_d7","esperar_ibs","esperar_ambas","esperar_doble"]


def precios(a):
    partes=[]
    for m,g in a[a.completo].groupby("mercado"):
        b=leer(m,2008)
        t=b.index.hour*60+b.index.minute
        q=g[["mercado","sesion","fin1"]].copy()
        q["antes_am"]=q.fin1.map(b[t==569].set_index("ses").open)
        q["piso_rth"]=q.fin1.map(b[(t>=570)&(t<955)].groupby("ses").low.min())
        partes.append(q)
        del b
    pd.concat(partes).to_csv(BASE/"RTH38.csv.gz",index=False,compression={"method":"gzip","mtime":0})


def posponer(x,modo,p):
    x=x.copy()
    j={"esperar_d7":x.nivel==0,"esperar_ibs":x.nivel==1,"esperar_ambas":x.nivel<2,
       "esperar_doble":presion(x,"doble")}[modo]
    x["programada"]=j
    x["senal"]=x.sesion
    x["hora_entrada"]=np.where(j,"09:30","15:55")
    x["fecha_entrada"]=np.where(j,x.fin1,x.sesion).astype(int)
    x["precio_entrada"]=np.where(j,x.apertura,x.p)
    x["intra"]=x.fecha_entrada==x.salida
    x["bruto"]=(x.precio_salida-x.precio_entrada)*x.mult
    x["neto"]=x.bruto-x.costo
    x["adverso"]=x.bruto-x.estres
    x["tarde"]+=np.where(j,(x.demora-x.am1)*x.mult,0)
    x["antes"]=x.neto+np.where(j,(x.apertura-x.antes_am)*x.mult,0)
    x["pb"]=1e4*x.neto/(x.precio_entrada*x.mult)
    x.loc[j,"peor"]=np.minimum.reduce([x.piso_rth,np.where(x.fin>=2,x.bajo2,np.inf),
                                     np.where(x.fin>=3,x.bajo3,np.inf)])[j]
    x["excursion"]=(np.minimum(x.peor,x.precio_salida)-x.precio_entrada)*x.mult-x.costo
    # Marcar desde la compra efectiva. No existe exposición durante la espera.
    t=x.copy()
    t["p"]=x.precio_entrada
    temp=p.copy()
    y=x[j & x.completo]
    temp.loc[pd.MultiIndex.from_arrays([y.mercado,y.pos+1]),"minimo"]=y.piso_rth.to_numpy()
    z=marcas(t,temp)
    return x,z


def main():
    a,m,p=panel()
    if "--m1" in sys.argv: precios(a)
    f=pd.read_csv(BASE/"RTH38.csv.gz").set_index(["mercado","sesion"])
    a=a.join(f[["antes_am","piso_rth"]],on=["mercado","sesion"],validate="one_to_one")
    base=cartera(a,"base")
    filas=[];ops=[];series=[]
    for salida in ("base","dos"):
        b=cartera(a,salida)
        for modo in MODOS:
            k=modo+("_2" if salida=="dos" else "")
            x,z=posponer(b,modo,p)
            t=x[x.completo]
            assert (t.fecha_entrada<=t.salida).all()
            ops.append(x.assign(regla=k))
            series.append(z.assign(regla=k))
            filas.append(dict(regla=k,intra=t.intra.sum(),sin_antes=t.antes.isna().sum(),
                              antes_am=t.antes.sum(),**evaluar(x,base,m,z)))
    guardar((pd.concat(ops),pd.concat(series),pd.DataFrame(filas)),"38C")


if __name__=="__main__":
    main()
