"""Tanda 39. Sólo DESC. K68: se respetan selecciones originales sin alterar contratos."""
from intradia38 import BASE,leer,pd,np,exigir_desc,cambios
from edgelab import costos
from panel import D

PATAS={"ORB_NQ":("NQ","MNQ"),"RUPTURA_PREVIA":("NQ","MNQ"),"YEN_PAGO":("6J","6J")}


def datos():
    a=pd.read_csv(BASE/"OPS38.csv.gz").query("completo and regla=='base'").copy()
    a["precio_entrada"]=a.p
    a["ejecutada"]=a.sesion.astype(str)+" 15:55"
    b=pd.read_csv(BASE/"OPS38F.csv.gz").query("completo and not cancelada and regla=='espera'")
    x=pd.concat([a,b]).query("sesion>=20200101").copy()
    exigir_desc(x.sesion)
    exigir_desc(x.salida)
    series={"base":[],"espera":[]}
    ops=[]
    from capacidad39 import capacidad
    for mercado in ["ES","NQ","YM","RTY","6J"]:
        bars=leer(mercado,2020)
        for k,t in x[x.mercado==mercado].groupby("regla"):
            series[k].append(cambios(bars,t)[0])
        for k,(m,c) in PATAS.items():
            if m!=mercado: continue
            f=BASE.parents[1]/"estrategias"/(k+".csv.gz")
            exigir_desc(pd.read_csv(f,usecols=["sesion"]).sesion)
            q=pd.read_csv(f).query("sesion>=20200101").copy()
            assert q.mercado.eq(m).all()
            q["regla"]=k
            q["mult"]=costos.tick_value_usd(c)/costos.tick_size(c)
            q["bruto"]=np.where(q.lado=="COMPRA",1,-1)*(q.precio_salida-q.precio_entrada)*q.mult
            q["costo"]=costos.friccion_rt_usd(c)+(2 if k=="ORB_NQ" else 0)
            q["neto"]=q.bruto-q.costo
            q["adverso"]=q.neto+costos.friccion_rt_usd(c)-costos.friccion_rt_usd(c,"adverso")
            ops.append(q)
            series[k]=[]
            if k=="RUPTURA_PREVIA":
                aprobadas=[]
                for nombre,u in x.groupby("regla"):
                    v=capacidad(q,u)
                    aprobadas.append(set(v.loc[v.aceptada,"sesion"]))
                assert aprobadas[0]==aprobadas[1]
                series["tope4"]=[]
                ops.append(q[q.sesion.isin(aprobadas[0])].assign(regla="tope4"))
            for r in q.itertuples():
                i,j=pd.Timestamp(r.entra_ny),pd.Timestamp(r.sale_ny)
                v=bars.loc[i:j]
                assert v.index[0]==i and v.index[-1]==j and v.ses.eq(r.sesion).all()
                assert np.isclose(v.open.iloc[0],r.precio_entrada,atol=1e-8,rtol=0)
                if not r.stop: assert np.isclose(v.open.iloc[-1],r.precio_salida,atol=1e-8,rtol=0)
                pr=v.close.to_numpy().copy()
                pr[-1]=r.precio_salida
                pnl=(pr-r.precio_entrada)*r.mult*(1 if r.lado=="COMPRA" else -1)-r.costo
                delta=pd.Series(np.diff(pnl,prepend=0.),index=v.index)
                series[k].append(delta)
                if k=="RUPTURA_PREVIA" and r.sesion in aprobadas[0]:
                    series["tope4"].append(delta)
        del bars
    o=pd.concat(ops)
    o.to_csv(BASE/"PATAS39.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    grid=pd.DataFrame({k:pd.concat(s).groupby(level=0).sum() for k,s in series.items()}).fillna(0).sort_index()
    panel=pd.read_csv(D/"PANEL_DESC.csv.gz")
    dias=np.union1d(panel.loc[panel.sesion>=20200101,"sesion"],o.sesion)
    exigir_desc(dias)
    d=pd.DataFrame(index=dias)
    for k,s in [("base","38"),("espera","38F")]:
        z=pd.read_csv(BASE/f"MARCAS{s}.csv.gz").query("regla==@k and sesion>=20200101").set_index("sesion")
        d[k]=z.neto
    for k,t in o.groupby("regla"): d[k]=t.groupby("sesion").neto.sum()
    d=d.fillna(0)
    for k in d:
        assert np.isclose(d[k].sum(),grid[k].sum()),(k,d[k].sum(),grid[k].sum())
    d.to_csv(BASE/"DIAS39.csv",index_label="sesion")
    alt=pd.concat([x,o]).groupby("regla").adverso.sum()
    return d,grid,alt


def dd(v):
    s=np.r_[0,np.cumsum(v)]
    return (np.maximum.accumulate(s)-s).max()


def evaluar(d,grid,alt):
    filas=[];anual=[]
    rng=np.random.default_rng(39)
    grupos=d.groupby(d.index//100).indices
    for b in ["base","espera"]:
        ref=d[b]
        malos=ref.nsmallest(10).index
        for k in ["sola",*PATAS,"tope4"]:
            extra=d[k] if k!="sola" else ref*0
            y=ref+extra
            m=y.groupby(y.index//100).sum()
            assert len(m)==46
            pnl=grid[b]+(grid[k] if k!="sola" else 0)
            escala=ref.std()/y.std()
            azar=np.zeros(9999)
            if k=="tope4": estado=rng.bit_generator.state
            for mes in np.unique(malos//100):
                g=grupos[mes]
                n=(malos//100==mes).sum()
                idx=np.argsort(rng.random((9999,len(g))),axis=1)[:,:n]
                azar+=extra.iloc[g].to_numpy()[idx].sum(axis=1)
            if k=="tope4": rng.bit_generator.state=estado
            cola=extra.loc[malos].sum()
            anual.append(y.groupby(y.index//10000).sum().rename(b+"_"+k))
            filas.append(dict(base=b,extra=k,neto=y.sum(),aporte=extra.sum(),adverso=alt[b]+(alt[k] if k!="sola" else 0),
                  dd=dd(y),dd_m1=dd(pnl),peor=y.min(),aporte_peor10=cola,p_perm=(1+(azar>=cola-1e-8).sum())/10000,
                  caida10=y.nsmallest(10).sum(),sh_usd=np.sqrt(12)*m.mean()/m.std(),meses_rojos=(m<0).sum(),
                  correlacion=ref.corr(extra) if k!="sola" else np.nan,coinciden=((ref!=0)&(extra!=0)).sum(),
                  sin5=extra.sort_values().iloc[:-5].sum(),escala=escala,igual_riesgo=y.sum()*escala,dd_igual=dd(pnl)*escala))
    pd.DataFrame(filas).to_csv(BASE/"APORTE39.csv",index=False,float_format="%.6f")
    pd.concat(anual,axis=1).to_csv(BASE/"ANUAL39.csv",float_format="%.5f")


if __name__=="__main__":
    evaluar(*datos())
