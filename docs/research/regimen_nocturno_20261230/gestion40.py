"""Solo DESC. K68: conserva los contratos y ventanas de las estrategias originales."""
from aporte39 import BASE,leer,pd,np,exigir_desc,cambios,dd
from edgelab.propfirm import cuenta

R="RUPTURA_PREVIA"
O="ORB_NQ"
MODOS=("referencia","con_orb","uno","alternar")


def admitir(nq,otros,lados,modo):
    # El swing no cambia entre 09:31 y 15:55. Reservar también la restauración.
    pico=max(nq+lados.count(1),abs(nq-lados.count(-1)))
    return pico+otros<=4 and (modo!="uno" or pico<=1)


def decidir(x,s,modo):
    inicio=pd.to_datetime(s.ejecutada)
    fin=pd.to_datetime(s.salida.astype(str)+" "+s.hora_salida)
    vivos=[]
    filas=[]
    for r in x.itertuples():
        i=pd.Timestamp(r.entra_ny)
        # Salidas por stop en la misma vela aún no son observables al abrir ésta.
        vivos=[v for v in vivos if v[0]>i or (v[0]==i and v[3])]
        abierta=(inicio<=i)&(fin>i)
        nq=int((abierta & s.mercado.eq("NQ")).sum())
        otros=int(abierta.sum())-nq
        lado=1 if r.lado=="COMPRA" else -1
        lados=[v[1] for v in vivos]
        ok=admitir(nq,otros,lados+[lado],modo)
        if r.regla==O and (modo=="referencia" or (modo=="alternar" and any(v[2]==R for v in vivos))): ok=False
        antes=nq+sum(lados)
        if ok: vivos.append((pd.Timestamp(r.sale_ny),lado,r.regla,r.stop))
        filas.append((r.Index,ok,otros,antes,antes+lado if ok else antes))
    return pd.DataFrame(filas,columns=["id","admitida","otros","antes","despues"]).set_index("id")


def fuentes():
    a=pd.read_csv(BASE/"OPS38.csv.gz").query("completo and regla=='base'").copy()
    a["precio_entrada"]=a.p
    a["ejecutada"]=a.sesion.astype(str)+" 15:55"
    b=pd.read_csv(BASE/"OPS38F.csv.gz").query("completo and not cancelada and regla=='espera'")
    sw=pd.concat([a,b],ignore_index=True).query("sesion>=20200101")
    exigir_desc(sw.sesion)
    exigir_desc(sw.salida)
    x=pd.read_csv(BASE/"PATAS39.csv.gz").query("regla in ['ORB_NQ','RUPTURA_PREVIA']").sort_values(["entra_ny","regla"],ascending=[True,False])
    exigir_desc(x.sesion)
    assert x.entra_ny.str[-5:].min()>="09:31" and x.sale_ny.str[-5:].max()<="15:55"
    return sw,x


def trayecto(b,r):
    i,j=pd.Timestamp(r.entra_ny),pd.Timestamp(r.sale_ny)
    v=b.loc[i:j]
    assert v.index[0]==i and v.index[-1]==j and v.ses.eq(r.sesion).all()
    assert np.isclose(v.open.iloc[0],r.precio_entrada,rtol=0,atol=1e-7)
    if not r.stop:
        assert np.isclose(v.open.iloc[-1],r.precio_salida,rtol=0,atol=1e-7)
    px=v.close.to_numpy().copy()
    px[-1]=r.precio_salida
    serie=(px-r.precio_entrada)*r.mult*(1 if r.lado=="COMPRA" else -1)-r.costo
    return pd.Series(np.diff(serie,prepend=0.),index=v.index)


def tramos(sw,x):
    zonas={};intr={}
    for m,g in sw.groupby("mercado"):
        b=leer(m,2020)
        for k,y in g.groupby("regla"):
            zonas.setdefault(k,[]).append(cambios(b,y)[0])
        if m=="NQ":
            for r in x.itertuples():
                intr[r.Index]=trayecto(b,r)
        del b
    return zonas,intr


