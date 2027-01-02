"""La memoria en una página: encuentra el antecedente, no deja pistas cerradas como vivas y lee siempre igual un resultado."""
import json
import re

import numpy as np
import pandas as pd
import pytest

from edgelab.research import factores as FA, memoria_corta as MC
from edgelab.sdk import lectura_ops as L


def test_encuentra_el_antecedente_directo():
    """El 2026-12-30 `buscar` no traía ninguna de las notas de oro tras un día quieto: contaba «de» igual que «madrugada»."""
    b = MC.buscador(); ids = lambda q: [e["id"] for e in b(q, 6)]
    assert "F-ORO-MADRUGADA-TRAS-DIA-QUIETO" in ids("oro de madrugada tras un día quieto")
    assert "F-YEN-CHOQUE-SPY-REP-NO" in ids("comprar o vender el yen el día después de un movimiento grande del SPY")
    assert "F-VECINAS-NO-ANTICIPAN-AFUERA" in ids("¿que ganen todas las variantes vecinas anticipa que la regla aguanta afuera?")


def test_la_palabra_rara_pesa_mas_y_los_acentos_no_cuentan():
    s = MC.puntajes("rupturas del petróleo", ["la ruptura del oro", "ruptura de petroleo", "ruptura del cobre", "nada que ver"]); assert s[1] > s[0] > 0 == s[3]


def test_la_pagina_entra_en_el_contexto():
    p = MC.pagina("comprar índices de noche con miedo"); assert len(p) < 6000 and "Antes de medir" in p and "Piezas" in p


def test_nota_por_pedazo_y_codigo_de_una_funcion():
    assert "REEMPLAZADA POR: F-YEN-CHOQUE-SPY-REP-NO" in MC.entera("YEN-CHOQUE-SPY") and "hay" in MC.entera("ORO")
    f = MC.fuente("senales.miedo_unico"); assert f.startswith("edgelab/sdk/senales.py:") and "def miedo_unico" in f and "def ibs(" not in f
    assert re.search(r"\d+: juzgar\(", MC.fuente("sdk.barrido")) and "no hay función" in MC.fuente("no_existe_esto")


def _libro(tmp_path):
    p = tmp_path / "F.jsonl"; p.write_text(json.dumps(dict(id="F-A", fecha="2026-01-01", estado="PISTA_VIVA", factor="x", efecto="", siguiente="")) + "\n", encoding="utf-8"); (tmp_path / "e.md").write_text("", encoding="utf-8"); return dict(fecha="2026-01-02", estado="NO_REPETIR", factor="no confirma F-A", efecto="0", donde="", evidencia=["e.md"], siguiente="cerrada", libro=p, root=tmp_path)


def test_cerrar_una_pista_obliga_a_reemplazarla(tmp_path):
    """El yen nocturno siguió 13 días como pista viva con su cierre ya escrito."""
    k = _libro(tmp_path)
    with pytest.raises(ValueError, match="F-A"): FA.registrar(id="F-B", **k)
    FA.registrar(id="F-B", no_cierra=True, **k); assert MC.por_revisar(FA.cargar(k["libro"])) == {"F-A": "F-B"}
    FA.registrar(id="F-C", reemplaza="F-A", **k); assert MC.por_revisar(FA.cargar(k["libro"])) == {}


def _ops(m, n=400, **mas):
    az = np.random.default_rng(1); f = [int(d.strftime("%Y%m%d")) for d in pd.bdate_range("2018-01-01", periods=n)]; return pd.DataFrame(dict(fecha=f, R=az.normal(m, .5, n), **mas))


def test_lectura_dice_de_donde_sale():
    o = pd.concat([_ops(.3, mercado="NQ"), _ops(-.2, mercado="ES")]); r = L.leer(o); assert r["dias"] == 400 and r["ops"] == 800 and any("mercado: NQ" in x for x in r["lectura"])
    c = pd.concat([_ops(.2, clase="EVENTO"), _ops(.2, clase="NADA")]); assert any("control" in x for x in L.leer(c)["lectura"])
    assert any("no cubre el costo" in x for x in L.leer(_ops(.1, bruto=.01, costo=.05))["lectura"])


def test_lectura_no_cuenta_dos_veces_el_mismo_dia():
    with pytest.raises(ValueError, match="mercado"): L.leer(pd.concat([_ops(.1), _ops(.1)]))
    a = _ops(.1, mercado="ES"); assert L.leer(pd.concat([a, a.assign(mercado="NQ")]))["t"] == pytest.approx(L.leer(a)["t"])
