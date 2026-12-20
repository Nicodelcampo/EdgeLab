"""Una sola lectura DESC. No accede a REP. Ver PREREGISTRO."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from edgelab import costos
from edgelab.research.estrategias_scrapeadas import ctx_de_m1, franklin_variantes
from tools.solapamiento_04 import construir
from tools.soporte_ibs_02 import fotos, firma

DIR=Path("docs/research/franklin_qqq_20261219")


def datos(sym,micro,iv):
    z,_,m,_=construir(sym,iv)
    elig=z[z.fr & z.iv.notna()]
    # Sólo presentar a la regla días DESC; la historia fija la ventana de ATR.
    x=franklin_variantes(ctx_de_m1(m),celdas=[("1000","rango","ninguno")])
    q=elig.join(x.set_index("fecha"),how="inner",validate="1:1")
    q["g"]=q.bruto/q.riesgo
    q["c"]=costos.friccion_rt_puntos(micro,"base")/q.riesgo
    q["net"]=q.g-q.c
    q["adv"]=q.g-costos.friccion_rt_puntos(micro,"adverso")/q.riesgo
    return q[["sym","iv","g","c","net","adv"]]


def delta(w,z,y):
    # w: repeticiones × operaciones, en un estrato. z binario.
    b=w*z
    a=w-b
    total=w.sum(1)
    na,nb=a.sum(1),b.sum(1)
    den=np.maximum(total,1e-12)
    return (((b*y).sum(1)*na-(a*y).sum(1)*nb)/den,na*nb/den)


def analizar(q):
    q=q.sort_index()
    if q.groupby(level=0).iv.nunique().max()!=1 or not np.isfinite(q[["g","c","net","adv","iv"]]).all().all():
        raise ValueError("datos no válidos")
    w=1/q.groupby(level=0).iv.transform("size").to_numpy()
    iv=(q.iv>0).to_numpy()
    yy=q.index.to_numpy()//10000
    r=np.random.default_rng(50019)
    p=np.random.default_rng(50020)
    n=9999
    boot=np.zeros((2,n)); rot=boot.copy()
    base=np.zeros((2,3))
    def por_grupo(idx):
        return dict(n=int(idx.sum()),dias=q.index[idx].nunique(),**{
            k:float(np.average(q[k][idx],weights=w[idx])) for k in ["g","c","net","adv"]})
    out=dict(normal=por_grupo(~iv),invertida=por_grupo(iv),
             mensual=float((q.net*w).sum()/28),estratos={})
    for year in range(2022,2026):
        idx=yy==year
        fechas,cod=np.unique(q.index.to_numpy()[idx],return_inverse=True)
        meses,inverse=np.unique(fechas//100,return_inverse=True)
        if len(meses)!=7: raise ValueError("faltan meses")
        mult=r.multinomial(7,np.ones(7)/7,size=n)
        estados=q.loc[~q.index.duplicated() & idx,"iv"].to_numpy()>0
        shifts=p.integers(len(fechas),size=(n,1))
        for s in ["ES","NQ"]:
            mask=(q.sym.to_numpy()==s)[idx]
            i=np.flatnonzero(idx)[mask]
            y=q.net.to_numpy()[i]
            peso=w[i][None,:]
            z=iv[i]
            bnum,bden=delta(peso,z,y)
            base[:,0]+=[bnum[0],bden[0]]
            adv=delta(peso,z,q.adv.to_numpy()[i])
            base[:,1]+=[adv[0][0],adv[1][0]]
            inv=delta(peso,z,(-q.g-q.c).to_numpy()[i])
            base[:,2]+=[inv[0][0],inv[1][0]]
            out["estratos"][str(year)+s]=[float(bnum[0]),float(bden[0])]
            boot+=np.array(delta(peso*mult[:,inverse[cod[mask]]],z,y))
            giro=estados[(cod[mask][None,:]-shifts)%len(fechas)]
            rot+=np.array(delta(peso,giro,y))
    if min(boot[1].min(),rot[1].min(),base[1].min())<=0:
        raise ValueError("sin comparación")
    d,ad,inverso=base[0]/base[1]
    b=boot[0]/boot[1]
    def prob(x):
        return float((1+(np.abs(x)>=abs(d)-1e-12).sum())/(1+n))
    out.update(delta=d,delta_adv=ad,delta_inverso=inverso,
               ic=np.quantile(b,[.025,.975]).tolist(),p=prob(b-d),p_reloj=prob(rot[0]/rot[1]))
    return out


if __name__=="__main__":
    from tools.registro_global import exigir_contada
    import subprocess,sys
    exigir_contada(DIR/"PREREGISTRO.md")
    subprocess.run([sys.executable,"-m","edgelab","puerta",DIR.name],check=True)
    dest=DIR/"diagnostico_desc.json"
    if dest.exists():
        raise FileExistsError(dest)
    iv=fotos()
    x=pd.concat([datos(s,m,iv) for s,m in [("ES","MES"),("NQ","MNQ")]])
    res=analizar(x)
    res["codigo"]=firma(Path(__file__))
    with dest.open("x") as f:
        json.dump(res,f,allow_nan=False,indent=2)
    print(res)
