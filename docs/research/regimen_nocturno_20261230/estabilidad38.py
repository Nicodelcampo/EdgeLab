"""Tanda 38. Sólo DESC. K68: excluye. Todas las reglas usan la misma cantidad de micros."""
from lunes37 import candidatos,limitar,preparar,operar,comparar,curva,medir,pd,np,BASE,D

REGLAS=["base","piso","am_ibs","am_d7","am_ambas","pm_ibs","pm_d7","pm_ambas","dos","rango","rango_piso"]


FILTROS=["doble","inversa","noche","dia","extender"]
SEGUNDA=[f+tope for f in FILTROS for tope in ("","_2")]


def presion(q,k):
    noche=q.am<q.noche
    dia=q.c<q.am
    cond={"doble":noche&dia,"inversa":(q.am>=q.noche)&dia,
          "noche":noche,"dia":dia,"extender":noche&dia}
    return (q.nivel.eq(1)|((k=="extender")&q.nivel.eq(0))) & cond[k]


def panel():
    a,m=preparar()
    p=pd.read_csv(D/"PANEL_DESC.csv.gz").sort_values(["mercado","pos"])
    g=p.groupby("mercado")
    ran=(p.alto-p.bajo).where(p.limpia)
    med=ran.groupby(p.mercado).transform(lambda v:v.dropna().rolling(20).median().reindex(v.index).ffill().shift())
    a["extrema"]=ran.gt(2*med).loc[a.index]
    for h in (1,2,3):
        a[f"retardo{h}"]=g.demora.shift(-h).loc[a.index]
        a[f"c{h}"]=g.c.shift(-h).loc[a.index]
    ext=pd.read_csv(BASE/"PRECIOS38.csv.gz").set_index(["mercado","sesion"])
    a=a.join(ext[["piso_am","am1"]],on=["mercado","sesion"],validate="one_to_one")
    return a,m,p.set_index(["mercado","pos"])


def plan(a,k):
    q=candidatos(a,"principal")
    q["manana"]=q.nivel.eq(2)
    if k.startswith("rango"):
        q=q[~q.extrema].copy()
    if k.endswith("piso"):
        for h in (2,1):
            q.loc[(q.fin>h)&(q[f"c{h}"]<q.bajo),"fin"]=h
    if k in SEGUNDA:
        q["manana"] |= presion(q,k.removesuffix("_2"))
    if k=="dos" or k.endswith("_2"):
        q["fin"]=q.fin.clip(upper=2)
    if "_" in k and k[:2] in ("am","pm"):
        niveles={"ibs":[1],"d7":[0],"ambas":[0,1]}[k.split("_")[1]]
        cambia=q.nivel.isin(niveles)
        q.loc[cambia,"fin"]=1
        if k.startswith("am"):
            q.loc[cambia,"manana"]=True
    q.loc[q.manana,"fin"]=1
    return q


def cartera(a,k):
    q=plan(a,k)
    b=limitar(q,4)
    x=pd.concat([operar(a,k,g) for _,g in b.groupby("mercado")]).sort_values("pos")
    assert len(x)==len(b)
    x["hora_salida"]=np.where(x.manana,"09:30","15:55")
    x.loc[x.manana,"precio_salida"]=x.apertura
    x.loc[x.manana,"peor"]=x.piso_am
    x["bruto"]=(x.precio_salida-x.p)*x.mult
    x["neto"]=x.bruto-x.costo
    x["adverso"]=x.bruto-x.estres
    tarda=np.select([x.fin==h for h in (1,2,3)],[x[f"retardo{h}"] for h in (1,2,3)])
    x["tarde"]=(np.where(x.manana,x.am1,tarda)-x.demora)*x.mult-x.costo
    x["excursion"]=(np.minimum(x.peor,x.precio_salida)-x.p)*x.mult-x.costo
    x["pb"]=1e4*x.neto/(x.p*x.mult)
    assert np.isfinite(x.loc[x.completo,["neto","tarde","excursion"]]).all().all()
    return x.drop(columns=["control","control_fecha","control_activo"])


def marcas(x,p):
    temp=p.copy()
    y=x[x.completo & x.manana]
    idx=pd.MultiIndex.from_arrays([y.mercado,y.pos+1])
    temp.loc[idx,["p","minimo"]]=y[["apertura","piso_am"]].to_numpy()
    return curva(x,temp)


def cambios(x,base,m):
    b=base[base.completo].set_index(["sesion","mercado"])
    t=x[x.completo].set_index(["sesion","mercado"])
    comun=t.index.intersection(b.index)
    dif=t.neto.loc[comun]-b.neto.loc[comun]
    extra=t.neto[~t.index.isin(b.index)]
    falta=b.neto[~b.index.isin(t.index)]
    d=t.neto.groupby(level=0).sum().subtract(b.neto.groupby(level=0).sum(),fill_value=0)
    assert np.isclose(d.sum(),dif.sum()+extra.sum()-falta.sum())
    meses=d.groupby(d.index//100).sum().reindex(m,fill_value=0)
    anios=meses.groupby(meses.index//100).sum()
    lo,hi=np.quantile(np.random.default_rng(38).choice(meses.to_numpy(),(10000,len(m))).mean(axis=1),[.025,.975])
    return dict(delta=d.sum(),salida_comun=dif.sum(),nuevas=len(extra),omitidas=len(falta),rotacion=extra.sum()-falta.sum(),
                sin5_delta=d.sort_values().iloc[:-5].sum(),sin_anio=anios.sum()-anios.max(),
                antes=anios[anios.index<2018].sum(),medio_delta=anios[anios.index.isin(range(2018,2022))].sum(),
                actual=anios[anios.index>=2022].sum(),lo=lo,hi=hi)


def evaluar(x,base,m,z):
    t=x[x.completo]
    mensual=t.groupby("mes").pb.sum().reindex(m,fill_value=0)
    usd=z.neto.groupby(z.index//100).sum().reindex(m,fill_value=0)
    return dict(n=len(t),faltan=len(x)-len(t),ops=len(t)/len(m),fechas=t.sesion.nunique(),
                bruto=t.bruto.sum(),neto=t.neto.sum(),adverso=t.adverso.sum(),demora=t.tarde.sum(),
                dd=z.dd.max(),cota=z.dd_cota.max(),peor=z.neto.min(),cola=z.neto.nsmallest(int(np.ceil(len(z)*.05))).mean(),
                negativos=(usd<0).sum(),sh=np.sqrt(12)*mensual.mean()/mensual.std(),sh_usd=np.sqrt(12)*usd.mean()/usd.std(),
                sin5=t.groupby("sesion").neto.sum().sort_values().iloc[:-5].sum(),**cambios(x,base,m))


def ejecutar(reglas):
    a,m,p=panel()
    ops=[];series=[];filas=[]
    base=cartera(a,"base")
    for k in reglas:
        x=cartera(a,k)
        z=marcas(x,p)
        ops.append(x)
        series.append(z.assign(regla=k))
        filas.append(dict(regla=k,**evaluar(x,base,m,z)))
    return pd.concat(ops),pd.concat(series),pd.DataFrame(filas)


def guardar(datos,sufijo):
    x,z,r=datos
    for prefijo,v in [("OPS",x),("MARCAS",z)]:
        v.to_csv(BASE/f"{prefijo}{sufijo}.csv.gz",index=prefijo=="MARCAS",compression={"method":"gzip","mtime":0})
    r.to_csv(BASE/f"RESUMEN{sufijo}.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    guardar(ejecutar(REGLAS),"38")
    guardar(ejecutar(SEGUNDA),"38B")
