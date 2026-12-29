"""Medir sólo si los dos cortes de calendario son aptos. K68 en cierre7."""
import numpy as np
import pandas as pd
from cierre7 import DIR, INICIO, MICRO, senales, puerta, costos, salida, stats, regla_fija, a5_bloque


def permutar(y):
    rng=np.random.default_rng(170)
    tot=np.zeros(10000)
    for _,g in y.groupby(y.sesion//10000):
        n=int(g.lado.eq(1).sum())
        dif=(g.largo-g.corto).to_numpy()
        tot+=g.corto.sum()
        if n:
            idx=np.argpartition(rng.random((len(tot),len(g))),n-1,axis=1)[:,:n]
            tot+=dif[idx].sum(axis=1)
    return tot.mean()/len(y),(1+(tot>=y.neto.sum()-1e-6).sum())/10001


def medir():
    prev=pd.read_csv(DIR/"CONTEO7.csv")
    filas,ops=[],[]
    for m,ini in INICIO.items():
        x,b,i,j=senales(m)
        tabla=puerta(m,x,b,i,j)
        pd.testing.assert_frame_equal(tabla,prev[prev.mercado==m].reset_index(drop=True))
        c=MICRO[m]
        tick,valor=costos.tick_size(c),costos.tick_value_usd(c)
        fee,adv=[costos.friccion_rt_usd(c,k) for k in ("base","adverso")]
        r=int((240-fee)/valor)
        o,h,l=[b[k].to_numpy(float) for k in ("open","high","low")]
        meses=np.array([int(t.strftime("%Y%m")) for t in pd.date_range(str(ini),"2026-09-01",freq="MS")
                        if a5_bloque(t.strftime("%Y%m15"))=="DESC"])
        for nom,g in tabla.groupby("regla"):
            if not g.estado.eq("ENCAJA").all():
                continue
            registros=[]
            for k in x.index[x.ejecutable & x[nom].isin([-1,1])]:
                lado=int(x.at[k,nom])
                a,t=i[k],j[k]
                z={s:salida(o[a:t+1],h[a:t+1],l[a:t+1],s,r,tick,valor) for s in (-1,1)}
                bruto,peor,fin=z[lado]
                registros.append(dict(sesion=x.at[k,"sesion"],previa=x.at[k,"previa"],pata=m+"_"+nom,
                    contrato=c,lado=lado,bruto=bruto,neto=bruto-fee,estres=bruto-adv,minimo=peor-fee,
                    riesgo=r*valor+fee,inicio=930,fin=930+fin,largo=z[1][0]-fee,corto=z[-1][0]-fee))
            y=pd.DataFrame(registros)
            assert len(y)==g.iloc[0].n and len(meses)==g.iloc[0].meses_desc
            ops.append(y)
            u=regla_fija.mensual(y.assign(fecha=y.sesion,R=y.neto/y.riesgo),meses)
            control,pctl=permutar(y)
            aa,bb=y[y.sesion<20200101],y[y.sesion>=20200101]
            filas.append(dict(pata=m+"_"+nom,n=len(y),ops_mes=len(y)/len(meses),bruto=y.bruto.mean(),
                costo=fee,neto=y.neto.mean(),adverso=y.estres.mean(),control=control,p_control=pctl,
                R_mes=u.mean(),t_mes=u.mean()/u.std(ddof=1)*np.sqrt(len(u)),positivos=(u>0).mean(),
                p=stats.bootstrap_p_mensual(u),antes=aa.neto.mean(),desde2020=bb.neto.mean(),
                muestra=min(len(aa),len(bb))>=15))
    if filas:
        f=pd.DataFrame(filas)
        f["q"]=stats.bh_fdr(f.p.tolist()+[1.]*(12-len(f)))[1][:len(f)]
        f["apta"]=f.muestra & (f.q<=.1)&(f.p_control<=.1)&(f.bruto>=2*f.costo)&(f.adverso>0)&(f.antes>0)&(f.desde2020>0)
        f.round(6).to_csv(DIR/"MEDICION7.csv",index=False)
        pd.concat(ops).to_csv(DIR/"OPS7.csv.gz",index=False,compression={"method":"gzip","mtime":0})


if __name__=="__main__":
    medir()
