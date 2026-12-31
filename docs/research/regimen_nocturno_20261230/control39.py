"""Diagnóstico posterior. Solape en NQ y coste de stops, sólo DESC."""
from aporte39 import BASE,pd,np,leer,dd
from panel import exigir_desc


def main():
    x=pd.read_csv(BASE/"PATAS39.csv.gz").query("mercado=='NQ' and regla!='tope4'").copy()
    exigir_desc(x.sesion)
    bars=leer("NQ",2020)
    x["peor"]=x.adverso-1.0
    x["toque"]=True
    for i,r in x[x.stop].iterrows():
        b=bars.loc[pd.Timestamp(r.sale_ny)]
        largo=r.lado=="COMPRA"
        x.at[i,"toque"]=b.low<=r.precio_salida+1e-6 if largo else b.high>=r.precio_salida-1e-6
        redondeo=(np.floor if largo else np.ceil)(r.precio_salida*4)/4
        px=redondeo if r.sale_ny==r.entra_ny else (min if largo else max)(b.open,redondeo)
        x.at[i,"peor"]-=abs(px-r.precio_salida)*r.mult
    d=pd.read_csv(BASE/"DIAS39.csv",index_col=0)
    filas=[]
    for k,s in [("base","38"),("espera","38F")]:
        a=pd.read_csv(BASE/f"OPS{s}.csv.gz").query("regla==@k and completo and mercado=='NQ' and sesion>=20200101")
        inicio=pd.to_datetime(a.ejecutada) if k=="espera" else pd.to_datetime(a.sesion.astype(str)+" 15:55")
        fin=pd.to_datetime(a.salida.astype(str)+" "+a.hora_salida)
        for regla,g in x.groupby("regla"):
            g=g.copy()
            g["solape"]=[((inicio<=pd.Timestamp(t))&(fin>pd.Timestamp(t))).any() for t in g.entra_ny]
            op=g[g.solape & g.lado.eq("VENTA")]
            sin=g[~g.solape].groupby("sesion").peor.sum().reindex(d.index,fill_value=0)
            filas.append(dict(base=k,regla=regla,n=len(g),sin_toque=(~g.toque).sum(),mismo_minuto=(g.sale_ny==g.entra_ny).sum(),
                estres=g.peor.sum(),opuestas=len(op),aporte_opuestas=op.neto.sum(),omitidas=g.solape.sum(),
                estres_sin_solape=sin.sum(),dd_sin_solape=dd(d[k]+sin),peor10_sin_solape=sin.loc[d[k].nsmallest(10).index].sum()))
    pd.DataFrame(filas).to_csv(BASE/"CONTROL39.csv",index=False,float_format="%.5f")


if __name__=="__main__":
    main()
