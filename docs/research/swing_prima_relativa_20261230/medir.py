"""Swing sólo DESC. K68: excluye todo horizonte de tres ruedas que toca roll."""
from panel import pd,np,D,INDICES,exigir_desc,costos,MICRO
from edgelab.research.encaje import proyectar_a5

REGLAS=["prima_relativa","sin_prima","sin_minimo","sin_ibs","ibs10"]


def cargar(calendario=False):
    a=pd.read_csv(D/"PANEL_DESC.csv.gz")
    exigir_desc(a.sesion)
    a=a.sort_values(["mercado","pos"])
    g=a.groupby("mercado")
    a["fin"]=3
    a["apertura"]=g.am.shift(-1)
    for h in [3,2,1]:
        a["fin"+str(h)]=g.sesion.shift(-h)
        a["sal"+str(h)]=g.p.shift(-h)
        a["bajo"+str(h)]=g.minimo.shift(-h)
        a.loc[g.ibs.shift(-h)>.5,"fin"]=h
    assert ((g.pos.shift(-3)-a.pos)[a.cabe]==3).all()
    fechas=np.sort(a.loc[a.sesion>=20080101,"sesion"].unique()//100)
    a["completo"]=a.cabe
    if calendario:
        from panel import ruedas,elegible
        z=ruedas()
        for m in INDICES:
            habil=z.desc&z.larga&z.sesion.map(lambda d:elegible(d,m))
            permitido=z.loc[habil.iloc[::-1].rolling(4).sum().eq(4).iloc[::-1],"sesion"]
            idx=a.mercado==m
            a.loc[idx,"cabe"]=a.limpia[idx]&a.sesion[idx].isin(permitido)
    a=a[(a.sesion>=20080101)&a.cabe&a.prima.notna()].copy()
    a["mes"]=a.sesion//100
    a["contrato"]=a.mercado.map(MICRO)
    a["mult"]=a.contrato.map(lambda c:costos.tick_value_usd(c)/costos.tick_size(c))
    a["costo"]=a.contrato.map(costos.friccion_rt_usd)
    a["estres"]=a.contrato.map(lambda c:costos.friccion_rt_usd(c,"adverso"))
    a["otro"]=a.groupby("sesion").d7.transform("sum")>a.d7.astype(int)
    a=a[a.groupby("sesion").mercado.transform("size")>=3].copy()
    a["orden"]=a.mercado.map(dict(zip(INDICES,range(4))))
    for h in [1,2,3]:
        a["r"+str(h)]=((a["sal"+str(h)]-a.p)-a.costo/a.mult)/a.p*10000
    return a,np.unique(fechas)


def elegir(a,k):
    if k=="ibs10":
        ok=a.ibs<.1
    else:
        ok=(a.otro|(k=="sin_minimo"))&((a.ibs<.30)|(k=="sin_ibs"))&((a.prima>0)|(k=="sin_prima"))
    asc=k in ["ibs10","sin_prima"]
    return a[ok].sort_values(["pos","ibs" if asc else "prima","orden"],ascending=[True,asc,True]).drop_duplicates("pos")


def operar(a,k,x=None):
    if x is None: x=elegir(a,k)
    ids=[];libre=-1
    for i,p,h in zip(x.index,x.pos,x.fin):
        if p>libre:
            ids.append(i)
            libre=p+h
    x=x.loc[ids].copy()
    x["regla"]=k
    x["salida"]=np.select([x.fin==h for h in [1,2,3]],[x["fin"+str(h)] for h in [1,2,3]]).astype(int)
    exigir_desc(x.salida)
    x["precio_salida"]=np.select([x.fin==h for h in [1,2,3]],[x["sal"+str(h)] for h in [1,2,3]])
    x["bruto"]=(x.precio_salida-x.p)*x.mult
    x["neto"]=x.bruto-x.costo
    x["adverso"]=x.bruto-x.estres
    x["tarde"]=(x.precio_salida-x.demora)*x.mult-x.costo
    x["peor"]=np.minimum.reduce([np.where(x.fin>=h,x["bajo"+str(h)],np.inf) for h in [1,2,3]])
    x["excursion"]=(np.minimum(x.peor,x.precio_salida)-x.p)*x.mult-x.costo
    x["pb"]=1e4*x.neto/(x.p*x.mult)
    for h in [1,2,3]:
        v=a["r"+str(h)]
        i=x.index[x.fin==h]
        for nm,cols in [("fecha",["mercado","mes"]),("activo",["sesion"])]:
            x.loc[i,"control_"+nm]=v.groupby([a[c] for c in cols]).transform("mean").loc[i]
    return x


def prueba(x):
    a=x.to_numpy()
    if len(a)<2: return 1.
    y=np.random.default_rng(340).choice([-1,1],size=(9999,len(a)))
    return (1+((y*a).sum(1)>=a.sum()-1e-8).sum())/10000


def resumen(x,meses):
    m=x.groupby("mes").pb.sum().reindex(meses,fill_value=0)
    curva=np.r_[0,x.neto.cumsum()]
    sh=np.sqrt(12)*m.mean()/m.std() if m.std()>0 else 0
    return dict(n=len(x),meses=len(meses),ops_mes=len(x)/len(meses),noches=x.fin.mean(),
       bruto=x.bruto.mean(),costo=x.costo.mean(),neto=x.neto.mean(),total=x.neto.sum(),pb=x.pb.mean(),
       sh=sh,positivo=(x.neto>0).mean(),sin5=x.neto.sort_values().iloc[:-5].mean(),
       estres=x.adverso.mean(),demora=x.tarde.mean(),peor=x.excursion.min(),
       caida=(np.maximum.accumulate(curva)-curva).max(),p_neto=prueba(m),
       **{f"extra_{k}":(x.pb-x["control_"+k]).mean() for k in ["fecha","activo"]},
       **{f"p_{k}":prueba((x.pb-x["control_"+k]).groupby(x.mes).sum()) for k in ["fecha","activo"]})


def medir():
    a,meses=cargar()
    series=[];filas=[]
    for k in REGLAS:
        x=operar(a,k)
        series.append(x)
        for nombre,ini,fin in [("total",2008,2027),("temprano",2008,2018),("medio",2018,2022),("reciente",2022,2027)]+[(str(j),j,j+1) for j in range(2008,2027)]:
            m=meses[(meses>=ini*100)&(meses<fin*100)]
            filas.append(dict(regla=k,etapa=nombre,**resumen(x[x.mes.isin(m)],m)))
        print(k,proyectar_a5(len(x),"2008-01","2026-09"))
    pd.concat(series).to_csv(D/"OPS_DESC.csv",index=False,float_format="%.8f")
    pd.DataFrame(filas).to_csv(D/"METRICAS.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    medir()
