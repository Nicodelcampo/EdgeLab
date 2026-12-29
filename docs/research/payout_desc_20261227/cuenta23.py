"""Simulación exploratoria de una única regla por cuenta. K68: intrasesión."""
from evaluar import pd,DIR,calendario,metricas,serie,rt,PLANES,exigir_desc


def medir():
    a=pd.read_csv(DIR/"OPS23.csv.gz")
    exigir_desc(a.sesion)
    d=calendario()
    x=a[a.anio>=2020].copy()
    assert x.sesion.isin(d).all()
    filas=[]
    for sem in [5,77]:
        J=rt.indices(4000,253,len(d),sem)
        for nombre,g in [("veto",x[~x.veto]),("nq",x),("pareja",x[x.NQ==x.crudo])]:
            for ret in [0,.5,1]:
                p,lo=serie(g.assign(pata=nombre,minimo=g.peor,riesgo=240),d,ret,0)
                for plan in ["Flex50_40","Flex50_50"]:
                    r=metricas(J,p,lo,PLANES[plan])
                    filas.append(dict(regla=nombre,retencion=ret,semilla=sem,plan=plan,**r))
    pd.DataFrame(filas).to_csv(DIR/"CUENTA23.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    medir()
