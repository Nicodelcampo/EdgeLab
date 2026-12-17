"""Campaña de reglas fijas: decide bien con una ventaja puesta a mano, no lee REP sin nominar y no corre sin contar (K51)."""
import json

import numpy as np
import pandas as pd
import pytest

from edgelab.research import movimiento_costo as MC
from edgelab.sdk import regla_fija as RF


def _ops(media):
    rng = np.random.default_rng(1); out = []
    for k, d in enumerate(pd.bdate_range("2010-01-01", "2020-12-31")):
        ev = k % 5 == 0; g = rng.normal(media if ev else 0.0, 1.0)
        out.append(dict(fecha=int(d.strftime("%Y%m%d")), bloque="REP" if d.month > 9 else "DESC", clase="EVENTO" if ev else "NADA", bruto=g, costo=0.05, R=g - 0.05, R_adv=g - 0.08, stop=False))
    return pd.DataFrame(out)


def _campania(tmp_path, monkeypatch, contada=True):
    d = tmp_path / "docs/research/x_20260101"; d.mkdir(parents=True); (d / "PREREGISTRO.md").write_text("x", encoding="utf-8"); monkeypatch.setattr(RF, "ROOT", tmp_path)
    (tmp_path / "docs/research/TRIAL_REGISTRY_GLOBAL.jsonl").write_text(json.dumps({"note": "docs/research/x_20260101/PREREGISTRO.md" if contada else "otra"}) + "\n", encoding="utf-8"); return d


def test_ventaja_real_replica_y_el_azar_no_toca_rep(tmp_path, monkeypatch):
    d = _campania(tmp_path, monkeypatch); r = RF.correr(d, lambda: {"BUENA": _ops(0.5), "AZAR": _ops(0.0)})
    assert r["nominadas"] == ["BUENA"] and list(r["REP"]) == ["BUENA"] and r["veredicto"] == "REPLICA"
    o = pd.read_csv(d / "OPS.csv.gz"); assert set(o[o.regla == "AZAR"].bloque) == {"DESC"} and r["DESC"]["BUENA"]["p_placebo"] < 0.01


def test_sin_contar_no_lee_datos_y_bloque_sellado_corta(tmp_path, monkeypatch):
    d = _campania(tmp_path, monkeypatch, contada=False)
    with pytest.raises(SystemExit, match="K51"): RF.correr(d, lambda: pytest.fail("leyó datos sin contar"))
    (d / "trial_shard.json").write_text('{"n_trials": 1}', encoding="utf-8")
    with pytest.raises(ValueError, match="DESC y REP"): RF.correr(d, lambda: {"A": _ops(0.0).assign(bloque="HOLDOUT")})


def test_residuo_es_causal_y_el_par_paga_dos_costos():
    rng = np.random.default_rng(2); n = 400; rb = rng.normal(0, 0.01, n); ix = range(n)
    B = pd.DataFrame({1: 100.0, 2: 100 * np.exp(rb), "empalme": False, "blq": "DESC"}, index=ix); A = pd.DataFrame({1: 50.0, 2: 50 * np.exp(2 * rb + rng.normal(0, 0.001, n)), "empalme": False, "blq": "DESC"}, index=ix)
    x = MC.residuo(A, B, 1, 2); assert abs(x.beta.median() - 2) < 0.05 and x.e.std() < 15 and len(x) == n - MC.VENTANA_BETA
    A.loc[n - 1, 2] = 500.0; assert MC.residuo(A, B, 1, 2).beta.iloc[-1] == x.beta.iloc[-1]
    assert MC.costo_pb("SI", 30.0, "GC", 2000.0, 1.5) == pytest.approx(MC.costo_pb("SI", 30.0) + 1.5 * MC.costo_pb("GC", 2000.0))


def test_el_cierre_precarga_lo_mecanico(tmp_path, monkeypatch):
    from edgelab.sdk import cierre_campana as CC
    d = _campania(tmp_path, monkeypatch); (d / "PREREGISTRO.md").write_text("x\nK68: excluye.\n", encoding="utf-8"); RF.correr(d, lambda: {"BUENA": _ops(0.5)}); CC.cerrar(d.name, tmp_path)
    L = json.loads((d / "LECTURA.json").read_text(encoding="utf-8")); c = CC._recorrer({k: L[k] for k in ("tablas", "k68", "episodios", "frecuencia")}, lambda s: CC.citar(s, d))
    assert [t["titulo"][:4] for t in L["tablas"]] == ["DESC", "REP,", "Por "] and c["k68"] == "excluye." and "BUENA" in c["episodios"] and "{{" not in json.dumps(c["tablas"])
    assert any("veredicto" in m for m in CC.validar(L, tmp_path))          # lo que es criterio sigue faltando
