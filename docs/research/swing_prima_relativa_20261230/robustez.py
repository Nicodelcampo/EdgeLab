"""Pruebas posteriores de componentes en NQ. K68: excluye. Sólo DESC."""
from control import cargar,operar,resumen,pd,np,D


def auditar():
    a,m=cargar(True)
    p=pd.read_csv(D/"PANEL_DESC.csv.gz").query("mercado=='NQ'").sort_values("pos")
    no=(p.am/p.noche-1).where(p.limpia & (p.noche>0))
    q=a[(a.mercado=="NQ")&a.d7].sort_values("pos").copy()
    filas=[];series=[]
    for nombre,ok in [("60",q.prima>0),("todas",q.prima.notna()),("negativa",q.prima<=0),
                      ("40_limpias",q.pos.map(no.dropna().rolling(40).mean().reindex(p.index).ffill().shift().set_axis(p.pos))>0),
                      ("80_limpias",q.pos.map(no.dropna().rolling(80).mean().reindex(p.index).ffill().shift().set_axis(p.pos))>0)]:
        for salida in ["ibs","una","tres"]:
            b=q[ok].copy()
            if salida!="ibs": b["fin"]=1 if salida=="una" else 3
            x=operar(a,nombre+"_"+salida,b)
            series.append(x)
            y=x[x.completo]
            r=resumen(y,m)
            filas.append(dict(regla=nombre,salida=salida,faltan=len(x)-len(y),**{k:v for k,v in r.items() if not k.startswith(("extra","p_"))}))
    pd.DataFrame(filas).to_csv(D/"ROBUSTEZ.csv",index=False,float_format="%.6f")
    pd.concat(series).to_csv(D/"ROBUSTEZ_OPS.csv.gz",index=False,float_format="%.8f",compression={"method":"gzip","mtime":0})


if __name__=="__main__":
    auditar()
