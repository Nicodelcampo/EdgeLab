"""Diagnóstico posterior. Aislar anomalías de reloj para esta tanda, sin reetiquetar precios."""
from cierre15 import pd,DIR,leer,exigir_desc

EXCLUIR=[20201019,20201020,20201022]


def auditar(g):
    exigir_desc(g.index)
    out=pd.DataFrame(index=g.index)
    for m in ["NQ","ES"]:
        b=leer(m,2012,volumen=True)
        def volumen(inicio,fin):
            return b.between_time(inicio,fin).groupby("ses").volume.sum()
        out[m]=volumen("00:00","05:29")/volumen("09:30","14:59")
        assert out.index[out[m]>1].tolist()==EXCLUIR
    out["gap_qqq"]=(g.mov*g.lado-g.qqq).abs()
    out["excluir"]=out.index.isin(EXCLUIR)
    return out