def diaria(pnl,dias):
    reloj=pnl.index.tz_localize("America/New_York").tz_convert("Europe/Prague")
    dia=reloj.strftime("%Y%m%d").astype(int)
    g=pnl.groupby(dia)
    z=pd.DataFrame({"neto":g.sum(),"piso":g.cumsum().groupby(dia).min().clip(upper=0)})
    return z.reindex(dias.union(z.index),fill_value=0).sort_index()


def retiros(z):
    filas=[]
    for nombre in ["FTMO_DOS_PASOS","FTMO_SWING_PAISES"]:
        plan=cuenta.planes()[nombre]
        for h in [90,252]:
            u=cuenta.correr(z.neto/plan["saldo"],z.piso/plan["saldo"],plan,caminos=10000,dias=h,bloque=10,costo_plano=20/plan["saldo"],seed=40)
            ok=u[:,5]>0
            filas.append(dict(plan=nombre,h=h,fondeada=(u[:,3]>0).mean(),retiro=ok.mean(),positivo=(ok&(u[:,1]>0)).mean(),
                 primera=(ok&(u[:,6]==1)).mean(),caja=u[:,1].mean(),mediana=np.median(u[:,1]),evals=u[:,2].mean()))
    return filas


def procesar():
    sw,x=fuentes()
    dias=pd.read_csv(BASE/"DIAS39.csv",index_col=0).index
    zonas,intr=tramos(sw,x)
    filas=[];logs=[];series=[];prop=[]
    for base,s in sw.groupby("regla"):
        for modo in MODOS:
            log=x.join(decidir(x,s,modo))
            logs.append(log.assign(base=base,modo=modo))
            y=log[log.admitida]
            pnl=pd.concat(zonas[base]+[intr[i] for i in y.index]).groupby(level=0).sum().sort_index()
            assert np.isclose(pnl.sum(),s.neto.sum()+y.neto.sum())
            z=diaria(pnl,dias)
            if modo=="referencia": ref=z.neto
            assert z.index.equals(ref.index)
            v=z.neto-ref
            peor=ref.nsmallest(10).index
            rng=np.random.default_rng(40)
            azar=np.zeros(9999)
            for mes in np.unique(peor//100):
                a=v[v.index//100==mes].to_numpy()
                ids=rng.random((9999,len(a))).argsort(axis=1)[:,:sum(peor//100==mes)]
                azar+=a[ids].sum(axis=1)
            m=z.neto.groupby(z.index//100).sum()
            filas.append(dict(base=base,modo=modo,rupturas=y.regla.eq(R).sum(),orb=y.regla.eq(O).sum(),
                neto=pnl.sum(),dd_m1=dd(pnl),dd=dd(z.neto),peor=z.neto.min(),rojos=(m<0).sum(),
                sharpe=np.sqrt(12)*m.mean()/m.std(),delta=v.sum(),sin5=v.sort_values().iloc[:-5].sum(),
                malas=v.loc[peor].sum(),p=(1+(azar>=v.loc[peor].sum()-1e-7).sum())/10000))
            senales=pd.concat([s.assign(inicio=pd.to_datetime(s.ejecutada)),y.assign(inicio=pd.to_datetime(y.entra_ny))])
            penal=senales.neto-senales.adverso+.5*senales.groupby("regla").bruto.transform("mean").clip(lower=0)
            ajuste=penal.groupby(senales.inicio).sum()
            assert ajuste.index.isin(pnl.index).all()
            for caso,serie in [("historico",z),("estres",diaria(pnl.subtract(ajuste,fill_value=0),dias))]:
                series.append(serie.assign(base=base,modo=modo,caso=caso))
                prop.extend(dict(base=base,modo=modo,caso=caso,**r) for r in retiros(serie))
    for nombre,f in [("CARTERAS",filas),("RETIROS",prop)]:
        pd.DataFrame(f).to_csv(BASE/(nombre+"40.csv"),index=False,float_format="%.6f")
    pd.concat(series).to_csv(BASE/"DIAS40.csv.gz",index_label="praga",compression={"method":"gzip","mtime":0})
    pd.concat(logs).to_csv(BASE/"ADMISION40.csv.gz",index=False,compression={"method":"gzip","mtime":0})


if __name__=="__main__": procesar()
