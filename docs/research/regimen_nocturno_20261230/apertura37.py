"""Apertura en la pata adicional. K68: excluye, sólo DESC."""
import sys
from lunes37 import preparar,comparar,curva,medir,pd,np,D,BASE
from barras import leer
from medir import prueba


def verificar(y):
    precios=[]
    for m,g in y.groupby("mercado"):
        b=leer(m,2008)
        for r in g.itertuples():
            i=pd.Timestamp(str(r.sesion)+" 15:55")
            j=pd.Timestamp(str(r.salida)+" 09:30")
            paso=pd.Timedelta(minutes=1)
            assert b.loc[i,"ses"]==r.sesion and b.loc[j,"ses"]==r.salida
            precios.append(dict(mercado=m,sesion=r.sesion,entrada=b.loc[i,"open"],
                                entrada1=b.loc[i+paso,"open"],sal=b.loc[j,"open"],
                                sal_tarde=b.loc[j+paso,"open"],piso=b.loc[i:j-paso,"low"].min()))
        del b
    pd.DataFrame(precios).to_csv(BASE/"COTEJO37.csv",index=False)


def main():
    a,m=preparar()
    p=pd.read_csv(D/"PANEL_DESC.csv.gz").set_index(["mercado","pos"])
    ref=pd.read_csv(BASE/"OPS37.csv.gz").query("regla=='pareja' and tope==4")
    # Igual ocupación que la salida a una rueda, incluso la prohibición de reentrada.
    x=pd.read_csv(BASE/"PARTES_OPS.csv.gz").query("regla=='corta'").copy()
    x["regla"]="apertura"
    x["hora_salida"]=np.where(x.nivel==2,"09:30","15:55")
    y=x[x.nivel==2].copy()
    assert y.completo.all() and y.fin.eq(1).all()
    if "--m1" in sys.argv:
        verificar(y)
    f=pd.read_csv(BASE/"COTEJO37.csv").set_index(["mercado","sesion"])
    y=y.set_index(["mercado","sesion"])
    assert len(f)==len(y) and f.index.is_unique
    y=y.join(f,validate="one_to_one")
    for i,j in [("entrada","p"),("entrada1","demora"),("sal","apertura")]:
        np.testing.assert_allclose(y[i],y[j],atol=1e-7,rtol=0)
    y["precio_salida"]=y.sal
    y["bruto"]=(y.sal-y.p)*y.mult
    y["neto"]=y.bruto-y.costo
    y["adverso"]=y.bruto-y.estres
    y["tarde"]=(y.sal_tarde-y.entrada1)*y.mult-y.costo
    y["pb"]=1e4*y.neto/(y.p*y.mult)
    y["peor"]=np.minimum(y.piso,y.sal)
    y["excursion"]=(y.peor-y.p)*y.mult-y.costo
    q=1e4*((a.apertura-a.p)*a.mult-a.costo)/(a.p*a.mult)
    claves=["mercado","mes","positiva"]
    c=q.where(a.completo).groupby([a[k] for k in claves]).agg(["sum","count"])
    y=y.reset_index().join(c,on=claves)
    assert y["count"].gt(1).all()
    y["control"]=(y["sum"]-y.pb)/(y["count"]-1)
    y=y.drop(columns=["sum","count"])
    # Sin solapes por índice, esta marca únicamente corresponde a la posición de lunes.
    for r in y.itertuples():
        p.loc[(r.mercado,r.pos+1),["p","minimo"]]=[r.sal,r.piso]
    z=pd.concat([x[x.nivel!=2],y],ignore_index=True).sort_values("pos")
    z=z.drop(columns=[c for c in z if c.startswith("lunes_") or c.startswith("control_")])
    v=curva(z,p)
    delta=y.pb-y.control
    fila=dict(dd=v.dd.max(),ratio=v.neto.sum()/v.dd.max(),cota=v.dd_cota.max(),peor_dia=v.neto.min(),
              **medir(z,m),**comparar(z,ref,m),aporte_sin7abril=comparar(z[z.sesion!=20250407],ref[ref.sesion!=20250407],m)["aporte"],
              lunes=y.neto.sum(),lunes_tarde=y.tarde.sum(),lunes_extra_pb=delta.mean(),
              lunes_p=prueba(delta.groupby(y.mes).sum()),lunes_sin5=y.groupby("sesion").neto.sum().sort_values().iloc[:-5].sum())
    pd.DataFrame([fila]).to_csv(BASE/"APERTURA.csv",index=False,float_format="%.6f")
    z.to_csv(BASE/"APERTURA_OPS.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    v.to_csv(BASE/"APERTURA_MARCAS.csv",float_format="%.6f")


if __name__=="__main__":
    main()
