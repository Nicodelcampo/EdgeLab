"""Relevo nocturno. K68: excluye. Sólo DESC."""
from medir import cargar,operar,elegir,resumen,pd,np,D,REGLAS


def seleccionar(a,k):
    if k in REGLAS:
        return elegir(a,k).assign(fuente=k)
    base=elegir(a,"sin_ibs").assign(fuente="minimo")
    ok=(a.prima>0)&((a.am>a.noche)|(k=="sin_noche"))&((a.c<a.am)|(k=="sin_venta"))
    otra=a[ok].sort_values(["pos","prima","orden"],ascending=[True,False,True]).drop_duplicates("pos").assign(fuente="relevo")
    if k=="solo_relevo": return otra
    return pd.concat([base,otra]).drop_duplicates("pos").sort_values("pos")


def simular(a,k):
    a=a.copy()
    if k=="fija": a["fin"]=1
    v=np.select([a.fin==h for h in [1,2,3]],[a["r"+str(h)] for h in [1,2,3]])
    a["v"]=v
    x=operar(a,k,seleccionar(a,k))
    x["manana"]=(x.apertura-x.p)*x.mult-x.costo
    for nm,cols in [("fecha",["mercado","mes"]),("activo",["sesion"])]:
        x["control_"+nm]=a.groupby(cols).v.transform("mean").loc[x.index]
    return x


if __name__=="__main__":
    a,meses=cargar()
    todo=[];filas=[]
    for k in REGLAS+["relevo","solo_relevo","fija","sin_noche","sin_venta"]:
        x=simular(a,k)
        todo.append(x)
        for nombre,ini,fin in [("total",2008,2027),("temprano",2008,2018),("medio",2018,2022),("reciente",2022,2027)]:
            m=meses[(meses>=ini*100)&(meses<fin*100)]
            z=x[x.mes.isin(m)]
            filas.append(dict(regla=k,etapa=nombre,manana=z.manana.mean(),**resumen(z,m)))
    pd.concat(todo).to_csv(D/"RELEVO_OPS.csv.gz",index=False,float_format="%.8f",compression={"method":"gzip","mtime":0})
    pd.DataFrame(filas).to_csv(D/"RELEVO.csv",index=False,float_format="%.6f")
