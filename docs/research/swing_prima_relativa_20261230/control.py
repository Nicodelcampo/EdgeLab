"""Diagnóstico posterior, K68: excluye por calendario. Sólo DESC."""
from relevo import cargar,simular,operar,resumen,pd,np,D,REGLAS
from panel import INDICES


def diagnostico():
    a,m=cargar(calendario=True)
    filas=[]
    operaciones=[]
    def guardar(x,k):
        ok=x[x.completo]
        filas.append(dict(nombre=k,faltan=len(x)-len(ok),reciente=ok[ok.mes>=202201].neto.mean(),
                          **resumen(ok,m)))
    for k in REGLAS+["relevo","solo_relevo","fija","sin_noche","sin_venta"]:
        guardar(simular(a,k),k)
    y=simular(a,"sin_ibs")
    for mercado in INDICES:
        for prima in [True,False]:
            for fija in [True,False]:
                b=a.copy()
                if fija: b["fin"]=1
                b["v"]=np.select([b.fin==h for h in [1,2,3]],[b["r"+str(h)] for h in [1,2,3]])
                b["cf"]=b.groupby(["mercado","mes"]).v.transform("mean")
                b["ca"]=b.groupby("sesion").v.transform("mean")
                q=b[(b.mercado==mercado)&b.otro&((b.prima>0)|(not prima))]
                k=mercado+("_prima" if prima else "_libre")+("_fija" if fija else "_ibs")
                x=operar(b,k,q.sort_values("pos"))
                x["control_fecha"]=x.cf
                x["control_activo"]=x.ca
                guardar(x,k)
                operaciones.append(x)
    pd.concat(operaciones).to_csv(D/"INDICES.csv.gz",index=False,float_format="%.8f",compression={"method":"gzip","mtime":0})
    b=a[a.mercado=="NQ"].copy()
    b["v"]=np.select([b.fin==h for h in [1,2,3]],[b["r"+str(h)] for h in [1,2,3]])
    b["cf"]=b.groupby("mes").v.transform("mean")
    t=y[["sesion","pb","completo"]].merge(b[["sesion","v","cf","completo"]],on="sesion")
    t.to_csv(D/"PAREADO.csv",index=False)
    print(len(y),len(t),t.mean())
    pd.DataFrame(filas).to_csv(D/"CONTROL.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    diagnostico()
