"""Regresión de causalidad y separación de fuentes. No se carga mercado."""
import numpy as np
import pandas as pd
import pytest
from edgelab.research import generador_viable as G
from edgelab import holdout


def regla(**kw):
    r = dict(id="A",mecanismo="m",inst="NQ",cond=dict(tipo="siempre"),lado=1,
             entrada="10:00",salida="11:00",stop_atr=0.75,fuente="tesis",justificacion="razón",refutacion="control")
    return {**r, **kw}


def contexto():
    fechas = pd.bdate_range("2024-01-02", periods=54)
    inicio = (fechas.tz_localize("America/New_York")+pd.Timedelta(hours=9)).as_unit("s").asi8
    t = (inicio[:,None] + np.arange(1,181)*60).ravel()
    c = 100 + np.tile(np.arange(180), len(fechas))*0.1
    return dict(t=t,ses=np.repeat(fechas.strftime("%Y%m%d").astype(int),180),
                o=c,c=c,h=c+1,l=c-1)


@pytest.mark.parametrize("campo",["cond","filtro"])
def test_bloquea_consumo_futuro_en_condicion_o_filtro(monkeypatch,campo):
    monkeypatch.setattr(holdout,"a5_bloque",lambda d:"DESC")
    r = regla(**{campo:dict(tipo="mov",t0="09:30",t1="10:30",u=0.01)})
    with pytest.raises(ValueError,match="posterior"):
        G.eventos_de([r], contexto(), ("DESC",))


def test_no_usar_atr_de_bloque_ajeno(monkeypatch):
    ctx = contexto()
    corte = ctx["ses"][180*26]
    monkeypatch.setattr(holdout,"a5_bloque",lambda d:"HOLDOUT" if d == corte else "DESC")
    a = G.eventos_de([regla()],ctx,("DESC",))
    ctx["h"][ctx["ses"]==corte] += 10000
    b = G.eventos_de([regla()],ctx,("DESC",))
    assert len(a)>0
    pd.testing.assert_frame_equal(a,b)
    assert not (ctx["ses"][a.k]==corte).any()


def test_no_reetiqueta_por_fecha(monkeypatch):
    ctx = contexto()
    monkeypatch.setattr(G,"FIN_ANALISIS",20231231)
    monkeypatch.setattr(holdout,"a5_bloque",lambda d:"HOLDOUT")
    assert G.eventos_de([regla()],ctx,("DESC",)).empty
    with pytest.raises(ValueError):
        G.eventos_de([regla()],ctx,("TERMINAL",))


def test_agrupado_no_omite_g3():
    V = pd.DataFrame([dict(id="A_NQ",inst="NQ",mecanismo="M",n_desc=999,n_rep_esp=0,n_hold_esp=9000,
                          alfa=0.05,sd_R=1.,media_abs_R=1.,edge_requerido=.01,
                          G1=True,G2=True,G3=False,G5=True,G6=True)])
    assert not G.agrupar(V,{}).iloc[0].viable
