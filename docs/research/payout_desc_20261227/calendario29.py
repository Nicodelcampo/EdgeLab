"""K68: intrasesión. Presión de CL conocida al menos dos minutos antes de entrar."""
from sensores24 import pd,np,DIR,exigir_desc,leer,presion
from evaluar import base_causal,calendario,serie,PLANES,rt
from medir17 import azar,holm
from tamano14 import sim

RELOJ=[20201019,20201020,20201022]
TRIO=["GC","RTY","YM"]


def cargar():
    a=pd.read_csv(DIR/"OPERACIONES.csv.gz")
    x=pd.read_csv(DIR/"OPERACIONES14.csv.gz")
    for g in (a,x):
        exigir_desc(g.sesion)
    a=base_causal(a)
    t=pd.to_datetime(a.entra_ny)
    a["inicio"]=t.dt.hour*60+t.dt.minute
    a["lado"]=a.lado.map({"COMPRA":1,"VENTA":-1})
    assert a.lado.notna().all()
    a["original"]=True
    x=x[(x.sesion>=20200101)&~x.sesion.isin(RELOJ)]
    c=x[(x.regla=="cierre")&(x.mercado=="NQ")&(x.alto|x.curva)].assign(pata="cierre")
    u=x[(x.regla=="revierte")&x.mercado.isin(TRIO)&x.alto].copy()
    u["pata"]=u.mercado
    return pd.concat([a,c.assign(original=False),u.assign(original=False)],ignore_index=True)


def sensor(a):
    b=leer("CL",2018,volumen=True).between_time("08:00","15:00")
    b=b[~b.ses.isin(RELOJ)]
    b["p"]=presion(b)
    # La última vela de una ventana de 60 termina en inicio menos dos.
    fin=b.index.hour*60+b.index.minute+3
    f=pd.DataFrame(dict(sesion=b.ses,inicio=fin,
         rango=(b.high.rolling(60).max()-b.low.rolling(60).min())/b.open.shift(59).abs(),
         flujo=np.sign(b.p.rolling(60).sum())))
    ok=b.index.to_series().diff(59)==pd.Timedelta(minutes=59)
    f=f[ok&f.inicio.isin(a.inicio)&np.isfinite(f.rango)].copy()
    f["mediana"]=f.groupby("inicio").rango.transform(lambda z:z.shift().rolling(40).median())
    return f.reset_index(drop=True)


def auditar(g):
    z=g[g.veto]
    y=g[~g.veto]
    ref=g.groupby(["mes","lado"]).neto.transform("mean")
    exceso=y.neto-ref.loc[y.index]
    return dict(n=len(g),datos=g.mediana.notna().sum(),omitidas=len(z),quedan=len(y),
                antes=g.neto.mean(),despues=y.neto.mean(),bruto=y.bruto.mean(),
                total_base=g.neto.sum(),total_filtro=y.neto.sum(),delta=-z.neto.sum(),
                temprano=-z[z.sesion<20230101].neto.sum(),tarde=-z[z.sesion>=20230101].neto.sum(),
                exceso=exceso.mean(),p_delta=azar(-z.groupby("mes").neto.sum()),
                p_exceso=azar(exceso.groupby(y.mes).sum()))


def medir():
    a=cargar()
    g=a.merge(sensor(a),how="left",on=["sesion","inicio"],validate="m:1")
    g["mes"]=g.sesion//100
    g["veto"]=(g.rango>g.mediana)&(g.flujo==g.lado)&(g.pata!="TESTIMONIO")
    g.to_csv(DIR/"OPS29.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    r=pd.DataFrame([dict(regla=k,**auditar(x)) for k,x in g[g.pata!="TESTIMONIO"].groupby("pata")])
    assert len(r)==7
    r[["holm_delta","holm_exceso"]]=holm(r[["p_delta","p_exceso"]].to_numpy().ravel()).reshape(-1,2)
    r.to_csv(DIR/"FILTROS29.csv",index=False,float_format="%.6f")
    d=calendario()
    b=g[g.original]
    filas=[]
    for sem in [5,77]:
        j=rt.indices(4000,253,len(d),sem)
        for k,x in [("base",b),("filtro",b[~b.veto])]:
            for ret in [0,.5,1]:
                p,l=serie(x,d,ret,0)
                for h in [90,252]:
                    filas.append(dict(nombre=k,retencion=ret,ruedas=h,semilla=sem,
                                **sim(j[:,:h+1],p,l,PLANES["Flex50_40"])))
    pd.DataFrame(filas).to_csv(DIR/"CUENTA29.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    medir()
