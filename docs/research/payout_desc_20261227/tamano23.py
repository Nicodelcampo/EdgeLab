"""Sensibilidad posterior en DESC. K68: intrasesión. Sin elegir tamaño."""
from evaluar import DIR,pd,rt,serie,PLANES,calendario,exigir_desc
from tamano14 import sim


def medir():
    a=pd.read_csv(DIR/"OPS23.csv.gz")
    exigir_desc(a.sesion)
    d=calendario()
    x=a[(a.anio>=2020)&~a.veto].copy()
    filas=[]
    for sem in [5,77]:
        J=rt.indices(4000,253,len(d),sem)
        for ret in [0,.5,1]:
            p,lo=serie(x.assign(pata="veto",minimo=x.peor,riesgo=240),d,ret,0)
            for n in [1,2,3,4]:
                for h in [90,252]:
                    r=sim(J[:,:h+1],n*p,n*lo,PLANES["Flex50_40"])
                    filas.append(dict(semilla=sem,retencion=ret,micros=n,ruedas=h,**r))
    pd.DataFrame(filas).to_csv(DIR/"TAMANO23.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    medir()
