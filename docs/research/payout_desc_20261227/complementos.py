"""K68: fuera de empalmes. Tres factores, sin sustituir la base. Ver IDEAS_4."""
import numpy as np
import pandas as pd
from evaluar import DIR, calendario, base_causal, exigir_desc, mcal, a5_bloque
from fuentes import leer, preparar, alta, evaluar, elegible, bh_fdr


def apertura(m,dias):
    b=leer(m,2006)
    idx=pd.to_datetime(dias.astype(str))
    def pos(n):
        return b.index.get_indexer(idx+pd.Timedelta(minutes=n))
    i,k,j=pos(180),pos(570),pos(600)
    ok=(k>=0)&(j==k+30)&np.array([elegible(s,m) for s in dias])
    z=pd.DataFrame(index=dias[ok])
    i,k,j=i[ok],k[ok],j[ok]
    o,h,l=[b[t].to_numpy(float) for t in ("open","high","low")]
    z["noche"]=np.where(i>=0,o[k]/o[i]-1,np.nan)
    z["am"]=o[j]/o[k]-1
    a=k[:,None]+np.arange(15)
    H,L=h[a].max(1),l[a].min(1)
    z["arriba"]=h[a+15].max(1)>H
    z["abajo"]=l[a+15].min(1)<L
    z["dentro"]=(o[j]>L)&(o[j]<H)
    z["q"]=alta(z.noche.dropna().abs())
    return z.reindex(dias)


def reglas(m,x,nq,zn):
    lado=x.abajo.astype(float)-x.arriba.astype(float)
    yield "trampa","am",lado.where(lado!=0),x.dentro
    ev=(x.noche.abs()>x.q)&(x.noche*x.am<0)
    yield "inventario","am",-np.sign(x.noche),ev.where(x.q.notna())
    doble=(nq.arriba.eq(True)&nq.abajo.eq(True)).where(nq.am.notna())
    yield "cobertura","am",pd.Series(1 if m=="GC" else -1,index=x.index).where(zn.am>0),doble


def aporte(x,base,dias):
    e=x[x.evento & x.sesion.isin(dias)].set_index("sesion").neto
    juntos=base.index.intersection(e.index)
    g=e.loc[juntos]
    b=base.loc[juntos]
    pierde=g[b<0]
    diaria=e.reindex(dias,fill_value=0).corr(base.reindex(dias,fill_value=0))
    comun=g.corr(b)
    return dict(comunes=len(g),nuevos=len(e)-len(g),rho=diaria,rho_comun=comun,
                dias_rojos=len(pierde),media_rojos=pierde.mean(),suma_rojos=pierde.sum(),
                diversifica=len(g)>=30 and len(pierde)>=15 and abs(diaria)<.25
                and abs(comun)<.25 and pierde.mean()>0)


def main():
    cal=mcal.get_calendar("NYSE").valid_days("2006-01-01","2026-09-30")
    dias=pd.Index([int(d) for d in cal.strftime("%Y%m%d") if a5_bloque(d)=="DESC"],name="sesion")
    op=pd.read_csv(DIR/"OPERACIONES.csv.gz")
    exigir_desc(op.sesion)
    base=base_causal(op).groupby("sesion").neto.sum()
    ventana=calendario()
    nq,zn=[apertura(m,dias) for m in ("NQ","ZN")]
    datos,filas=[],[]
    for m in ("YM","RTY","GC","HG","CL"):
        x=apertura(m,dias)
        pares={(r,k):y for r,k,y in preparar(m,dias)}
        z=pares.pop((None,None))
        for caso in reglas(m,x,nq,zn):
            y,f=evaluar(m,*caso,z,pares)
            f.update(aporte(y,base,ventana))
            datos.append(y)
            filas.append(f)
        print(m,flush=True)
    y=pd.concat(datos,ignore_index=True)
    exigir_desc(y.sesion)
    assert not set(y.contrato)&set(op.contrato)
    y.to_csv(DIR/"COMPLEMENTOS_OPS.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    r=pd.DataFrame(filas).sort_values("t_mes",ascending=False)
    r["q"]=bh_fdr(r.p_bloques.tolist())[1]
    r["pasa"]=r.apta & r.diversifica & (r.q<=.10)
    r.round(6).to_csv(DIR/"COMPLEMENTOS.csv",index=False)
    print(r[["pata","n","neto","reciente","t_mes","comunes","rho_comun","media_rojos","diversifica"]].round(2).to_string(index=False))


if __name__=="__main__":
    main()
