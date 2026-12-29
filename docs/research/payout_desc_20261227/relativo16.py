"""Seguimiento posterior de fuerza relativa y variantes de cartera."""
from presion16 import DIR,pd,np,exigir_desc,leer
from reloj16 import EXCLUIR
from voto15 import resumen,cuentas,base_causal,calendario
from medir16 import resumen as estadisticas


def reglas(g):
    t=g.evento
    s=g.lado<0
    r=g.relativo==1
    v=g.acelera==1
    asim=t&((s&v)|(~s&r))
    return {"original":t,"fuerza":t&r,"compras_filtradas":t&(s|r),
            "asimetrica":asim,"extendida":asim|(s&v&r)}


def trasladar(x):
    a=pd.read_csv(DIR/"OPERACIONES14.csv.gz").query("regla=='cierre'").copy()
    exigir_desc(a.sesion)
    a=a[~a.sesion.isin(EXCLUIR)].copy()
    from evaluar import costos
    a["neto_pb"]=a.neto/a.precio*1e4/a.contrato.map(lambda c:costos.tick_value_usd(c)/costos.tick_size(c))
    mov={}
    d=pd.to_datetime(a.sesion.astype(str))
    for m in ["ES","NQ","YM","RTY"]:
        b=leer(m,2012)
        mov[m]=b.open.reindex(d+pd.Timedelta(minutes=900)).to_numpy()/b.open.reindex(d+pd.Timedelta(minutes=570)).to_numpy()-1
    a["propio"]=np.select([a.mercado.eq(m) for m in mov],list(mov.values()),default=np.nan)
    a["otro"]=np.where(a.mercado.eq("ES"),mov["NQ"],mov["ES"])
    a=a.dropna(subset=["propio","otro"])
    a["rel"]=(a.propio-a.otro)*a.lado>0
    a["era"]=np.select([a.sesion<20200101,a.sesion<20221003],["previa","intermedia"],default="posterior")
    a=a[a.alto|a.curva]
    filas=[]
    for epoca,g in [("reciente",a[a.sesion>=20200101]),*a.groupby("era")]:
        for (m,l,r),h in g.groupby(["mercado","lado","rel"]):
            filas.append(dict(era=epoca,mercado=m,lado=l,fuerza=r,**estadisticas(h)))
    for (k,r),h in x[x.evento&x.libre].groupby(["lado","relativo"]):
        filas.append(dict(era="libre",mercado="NQ",lado=k,fuerza=bool(r),**estadisticas(h)))
    return pd.DataFrame(filas)


if __name__=="__main__":
    b=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    x=pd.read_csv(DIR/"PRESION16.csv")
    exigir_desc(b.sesion)
    b=b[~b.sesion.isin(EXCLUIR)]
    exigir_desc(x.sesion)
    trasladar(x).round(6).to_csv(DIR/"TRASLADO16.csv",index=False)
    g=x[x.libre]
    d=calendario()
    resumen(g,d,b,reglas).round(6).to_csv(DIR/"VOTO16.csv",index=False)
    cuentas(g,d,b,reglas).round(6).to_csv(DIR/"CUENTAS16.csv",index=False)
