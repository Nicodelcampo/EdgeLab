"""Protección de un micro. K68: excluye. M1 sólo DESC."""
import sys
from estabilidad38 import panel,cartera,pd,np,BASE,evaluar
from barras import leer
from edgelab import costos

LIMITES=("250","500","rth")


def eventos(ops):
    hits=[]
    for mercado,g in ops.groupby("mercado"):
        b=leer(mercado,2008)
        l=b.low.to_numpy()
        o=b.open.to_numpy()
        tick=costos.tick_size(g.contrato.iloc[0])
        for r in g.itertuples():
            i=b.index.get_loc(pd.Timestamp(str(r.sesion)+" 15:55"))
            j=b.index.get_loc(pd.Timestamp(str(r.salida)+" "+r.hora_salida))
            assert np.isclose(o[i],r.p) and np.isclose(o[j],r.precio_salida)
            for nombre in LIMITES:
                distancia=r.alto-r.bajo if nombre=="rth" else float(nombre)/r.mult
                stop=r.p-max(1,round(distancia/tick))*tick
                toque=np.flatnonzero(l[i:j]<=stop+1e-9)
                if not len(toque):
                    continue
                k=i+toque[0]
                px=min(stop,o[k])
                hits.append(dict(mercado=mercado,senal=r.sesion,fin=r.fin,limite=nombre,
                                 cuando=b.index[k],stop=stop,ejecucion=px,siguiente=o[k+1],
                                 piso_previo=min(r.p,px,l[i:k].min() if k>i else r.p)))
        del b
    pd.DataFrame(hits).to_csv(BASE/"TOQUES38.csv.gz",index=False,compression={"method":"gzip","mtime":0})


def proteger(b,hit,regla):
    x=b.copy()
    x["regla"]=regla
    x["salida_plan"]=x.salida
    x["stop_activo"]=False
    x["retraso_stop"]=x.neto
    x["ejecutada"]=x.salida.astype(str)+" "+x.hora_salida
    x=x.join(hit,on=["mercado","sesion","fin"],validate="one_to_one")
    marcas=[]
    for i,r in x[x.completo].iterrows():
        previo=r.p
        for h in range(1,r.fin+1):
            fecha=int(r[f"fin{h}"])
            costo=r.costo if h==1 else 0
            toca=pd.notna(r.cuando) and r.cuando<pd.Timestamp(str(fecha)+" 15:55")
            px=r.precio_salida if h==r.fin else r[f"sal{h}"]
            piso=r.piso_am if r.manana else r[f"bajo{h}"]
            if toca:
                px=r.ejecucion
                bruto=(px-r.p)*r.mult
                x.loc[i,["precio_salida","bruto","neto","adverso","retraso_stop","peor","excursion","pb"]]=[
                    px,bruto,bruto-r.costo,bruto-r.estres,(min(px,r.siguiente)-r.p)*r.mult-r.costo,
                    r.piso_previo,(r.piso_previo-r.p)*r.mult-r.costo,1e4*(bruto-r.costo)/(r.p*r.mult)]
                x.at[i,"ejecutada"]=str(r.cuando)
                x.at[i,"stop_activo"]=True
                piso=px
            marcas.append((fecha,(px-previo)*r.mult-costo,(min(piso,previo,px)-previo)*r.mult-costo))
            if toca: break
            previo=px
    z=pd.DataFrame(marcas,columns=["sesion","neto","piso"]).groupby("sesion").sum()
    z["capital"]=z.neto.cumsum()
    pico=z.capital.cummax().clip(lower=0)
    z["dd"]=pico-z.capital
    z["dd_cota"]=pico.shift(fill_value=0)-z.capital.shift(fill_value=0)-z.piso
    assert np.isclose(z.neto.sum(),x.loc[x.completo,"neto"].sum())
    return x,z


def main():
    a,m,_=panel()
    base=cartera(a,"base")
    dos=cartera(a,"dos")
    if "--m1" in sys.argv:
        eventos(pd.concat([base[base.completo],dos[dos.completo]]).drop_duplicates(["mercado","sesion","fin"]))
    hit=pd.read_csv(BASE/"TOQUES38.csv.gz",parse_dates=["cuando"],dtype={"limite":str}).set_index(["mercado","senal","fin"])
    ops=[];curvas=[];filas=[]
    for b,suf in [(base,""),(dos,"_2")]:
        for lim in LIMITES:
            k="stop_"+lim+suf
            x,z=proteger(b,hit[hit.limite==lim],k)
            t=x[x.completo]
            ops.append(x.drop(columns=["tarde","salida","hora_salida"]))
            curvas.append(z.assign(regla=k))
            r=evaluar(x,base,m,z)
            r.pop("demora")
            filas.append(dict(regla=k,toques=t.stop_activo.sum(),huecos=(t.ejecucion<t.stop-1e-8).sum(),
                              retraso_stop=t.retraso_stop.sum(),**r))
    pd.DataFrame(filas).to_csv(BASE/"RESUMEN38D.csv",index=False,float_format="%.6f")
    pd.concat(ops).to_csv(BASE/"OPS38D.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    pd.concat(curvas).to_csv(BASE/"MARCAS38D.csv.gz",compression={"method":"gzip","mtime":0})


if __name__=="__main__":
    main()
