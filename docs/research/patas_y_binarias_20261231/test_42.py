"""Integridad de la tanda 42 en DESC. K68: sólo resultados ya materializados."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from registro42 import D,emitir
from demoras42 import comparar,a5_bloque


def test_inventario_con_registro_completo():
    emitir(False)
    r=pd.read_csv(D/"REGISTRO42.csv")
    assert not r.duplicated(["tabla","dimensiones"]).any()
    assert r.bloque.eq("DESC").all()
    assert r.valor.isna().equals(r.estado.eq("excede_tope"))
    assert not r.tabla.eq("DEMO41.csv").any()


def test_una_apuesta_por_dia_y_faltantes():
    x=pd.DataFrame({"sesion":[20160104]*3+[20160105]*3,"demora":[1,2,5]*2,
                    "cambio":[.01,0,-.01,np.nan,.01,.01]})
    r=pd.DataFrame(comparar(x)).query("pago==90 and empate=='devuelto'").set_index("demora")
    assert r.n.eq(1).all() and r.faltan.eq(1).all()
    assert np.isclose(r.at["uniforme","ev"],(.9-1)/3)
    assert r.at["peor","ev"]==-1
    assert np.isclose(r.at["uniforme","faltan_pierden"],((.9-1)/3-1)/2)
    with pytest.raises(ValueError):
        list(comparar(x.assign(sesion=x.sesion+110000)))


def test_ventanas_comunes_y_empates():
    x=pd.read_csv(D/"DEMORAS42.csv")
    k=["par","grupo","plazo","empate","pago"]
    assert len(x)==560 and x.groupby(k).n.nunique().eq(1).all()
    z=x.pivot(index=k,columns="demora",values="ev")
    lat=z[["1s","2s","5s"]]
    assert np.allclose(z.uniforme,lat.mean(axis=1),atol=1e-7)
    assert (z.peor<=lat.min(axis=1)+1e-7).all()
    assert (x.faltan_pierden<=x.ev+1e-7).all()


def test_retiros_solo_con_capacidad_y_cuadres():
    k=["base","modo","oro"]
    c=pd.read_csv(D/"CONJUNTO42.csv")
    e=pd.read_csv(D/"EXCESOS42.csv")
    r=pd.read_csv(D/"RETIROS42.csv")
    dias=pd.read_csv(D/"DIAS42.csv.gz")
    log=pd.read_csv(D/"ADMISION42.csv.gz")
    assert all(a5_bloque(s)=="DESC" for s in log.sesion.unique())
    assert e.hora_ny.nunique()==4 and e.netos.gt(4).all()
    assert (c.maximo>4).equals(c.estado.eq("excede_tope"))
    reales=c[c.maximo<=4].set_index(k).sort_index()
    assert len(reales)==10 and len(c)==12
    assert r.groupby(k).size().eq(8).all() and r.groupby(k).size().index.equals(reales.index)
    df=dias[dias.caso=="historico"]
    assert not df.duplicated(k+["praga"]).any()
    assert np.allclose(df.groupby(k).neto.sum(),reales.neto)
    assert (r.positivo<=r.retiro).all()
    assert (log.query("oro=='1554' and mercado=='GC'").sale_ny.str[-5:]<="15:54").all()
    a=pd.read_csv(D/"DIAS41.csv").set_index("praga")
    b=df.query("base=='espera' and modo=='referencia' and oro=='original'").set_index("praga")
    assert b.index.equals(a.index) and np.allclose(b.neto,a.neto)
