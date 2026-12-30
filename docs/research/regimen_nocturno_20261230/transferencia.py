"""Tanda 35, sólo DESC. K68: excluye por calendario."""
import sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent/"swing_prima_relativa_20261230"))
from medir import cargar,operar,pd,np,D,INDICES,prueba


def preparar():
    a,m=cargar(True)
    p=pd.read_csv(D/"PANEL_DESC.csv.gz").sort_values(["mercado","pos"])
    g=p.groupby("mercado")
    baja=(p.c<g.c.shift())&p.limpia&g.limpia.shift().eq(True)&(p.pos-g.pos.shift()==1)
    dia=pd.to_datetime(p.sesion.astype(str))
    p["lunes"]=baja&dia.dt.day_of_week.eq(0)&dia.groupby(p.mercado).diff().dt.days.eq(3)&(p.ibs<.5)
    p["dos"]=baja&baja.groupby(p.mercado).shift().eq(True)
    a[["lunes","dos"]]=p.loc[a.index,["lunes","dos"]]
    a["ibs10"]=a.ibs<.1
    a["nq"]=a.d7&(a.mercado=="NQ")
    a["union"]=a.d7|a.lunes|a.dos|a.ibs10
    a["fuera"]=a.union&~a.d7&a.d7_ok
    a["positiva"]=a.prima>0
    a["valor"]=np.select([a.fin==h for h in (1,2,3)],[a[f"r{h}"] for h in (1,2,3)])
    a["control"]=a.valor.where(a.completo).groupby([a.mercado,a.mes,a.positiva]).transform("mean")
    return a,m


def corrida(a,k,reg,modo):
    filtro={"pos":a.positiva,"neg":~a.positiva,"todo":a.prima.notna()}[reg]
    q=a[a[k]&filtro].sort_values(["pos","nq","ibs","orden"],ascending=[True,False,True,True])
    if modo=="una":
        x=operar(a,k,q.drop_duplicates("pos"))
    else:
        x=pd.concat([operar(a,k,b) for _,b in q.groupby("mercado")]).sort_values("pos")
    return x.assign(regimen=reg,modo=modo)


def medir(x,m):
    z=x[x.completo]
    r=z.groupby("mes").pb.sum().reindex(m,fill_value=0)
    fechas=z.groupby("sesion").neto.sum()
    delta=(z.pb-z.control).groupby(z.mes).sum().reindex(m,fill_value=0)
    eventos=pd.concat([pd.Series(1,index=z.pos),pd.Series(-1,index=z.pos+z.fin)]).groupby(level=0).sum().cumsum()
    curva=pd.concat([pd.Series([0.]),z.groupby("salida").neto.sum().cumsum()])
    return dict(n=len(z),faltan=len(x)-len(z),ops=len(z)/len(m),rep=len(z)*38/len(m),
                fechas=len(fechas),dias_mes=len(fechas)/len(m),simultaneas=eventos.max(),
                neto=z.neto.mean(),total=z.neto.sum(),estres=z.adverso.mean(),demora=z.tarde.mean(),
                sin5=fechas.sort_values().iloc[:-5].sum(),pb=z.pb.mean(),extra=(z.pb-z.control).mean(),
                p_extra=prueba(delta),sh=np.sqrt(12)*r.mean()/r.std() if r.std()>0 else 0,
                caida=(curva.cummax()-curva).max(),peor=z.excursion.min(),
                inicio=z[z.mes<201801].neto.mean(),medio=z[z.mes.between(201801,202112)].neto.mean(),
                reciente=z[z.mes>=202201].neto.mean())


def main():
    a,m=preparar()
    ops=[];filas=[]
    for k in ["nq","d7","ibs10","lunes","dos","fuera","union"]:
        for reg in ["todo","pos","neg"]:
            for modo in (["una"] if k=="nq" else ["una","paralela"]):
                x=corrida(a,k,reg,modo)
                ops.append(x)
                for grupo,b in [("todos",x)]+(list(x.groupby("mercado")) if modo=="paralela" else []):
                    filas.append(dict(regla=k,reg=reg,modo=modo,grupo=grupo,**medir(b,m)))
    pd.DataFrame(filas).to_csv(BASE/"RESULTADOS.csv",index=False,float_format="%.5f")
    cols="regla regimen modo sesion salida pos fin mercado completo d7 d7_ok ibs10 lunes dos prima ibs p precio_salida bruto costo neto adverso tarde excursion pb control".split()
    pd.concat(ops)[cols].to_csv(BASE/"OPS.csv.gz",index=False,compression={"method":"gzip","mtime":0})


if __name__=="__main__":
    main()
