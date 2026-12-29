"""Reemplazo del cierre en la combinación ya estudiada con oro, Russell y Dow."""
from aporte14 import preparar,serie,extra_neto,PLANES,rt
from voto15 import base_causal,calendario
from relativo16 import reglas
from presion16 import DIR,exigir_desc,pd,np
from reloj16 import EXCLUIR
from tamano14 import sim


def cargar():
    b=pd.read_csv(DIR/"OPERACIONES.csv.gz")
    u=pd.read_csv(DIR/"OPERACIONES14.csv.gz")
    x=pd.read_csv(DIR/"PRESION16.csv")
    for a in (b,u,x):
        exigir_desc(a.sesion)
    d=calendario()
    b=base_causal(b[~b.sesion.isin(EXCLUIR)])
    trio=preparar(u[u.sesion.isin(d)&~u.sesion.isin(EXCLUIR)],b)["trio"]
    g=x[x.libre]
    combinaciones={"base":{}}
    for k in ["original","compras_filtradas"]:
        h=g[reglas(g)[k]].assign(pata="cierre")
        combinaciones[k]={"cierre":h}
        combinaciones[k+"_trio"]={"cierre":h,"trio":trio}
    return d,b,combinaciones


def analizar(d,b,grupos):
    filas=[]
    for nombre,patas in grupos.items():
        if not patas:
            continue
        g=pd.concat(patas.values())
        assert not g.duplicated(["sesion","contrato"]).any()
        neto=g.groupby("sesion").neto.sum()
        meses=np.unique(d//100)
        r=(g.neto/g.riesgo).groupby(g.sesion//100).sum().reindex(meses,fill_value=0)
        filas.append(dict(grupo=nombre,n=len(g),fechas=len(neto),mes=len(g)/len(meses),rep=14*len(g)/len(meses),
                saldo=neto.sum(),sin5=neto.sort_values()[:-5].sum(),t=r.mean()/r.std()*np.sqrt(len(r)),
                meses_positivos=(r>0).sum(),**g[["bruto","neto","estres","demora"]].mean().to_dict()))
    return pd.DataFrame(filas)


def simular(d,b,grupos):
    filas=[]
    for sem in [5,77]:
        j=rt.indices(4000,253,len(d),sem)[:,:91]
        for ret in [.3,.5]:
            p,l=serie(b,d,ret,0)
            for nombre,patas in grupos.items():
                for factor in ([ret,0] if patas else [0]):
                    a,h=p.copy(),l.copy()
                    for g in patas.values():
                        v,w=serie(extra_neto(g,factor),d,1,0)
                        a+=v
                        h+=w
                    for plan,r in PLANES.items():
                        filas.append(dict(grupo=nombre,sem=sem,ret=ret,extra=factor,plan=plan,**sim(j,a,h,r)))
    return pd.DataFrame(filas)


if __name__=="__main__":
    args=cargar()
    analizar(*args).round(6).to_csv(DIR/"CANASTA16.csv",index=False)
    simular(*args).round(6).to_csv(DIR/"COBROS16.csv",index=False)
