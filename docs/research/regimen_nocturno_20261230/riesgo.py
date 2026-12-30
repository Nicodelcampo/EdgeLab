"""Costes y marcas por rueda en carteras con posiciones simultáneas. K68: excluye."""
from transferencia import preparar,operar,pd,np,D,BASE,medir


def limitar(q,tope):
    ids=[]
    ocupado={}
    for i,pos,mercado,h in zip(q.index,q.pos,q.mercado,q.fin):
        ocupado={s:fin for s,fin in ocupado.items() if fin>=pos}
        if mercado not in ocupado and len(ocupado)<tope:
            ids.append(i)
            ocupado[mercado]=pos+h
    return q.loc[ids]


def curva(x,p):
    partes=[]
    for r in x[x.completo].itertuples():
        marca=r.p
        for j in range(1,r.fin+1):
            t=p.loc[(r.mercado,r.pos+j)]
            costo=r.costo if j==1 else 0
            assert t.limpia and np.isfinite(t.minimo)
            partes.append((int(t.sesion),(t.p-marca)*r.mult-costo,
                            (min(t.minimo,marca,t.p)-marca)*r.mult-costo,1))
            marca=t.p
    z=pd.DataFrame(partes,columns=["sesion","neto","piso","abiertas"]).groupby("sesion").sum()
    assert np.isclose(z.neto.sum(),x.loc[x.completo,"neto"].sum())
    z["capital"]=z.neto.cumsum()
    pico=z.capital.cummax().clip(lower=0)
    z["dd"]=pico-z.capital
    z["dd_cota"]=pico.shift(fill_value=0)-z.capital.shift(fill_value=0)-z.piso
    return z


def main():
    a,m=preparar()
    p=pd.read_csv(D/"PANEL_DESC.csv.gz").set_index(["mercado","pos"])
    a["pareja"]=a.d7|a.ibs10
    a["ibs_fuera"]=a.ibs10&a.d7_ok&~a.d7
    series=[];filas=[];ops=[]
    for k in ["d7","pareja","union","ibs_fuera"]:
        for tope in [1,2,4]:
            q=a[a[k]&a.positiva].sort_values(["pos","nq","ibs","orden"],ascending=[True,False,True,True])
            b=limitar(q,tope)
            x=pd.concat([operar(a,k,g) for _,g in b.groupby("mercado")]).sort_values("pos")
            assert len(x)==len(b)
            z=curva(x,p)
            series.append(z.assign(regla=k,tope=tope))
            ops.append(x.assign(tope=tope))
            filas.append(dict(regla=k,tope=tope,dd=z.dd.max(),cota=z.dd_cota.max(),
                              peor_dia=z.neto.min(),varias=(z.abiertas>1).mean(),**medir(x,m)))
    pd.concat(series).to_csv(BASE/"CURVAS.csv",float_format="%.6f")
    pd.concat(ops).to_csv(BASE/"LIMITES_OPS.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    pd.DataFrame(filas).to_csv(BASE/"LIMITES.csv",index=False,float_format="%.5f")


if __name__=="__main__":
    main()
