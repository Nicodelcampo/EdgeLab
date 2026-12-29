"""Ajustes posteriores de selección en los días libres del Nasdaq. Un MNQ."""
from aporte14 import base_causal, calendario, rt, PLANES, serie, extra_neto
from tamano14 import sim
from cierre15 import DIR, exigir_desc, pd, np


def seleccionar(g):
    s=g.lado<0
    a=g.unanimidad==1
    t=g.evento
    return {"heredada":t,"ventas":t&s,"alineados":t&a,"selectiva":t&(s|a),
            "dos_de_tres":(t&(s|a))|(s&a)}


def resumen(x,dias,base,reglas=seleccionar):
    b=base.groupby("sesion").neto.sum().reindex(dias,fill_value=0)
    meses=np.unique(dias//100)
    out=[]
    for nombre,m in reglas(x).items():
        g=x[m]
        v=g.set_index("sesion").neto.reindex(dias,fill_value=0)
        r=(g.neto/g.riesgo).groupby(g.sesion//100).sum().reindex(meses,fill_value=0)
        out.append(dict(regla=nombre,n=len(g),mes=len(g)/len(meses),rep=len(g)*14/len(meses),
            **g[["bruto","neto","estres","demora","opuesto"]].mean().to_dict(),
            saldo=g.neto.sum(),sin5=g.neto.sort_values()[:-5].sum(),rho=v.corr(b),rojos=v[b<0].sum(),
            positivos=(r>0).sum(),activos=(r!=0).sum(),t=r.mean()/r.std()*np.sqrt(len(r)),
            desde_oct22=g[g.era=="posterior"].neto.mean(),previo=g[g.era=="intermedia"].neto.mean()))
    return pd.DataFrame(out)


def cuentas(x,dias,base,reglas=seleccionar):
    out=[]
    for sem in [5,77]:
        J=rt.indices(4000,253,len(dias),sem)[:,:91]
        for ret in [.3,.5]:
            p,l=serie(base,dias,ret,0)
            for k,mask in reglas(x).items():
                u=x[mask].assign(pata="cierre")
                for factor in [0,ret]:
                    v,w=serie(extra_neto(u,factor),dias,1,0)
                    for firma,plan in PLANES.items():
                        out.append(dict(regla=k,sem=sem,ret=ret,extra=factor,plan=firma,
                            **sim(J,p+v,l+w,plan)))
    return pd.DataFrame(out)


if __name__=="__main__":
    b=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    x=pd.read_csv(DIR/"CIERRE15.csv")
    exigir_desc(b.sesion)
    exigir_desc(x.sesion)
    x=x[x.libre]
    d=calendario()
    resumen(x,d,b).round(6).to_csv(DIR/"VOTO15.csv",index=False)
    cuentas(x,d,b).round(6).to_csv(DIR/"CUENTAS15.csv",index=False)
