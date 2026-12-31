"""Admisión conjunta en DESC. K68: conserva la selección de contratos de cada ficha."""
from patas41 import D,BASE,fuentes,tramos,decidir,diaria,dd,leer,trayecto,extras,admitir,exposicion,retiros,pd,np


def guardar(filas,nombre):
    pd.DataFrame(filas).to_csv(D/(nombre+'42.csv'),index=False,float_format='%.8f')


def admision(s,x,a,modo):
    oro=a.copy()
    oro["ejecutada"]=pd.to_datetime(oro.entra_ny)
    fin=pd.to_datetime(oro.sale_ny)+pd.to_timedelta(oro.stop.astype(int),unit="min")
    oro["salida"]=fin.dt.strftime("%Y%m%d").astype(int)
    oro["hora_salida"]=fin.dt.strftime("%H:%M")
    ocupadas=pd.concat([s,oro],ignore_index=True)
    return decidir(x,ocupadas,modo)


def anticipar(q,b):
    a=q.copy()
    for r in q.itertuples():
        corte=pd.Timestamp(str(r.sesion)+" 15:54")
        if pd.Timestamp(r.sale_ny)<corte:
            continue
        assert pd.Timestamp(r.entra_ny)<corte and b.at[corte,"ses"]==r.sesion
        px=b.at[corte,"open"]
        bruto=(px-r.precio_entrada)*r.mult*(1 if r.lado=="COMPRA" else -1)
        a.loc[r.Index,["precio_salida","sale_ny","stop","bruto","neto","adverso"]]=[
            px,corte.strftime("%Y-%m-%d %H:%M"),False,bruto,bruto-r.costo,r.adverso+(bruto-r.bruto)]
    return a


def main():
    sw,x=fuentes()
    zonas,intra=tramos(sw,x)
    q=extras().query("regla=='ORO_MADRUGADA'")
    b=leer("GC",2020)
    recorte=anticipar(q,b)
    marcas={(k,r.Index):trayecto(b,r) for k,g in [("original",q),("1554",recorte)] for r in g.itertuples()}
    excesos=[]
    original=pd.read_csv(BASE/"DIAS40.csv.gz").query("caso=='historico'").set_index("praga")
    resumen=[];sim=[];diarios=[];logs=[]
    for base,s in sw.groupby("regla"):
        gold=admitir(q,s)
        for modo in ("referencia","con_orb"):
            anterior=original.query("base==@base and modo==@modo").neto
            for oro in ("sin","original","1554"):
                universo=recorte if oro=="1554" else q
                a=universo.loc[gold.index] if oro!="sin" else gold.iloc[:0]
                ids=dict(base=base,modo=modo,oro=oro)
                j=admision(s,x,a,modo)
                y=x.loc[j.admitida]
                log=pd.concat([x.assign(aceptada=j.admitida),universo.assign(aceptada=universo.index.isin(a.index))])
                logs.append(log.drop(columns=["R_bruto"],errors="ignore").assign(**ids))
                exp=exposicion(s,y,a)
                maximo=exp.max()
                if maximo>4:
                    excesos.extend(dict(**ids,hora_ny=t,netos=v) for t,v in exp[exp>4].items())
                    resumen.append(dict(**ids,maximo=maximo,estado="excede_tope"))
                    continue
                pnl=pd.concat(zonas[base]+[intra[i] for i in y.index]+[marcas[oro,i] for i in a.index]).groupby(level=0).sum().sort_index()
                t=pd.concat([s.assign(inicio=pd.to_datetime(s.ejecutada)),y.assign(inicio=pd.to_datetime(y.entra_ny)),
                             a.assign(inicio=pd.to_datetime(a.entra_ny))],ignore_index=True)
                assert np.isclose(pnl.sum(),t.neto.sum())
                z=diaria(pnl,anterior.index)
                assert z.index.equals(anterior.index)
                if oro=="sin":
                    assert np.allclose(z.neto,anterior,atol=1e-5)
                    ref=z.neto
                delta=z.neto-ref
                mes=z.index//100
                m=z.neto.groupby(mes).sum()
                v=delta.groupby(mes).sum()
                l,h=np.quantile(np.random.default_rng(42).choice(v.to_numpy(),size=(10000,len(v))).mean(axis=1),[.025,.975])
                resumen.append(dict(**ids,estado="medida",rupturas=y.regla.eq("RUPTURA_PREVIA").sum(),orb=y.regla.eq("ORB_NQ").sum(),
                    n_oro=len(a),maximo=maximo,neto=pnl.sum(),dd_m1=dd(pnl),dd_cierre=dd(z.neto),rojos=(m<0).sum(),
                    sharpe=np.sqrt(12)*m.mean()/m.std(),aporte=delta.sum(),sin5=delta.sum()-delta.nlargest(5).sum(),
                    hasta22=delta[mes<202301].sum(),desde23=delta[mes>=202301].sum(),
                    peores10=delta.loc[ref.nsmallest(10).index].sum(),mensual=v.mean(),p025=l,p975=h))
                penal=t.neto-t.adverso+.5*t.groupby("regla").bruto.transform("mean").clip(lower=0)
                ajuste=penal.groupby(t.inicio).sum()
                assert ajuste.index.isin(pnl.index).all()
                for caso,u in [('historico',z),('estres',diaria(pnl.subtract(ajuste,fill_value=0),ref.index))]:
                    diarios.append(u.assign(**ids,caso=caso))
                    sim.extend(dict(**ids,caso=caso,**fila) for fila in retiros(u))
    guardar(excesos,'EXCESOS')
    guardar(resumen,'CONJUNTO')
    guardar(sim,'RETIROS')
    for archivo,v,ind in [('DIAS',diarios,True),('ADMISION',logs,False)]:
        pd.concat(v).to_csv(D/(archivo+'42.csv.gz'),index=ind,index_label='praga' if ind else None,compression=dict(method='gzip',mtime=0))


if __name__=='__main__':
    main()
