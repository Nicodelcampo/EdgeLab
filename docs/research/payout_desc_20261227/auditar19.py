"""Diagnóstico posterior del calendario restringido de CL. K68 desde los paneles."""
from medir17 import pd,np,DIR,exigir_desc,metricas,operaciones


def contraste():
    a=pd.read_csv(DIR/"PANEL17.csv.gz")
    b=pd.read_csv(DIR/"SENSORES18.csv")
    for x in (a,b):
        exigir_desc(x.sesion)
    p=b[b.inicio==632].pivot(index="sesion",columns="mercado",values="flujo")
    z=a[(a.mercado=="ES")&(a.inicio==632)].join(p,on="sesion").copy()
    z["anio"]=z.sesion//10000
    z["petroleo"]=-z.CL
    z["selector"]=np.select([z.anio==2020,z.anio.isin([2021,2022]),z.anio==2026],
                            [z.RTY,z.NQ,-z.YM],default=np.nan)
    out=[]
    for k in ["selector","RTY","NQ","YM"]:
        x=z[z.petroleo.isin([-1,1])&z[k].isin([-1,1])].copy()
        for l in ["largo","corto"]:
            x["ref_"+l]=x.groupby("anio")[l].transform("mean")
        x["indice"]=x[k]
        x["coincide"]=x.indice.where(x.indice==x.petroleo,0)
        x["solo_crudo_opuesto"]=x.petroleo.where(x.indice!=x.petroleo,0)
        for senal in ["coincide","petroleo","indice","solo_crudo_opuesto"]:
            y=operaciones(x,senal)
            for periodo,t in [("antes",y[y.anio<2020]),("reciente",y[y.anio>=2020]),
                              ("pausa",y[y.anio.between(2023,2025)])]:
                if t.empty:
                    continue
                r=metricas(t)
                out.append(dict(fuente=k,senal=senal,periodo=periodo,**{s:r[s] for s in
                           ("n","bruto","neto","estres","sin5","placebo","extra","p","p_extra")}))
    pd.DataFrame(out).to_csv(DIR/"ATRIBUCION19.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    contraste()
