"""Patas para la referencia 40, sólo DESC. K68: excluye según las fichas originales."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/"regimen_nocturno_20261230"))
from gestion40 import retiros,BASE,fuentes,tramos,decidir,diaria,dd,leer,trayecto,exigir_desc,pd,np
from edgelab import costos

PATAS={"ORO_MADRUGADA":("GC","MGC"),"ENERGIA_AL_REVES":("CL","MCL"),
       "SIGUE_FED":("GC","MGC"),"BCE_SIGUE":("6E","6E")}


def extras():
    partes=[]
    for k,(m,c) in PATAS.items():
        ruta=D.parents[1]/"estrategias"/(k+".csv.gz")
        exigir_desc(pd.read_csv(ruta,usecols=["sesion"]).sesion)
        a=pd.read_csv(ruta).query("mercado==@m and sesion>=20200101").copy()
        a["regla"]=k
        a["mult"]=costos.tick_value_usd(c)/costos.tick_size(c)
        a["bruto"]=np.where(a.lado.eq("COMPRA"),1,-1)*(a.precio_salida-a.precio_entrada)*a.mult
        a["costo"]=costos.friccion_rt_usd(c)
        a["neto"]=a.bruto-a.costo
        a["adverso"]=a.bruto-costos.friccion_rt_usd(c,"adverso")
        partes.append(a)
    return pd.concat(partes,ignore_index=True).sort_values(["entra_ny","regla"])


def admitir(q,s):
    # Reservar desde la señal las órdenes swing que podrían llenarse hasta las 09:30.
    ini=pd.to_datetime(s.sesion.astype(str)+" 15:55")
    fin=pd.to_datetime(s.salida.astype(str)+" "+s.hora_salida)
    libre=pd.Timestamp.min
    ids=[]
    for r in q.itertuples():
        t=pd.Timestamp(r.entra_ny)
        if t<libre or ((ini<=t)&(t<fin)).sum()>2:
            continue
        ids.append(r.Index)
        libre=pd.Timestamp(r.sale_ny)+pd.Timedelta(minutes=int(r.stop))
    return q.loc[ids]


def exposicion(s,x,a):
    # Contar exposición neta por mercado. La pata corta NQ puede neutralizar al swing.
    cambios=[]
    for g,i,j,signo in [
        (s,s.ejecutada,s.salida.astype(str)+" "+s.hora_salida,np.ones(len(s))),
        (x,x.entra_ny,x.sale_ny,np.where(x.lado=="COMPRA",1,-1)),
        (a,a.entra_ny,a.sale_ny,np.where(a.lado=="COMPRA",1,-1))]:
        for reloj,lado in [(i,signo),(j,-signo)]:
            cambios.append(pd.DataFrame(dict(t=pd.to_datetime(reloj).to_numpy(),m=g.mercado.to_numpy(),q=lado)))
    posiciones=pd.concat(cambios).groupby(["t","m"]).q.sum().unstack(fill_value=0).sort_index().cumsum()
    return posiciones.abs().sum(axis=1)


def pico(s,x,a):
    return exposicion(s,x,a).max()


def cuenta_oro(s,x,a,pnl,ref):
    todos=pd.concat([s.assign(inicio=pd.to_datetime(s.ejecutada)),x.assign(inicio=pd.to_datetime(x.entra_ny)),
                     a.assign(inicio=pd.to_datetime(a.entra_ny))])
    c=todos.neto-todos.adverso+.5*todos.groupby("regla").bruto.transform("mean").clip(lower=0)
    ajuste=c.groupby(todos.inicio).sum()
    filas=[]
    for caso,v in [("historico",pnl),("estres",pnl.subtract(ajuste,fill_value=0))]:
        z=diaria(v,ref.index)
        assert z.index.equals(ref.index)
        if caso=="historico":
            z.assign(referencia=ref,oro=z.neto-ref).to_csv(D/"DIAS41.csv",index_label="praga")
        filas.extend(dict(caso=caso,**r) for r in retiros(z))
    pd.DataFrame(filas).to_csv(D/"RETIROS41.csv",index=False,float_format="%.6f")


def main():
    s,x=fuentes()
    s=s[s.regla=="espera"]
    x=x[x.regla=="RUPTURA_PREVIA"]
    x=x[decidir(x,s,"referencia").admitida]
    zonas,intr=tramos(s,x)
    base=pd.concat(zonas["espera"]+list(intr.values())).groupby(level=0).sum().sort_index()
    ref=pd.read_csv(BASE/"DIAS40.csv.gz").query("base=='espera' and modo=='referencia' and caso=='historico'").set_index("praga").neto
    assert np.allclose(diaria(base,ref.index).neto,ref,atol=.00001)
    q=extras()
    marcas={}
    for m,g in q.groupby("mercado"):
        b=leer(m,2020)
        for r in g.itertuples():
            marcas[r.Index]=trayecto(b,r)
        del b
    filas=[];ops=[]
    for regla in [*PATAS,"micros","todas"]:
        incluidas=q if regla=="todas" else q[q.mercado!="6E"] if regla=="micros" else q[q.regla==regla]
        a=admitir(incluidas,s)
        ops.append(a.assign(cartera=regla))
        inc=pd.concat([marcas[i] for i in a.index]).groupby(level=0).sum().sort_index()
        assert np.isclose(inc.sum(),a.neto.sum())
        delta=diaria(inc,ref.index).neto
        ref2=ref.reindex(delta.index,fill_value=0)
        total=ref2+delta
        maximo=pico(s,x,a)
        assert maximo<=4, (regla,maximo)
        if regla=="ORO_MADRUGADA":
            cuenta_oro(s,x,a,base.add(inc,fill_value=0).sort_index(),ref)
        meses=delta.index//100
        mensuales=total.groupby(meses).sum()
        filas.append(dict(pata=regla,n=len(a),descartadas=len(incluidas)-len(a),aporte=delta.sum(),
             adverso=a.adverso.sum(),sin5=delta.sum()-delta.nlargest(5).sum(),hasta22=delta[delta.index<20230101].sum(),
             desde23=delta[delta.index>=20230101].sum(),corr=delta.corr(ref2),corr_mes=delta.groupby(meses).sum().corr(ref2.groupby(meses).sum()),
             peores10=delta.loc[ref2.nsmallest(10).index].sum(),neto=total.sum(),dd=dd(total),
             dd_m1=dd(base.add(inc,fill_value=0).sort_index()),rojos=(total.groupby(meses).sum()<0).sum(),
             pico=maximo,sharpe=mensuales.mean()/mensuales.std()*np.sqrt(12)))
    pd.concat(ops).to_csv(D/"OPERACIONES41.csv.gz",index=False,compression=dict(method='gzip',mtime=0))
    print(pd.DataFrame(filas).round(3).to_string(index=False))
    pd.DataFrame(filas).to_csv(D/"APORTE41.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    main()
