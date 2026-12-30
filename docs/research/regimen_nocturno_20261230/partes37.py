"""Controles posteriores, K68: excluye. DESC exclusivamente."""
from lunes37 import candidatos,comparar,curva,preparar,operar,medir,pd,np,BASE,D,limitar


def uno(q):
    libres={}
    ids=[]
    ultimo=-1
    for r in q.itertuples():
        if libres.get(r.mercado,-1)>=r.pos:
            continue
        if r.nivel==2:
            if ultimo==r.pos:
                continue
            ultimo=r.pos
        libres[r.mercado]=r.pos+r.fin
        ids.append(r.Index)
    return q.loc[ids]


def main():
    a,m=preparar()
    panel=pd.read_csv(D/"PANEL_DESC.csv.gz").set_index(["mercado","pos"])
    guardadas=pd.read_csv(BASE/"OPS37.csv.gz").query("tope==4")
    ref=guardadas[guardadas.regla=="pareja"]
    filas=[];ops=[];marcas=[]
    for k in ("principal","uno","corta"):
        q=candidatos(a,"principal")
        if k=="corta":
            q.loc[q.nivel==2,"fin"]=1
            q.loc[q.nivel==2,"control"]=a.r1.where(a.completo).groupby([a.mercado,a.mes,a.positiva]).transform("mean")
        b=uno(q) if k=="uno" else limitar(q,4)
        x=pd.concat([operar(a,k,g) for _,g in b.groupby("mercado")]).sort_values("pos")
        assert len(x)==len(b)
        z=curva(x,panel)
        marcas.append(z.assign(regla=k))
        y=x[x.completo & (x.nivel==2)].copy()
        y["noche"]=(y.apertura-y.p)*y.mult-y.costo
        y["rueda"]=(y.sal1-y.apertura)*y.mult
        y["posterior"]=(y.precio_salida-y.sal1)*y.mult
        assert np.allclose(y.noche+y.rueda+y.posterior,y.neto)
        for c in ("noche","rueda","posterior"):
            x["lunes_"+c]=y[c]
        ops.append(x)
        fila=dict(regla=k,dd=z.dd.max(),ratio=z.neto.sum()/z.dd.max(),**medir(x,m),**comparar(x,ref,m))
        for suf,t in [("",y),("_sin7abril",y[y.sesion!=20250407])]:
            fila["lunes"+suf]=len(t)
            for c in ("noche","rueda","posterior","neto"):
                fila["lunes_"+c+suf]=t[c].sum()
        fila["aporte_sin7abril"]=comparar(x[x.sesion!=20250407],ref[ref.sesion!=20250407],m)["aporte"]
        filas.append(fila)
    pd.DataFrame(filas).to_csv(BASE/"PARTES.csv",index=False,float_format="%.6f")
    pd.concat(ops).to_csv(BASE/"PARTES_OPS.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    pd.concat(marcas).to_csv(BASE/"PARTES_MARCAS.csv.gz",compression={"method":"gzip","mtime":0})


if __name__=="__main__":
    main()
