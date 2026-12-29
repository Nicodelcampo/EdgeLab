"""Comparación posterior entre épocas restringida al soporte común de movimiento y rango."""
from contrastes15 import DIR, pd, np, exigir_desc, parear


def comparar(g):
    a=g[g.evento].copy()
    a["evento"]=a.sesion>=20200101
    a["era"]="ambas"
    a["anio"]=0
    p=parear(a)
    z=g.set_index("sesion")
    for k in ["bruto_pb","sin_stop_pb","mov","rango"]:
        p[k]=p.sesion.map(z[k])-p.control.map(z[k])
    return p.drop(columns="era")


if __name__=="__main__":
    g=pd.read_csv(DIR/"CIERRE15.csv")
    exigir_desc(g.sesion)
    p=comparar(g)
    p.to_csv(DIR/"ESCALA15.csv",index=False)
    print(len(p),p.mean().round(4))
