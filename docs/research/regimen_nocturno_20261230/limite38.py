"""Compra limitada con respaldo. K68: excluye. Sólo DESC."""
import sys
from estabilidad38 import panel,cartera,marcas,evaluar,guardar,pd,np,BASE
from barras import leer
from edgelab import costos


def extraer(base):
    filas=[]
    for mercado,g in base[base.completo & (base.nivel!=2)].groupby("mercado"):
        b=leer(mercado,2008)
        tick=costos.tick_size(g.contrato.iloc[0])
        l=b.low.to_numpy()
        o=b.open.to_numpy()
        for r in g.itertuples():
            def pos(fecha,hora):
                return b.index.get_loc(pd.Timestamp(str(int(fecha))+" "+hora))
            i=pos(r.sesion,"15:55")
            fin=pos(r.fin1,"15:55")
            assert np.isclose(o[i],r.p) and np.isclose(o[fin],r.sal1)
            for plazo,j in [("tarde",b.index.searchsorted(pd.Timestamp(str(r.sesion)+" 16:40"))),("am",pos(r.fin1,"09:30"))]:
                assert i<j<fin and j+1<fin
                for frac in (.25,.5):
                    precio=np.floor((r.c-frac*(r.alto-r.bajo))/tick+1e-8)*tick
                    def llenar(d,pen):
                        toca=np.flatnonzero(l[i+d:j+d]<=precio-pen*tick+1e-8)
                        return (i+d+int(toca[0]),precio) if len(toca) else (j+d,o[j+d])
                    h,px=llenar(0,1)
                    filas.append(dict(sesion=r.sesion,mercado=mercado,plazo=plazo,frac=frac,limite=precio,
                                      llena=h<j,llena2=llenar(0,2)[0]<j,llena_tarde=llenar(1,1)[0]<j+1,
                                      minimo_am=l[h:j].min() if h<j else np.nan,cuando=b.index[h],precio=px,dos_ticks=llenar(0,2)[1],
                                      hora_espera=b.index[j],espera=o[j],tarde1=llenar(1,1)[1],minimo=l[h:fin].min(),
                                      minimo_espera=l[j:fin].min()))
        del b
    pd.DataFrame(filas).to_csv(BASE/"EJECUCION38.csv.gz",index=False,compression={"method":"gzip","mtime":0})


def version(base,p,libro,plazo,frac,nivel):
    k=f"{plazo}_{int(frac*100)}_{nivel}"
    x=base.copy()
    f=libro[(libro.plazo==plazo)&(libro.frac==frac)].set_index(["sesion","mercado"])
    x=x.join(f.add_prefix("ord_"),on=["sesion","mercado"],validate="one_to_one")
    j=x.completo & x.nivel.isin({"ibs":[1],"d7":[0],"ambas":[0,1],"control":[0,1]}[nivel])
    precio="ord_espera" if nivel=="control" else "ord_precio"
    piso="ord_minimo_espera" if nivel=="control" else "ord_minimo"
    x["senal"]=x.sesion
    x["regla"]=k
    x["precio_entrada"]=np.where(j,x[precio],x.p)
    x["ejecutada"]=x.sesion.astype(str)+" 15:55"
    x.loc[j,"ejecutada"]=x.loc[j,"ord_cuando" if nivel!="control" else "ord_hora_espera"]
    x["modificada"]=j
    x["mejora"]=(x.p-x.precio_entrada)*x.mult
    x["dos_ticks"]=x.neto+np.where(j,(x.p-x.ord_dos_ticks)*x.mult,0) if nivel!="control" else x.neto+x.mejora
    x["bruto"]+=x.mejora
    x["neto"]+=x.mejora
    x["adverso"]+=x.mejora
    if nivel!="control":
        x["tarde"]+=np.where(j,(x.demora-x.ord_tarde1)*x.mult,0)
    else:
        x["tarde"]=np.nan
    x["pb"]=1e4*x.neto/(x.precio_entrada*x.mult)
    x.loc[j,"peor"]=np.minimum.reduce([x[piso],np.where(x.fin>=2,x.bajo2,np.inf),
                                       np.where(x.fin>=3,x.bajo3,np.inf)])[j]
    x["excursion"]=(np.minimum(x.peor,x.precio_salida)-x.precio_entrada)*x.mult-x.costo
    t=x.copy()
    t["p"]=x.precio_entrada
    temp=p.copy()
    y=x[j]
    temp.loc[pd.MultiIndex.from_arrays([y.mercado,y.pos+1]),"minimo"]=y[piso].to_numpy()
    z=marcas(t,temp)
    return x,z


def main():
    a,m,p=panel()
    base=cartera(a,"base")
    if "--m1" in sys.argv: extraer(base)
    libro=pd.read_csv(BASE/"EJECUCION38.csv.gz")
    ops=[];series=[];filas=[]
    for plazo in ["tarde","am"]:
        for frac,nivel in [(.25,"ambas"),(.5,"ambas"),(.25,"ibs"),(.25,"d7"),(.25,"control")]:
            x,z=version(base,p,libro,plazo,frac,nivel)
            k=x.regla.iloc[0]
            t=x[x.completo]
            y=t[t.modificada]
            ok=y.ord_llena.eq(True)&(nivel!="control")
            r=evaluar(x,base,m,z)
            if nivel=="control": r["demora"]=np.nan
            filas.append(dict(regla=k,llenadas=ok.sum(),intentos=len(y),descuento=y[ok].mejora.sum(),
                              rescate=y[~ok].mejora.sum(),dos_ticks=t.dos_ticks.sum(),
                              intra=(pd.to_datetime(t.ejecutada,format="mixed").dt.strftime("%Y%m%d").astype(int)==t.salida).sum(),**r))
            ops.append(x)
            series.append(z.assign(regla=k))
    guardar((pd.concat(ops),pd.concat(series),pd.DataFrame(filas)),"38E")


if __name__=="__main__":
    main()
