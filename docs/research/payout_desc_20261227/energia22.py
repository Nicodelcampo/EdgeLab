"""K68: intrasesión. Rangos disponibles a las 10:30 NY."""
from calendario20 import DIR,leer,exigir_desc,pd,np,azar,panel,preparar


def rango(m):
    b=leer(m,2008).between_time("09:30","10:29").groupby("ses")
    return ((b.high.max()-b.low.min())/b.open.first().abs()).where(b.size()==60)


def medir():
    a=preparar(panel(),"NQ")
    exigir_desc(a.sesion)

    for m in ["CL","ES"]:
        a["rango_"+m]=a.sesion.map(rango(m))
    assert np.isfinite(a[["rango_CL","rango_ES"]]).all().all()
    a["nq"]=np.where(a.NQ>0,a.largo,a.corto)-a.costo
    a["entra"]=a.NQ==a.crudo
    a["incremento"]=np.where(a.entra,0,-a.nq)
    anterior=a[a.anio<2020]
    a=a[a.anio>=2020]
    filas=[]
    for periodo,b in [("antes",anterior),("reciente",a),("sin2022",a[a.anio!=2022]),("2020_22",a[a.anio<2023]),("desde2023",a[a.anio>=2023])]:
        for cl,g in b.groupby(b.rango_CL>.01):
            for es,x in [("todos",g),*g.groupby(g.rango_ES>.005)]:
                y=x[x.entra]
                filas.append(dict(periodo=periodo,cl_alto=cl,es_alto=es,n_nq=len(x),n=len(y),
                      bruto=(y.nq+y.costo).mean(),neto=y.nq.mean(),estres=(y.nq+y.costo-y.adverso).mean(),
                      sin5=y.nq.sort_values().iloc[:-5].mean(),nq=x.nq.mean(),delta=x.incremento.sum(),
                      p_delta=azar(x.groupby("mes").incremento.sum())))
    pd.DataFrame(filas).to_csv(DIR/"ENERGIA22.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    medir()
