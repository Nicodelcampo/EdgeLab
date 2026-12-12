"""Tablas de eventos: contrato, preflight (atrapa el look-ahead), exploración con nulo, congelado con hash y confirmación una vez."""
import json
import types

import numpy as np
import pandas as pd
import pytest

from edgelab.research import analizar_tabla as AT, grilla_generica as GG, plantilla_tabla as P, sintetico, tablas as TB


def _tabla(seed, dias=60, fuente="NQ", desde=20250801):
    T = TB.generar(P, GG.contexto_m1(sintetico.bloques(dias=dias, planta=False, seed=seed), tick=0.25))
    T["ses"] = T.ses + desde; T["fuente"] = fuente
    return T


def test_contrato_y_conteo():
    assert TB.contrato(P) == []
    malo = types.SimpleNamespace(NOMBRE="a_b", EJECUCIONES=[("MERCADO", 0.5, 0.5, 0.5, 0)], FILTROS={"x": ("c", "~", 1)})
    e = TB.contrato(malo)
    assert any("NOMBRE" in x for x in e) and any("eventos" in x for x in e) and any("FILTROS" in x for x in e) and any("parcial" in x for x in e)
    from edgelab.research import rasgos_comunes as RC
    assert TB.conteo(P) == 2 * 4 * (1 + 1 + len(RC.FILTROS))
    assert TB.fuente_costo(P, "USATECHIDXUSD") == "NQ" and TB.fuente_costo(P, "NQ") == "NQ"


def test_preflight_pasa_la_plantilla_y_atrapa_el_lookahead(monkeypatch):
    assert TB.preflight(P, dias=40, kernel=False) == []
    trampa = types.ModuleType("trampa"); trampa.__dict__.update({k: getattr(P, k) for k in ("NOMBRE", "EJECUCIONES", "DEFINICIONES", "FILTROS")})

    def eventos(ctx):                                                       # mira la vela siguiente: no puede pasar
        E = P.eventos(ctx); c = np.asarray(ctx["c"]); k = E.k.to_numpy()
        return E.assign(vel=c[np.minimum(k + 1, len(c) - 1)])
    trampa.eventos = eventos
    assert any("causalidad" in x for x in TB.preflight(trampa, dias=40, kernel=False))


def test_explorar_congelar_y_confirmar(tmp_path):
    T = pd.concat([_tabla(3), _tabla(4, desde=20260401, fuente="USATECHIDXUSD")], ignore_index=True)
    res = AT.explorar(P, T, top=5)
    c = res["cortes"]["todos"]
    assert c["celdas"] > 0 and "t_max_p95" in c["nulo_busqueda"] and c["control"]
    assert {"NQ/DESC", "USATECHIDXUSD/REP"} <= set(res["cortes"])
    assert "Nulo de la búsqueda" in AT.informe_exploracion(res)

    class Reg:
        def __init__(self): self.n = []
        def ensure(self, *a): self.n.append(a); return True
    reg = Reg(); hip = [dict(defn="def_m3", ejec="M_sl0.5_tp1.0_N", filtro="todos")]
    p = AT.congelar(P, hip, "PLANTILLA", tmp_path, [dict(fuente="NQ", desde=20230101, hasta=20231231)], reg)
    assert reg.n and reg.n[0][2] == 1
    with pytest.raises(ValueError): AT.congelar(P, [dict(defn="def_m3", ejec="NO_EXISTE")], "PLANTILLA", tmp_path, [], reg)
    r = AT.confirmar(P, _tabla(9, desde=20230101), p)
    assert r["hipotesis"][0]["veredicto"] in ("CONFIRMADA", "EN_CONTRA", "NO_GANA", "NO_CONCLUYENTE", "SIN_POTENCIA")
    assert r["regla"] == "MDE-A1" and "mde80" in r["hipotesis"][0] and "regla MDE-A1" in AT.informe_confirmacion(r)
    d = json.loads(p.read_text()); d["hipotesis"][0]["filtro"] = "rapido"; p.write_text(json.dumps(d))
    with pytest.raises(ValueError): AT.verificar_congeladas(p)             # tocar las congeladas rompe el hash


def test_fisher():
    assert AT.fisher([0.5]) == pytest.approx(0.5) and AT.fisher([0.05, 0.05]) == pytest.approx(0.01748, abs=1e-4)


def test_cli_slug_y_ventanas():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
    import tablas as CLI
    s = CLI.slug("edgelab.research.plantilla_tabla", "DK:USATECHIDXUSD", 20230103, 20250731, "nicolasbuttaro")
    assert "_" not in s and len(s) <= 49 and s.startswith("nicolasbuttaro/t-plant") and "-usat-" in s
    a = CLI.slug("edgelab.research.luximb_amarilla", "NQ", 20250805, 20260331, "nicobuttaro")
    b = CLI.slug("edgelab.research.luximb_amarilla_r", "NQ", 20250805, 20260331, "nicobuttaro")
    c = CLI.slug("edgelab.research.luximb_amarilla_r2", "NQ", 20250805, 20260331, "nicobuttaro")
    assert len({a, b, c}) == 3                                             # módulos distintos nunca comparten kernel
    assert CLI._ventanas(["DK:USATECHIDXUSD:20230103:20250731", "NQ:20250805:20260331"]) == [("DK:USATECHIDXUSD", 20230103, 20250731), ("NQ", 20250805, 20260331)]


def test_cli_curva(tmp_path, monkeypatch):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
    import tablas as CLI
    (tmp_path / "tablas").mkdir()
    for seed, desde in ((3, 20250801), (4, 20260401)):
        T = _tabla(seed, desde=desde); n = f"TABLA_PLANTILLA_NQ_{desde}_x"
        T.drop(columns=["fuente"]).to_csv(tmp_path / "tablas" / f"{n}.csv.gz", index=False)
        (tmp_path / "tablas" / f"{n}.json").write_text(json.dumps(dict(fuente="NQ")))
    monkeypatch.setattr(CLI, "carpeta", lambda m: tmp_path)
    CLI.curva("edgelab.research.plantilla_tabla", "def_m3", "M_sl0.5_tp1.0_N")
    res = json.loads(next(tmp_path.glob("CURVA_*.json")).read_text())
    assert set(res) == {"IS", "OOS"} and res["IS"]["n"] > 0 and next(tmp_path.glob("CURVA_*.svg")).read_text().startswith("<svg")


def test_vwap_causal_y_anclado():
    from edgelab.research import rasgos_comunes as RC
    ctx = GG.contexto_m1(list(sintetico.bloques(dias=6, planta=False, seed=2)), tick=0.25)
    W = RC.vwap(ctx); n = len(ctx["c"]); ses = np.asarray(ctx["ses"])
    corto = {k: (v[:n // 2] if isinstance(v, np.ndarray) and len(v) == n else v) for k, v in ctx.items()}
    corto["vp_start"] = ctx["vp_start"][:n // 2 + 1]
    W2 = RC.vwap(corto)
    assert np.allclose(W["vwap_d"][:n // 2], W2["vwap_d"], equal_nan=True) and np.allclose(W["vwap_ny"][:n // 2], W2["vwap_ny"], equal_nan=True)
    i = int(np.flatnonzero(np.r_[True, ses[1:] != ses[:-1]])[1])                # primera vela de la segunda sesión: VWAP = su propio precio medio
    assert ctx["l"][i] - 1e-9 <= W["vwap_d"][i] <= ctx["h"][i] + 1e-9
    T = TB.generar(P, GG.contexto_m1(list(sintetico.bloques(dias=40, planta=False, seed=3)), tick=0.25))
    assert {"vwapd_hacia", "vwapny_dist", "vwap_ambos"} <= set(T.columns) and "vwapD_hacia" in TB.filtros(P, T)


def test_metrica_frecuencia_ops_mes_no_excluyente():
    T = _tabla(3, dias=60, desde=20200101).iloc[:60].copy()
    for c in [col for col in T.columns if col.startswith("k_")]:
        T[c] = T[c] * 10.0  # baja fric_r de ~0.17 a ~0.017 <= FRICCION_MAX_R para aislar la métrica de frecuencia
    meses = np.array([y * 10000 + m * 100 + 10 for y in range(2020, 2025) for m in range(1, 13)])  # 60 meses DESC
    T["ses"] = meses[:len(T)]
    res = AT.explorar(P, T, top=5)
    arriba = res["cortes"]["todos"]["arriba"]
    assert len(arriba) > 0
    assert all(r["ops_mes"] <= 1.0 and r["frec_tag"] == "BAJA" for r in arriba)
    txt = AT.informe_exploracion(res)
    assert "ops/mes" in txt and "(BAJA)" in txt


def test_congelar_con_forward_una_mirada_q008(tmp_path):
    """UMBRAL_MUESTRA_20261212 adoptada: el horizonte se fija al congelar, no se mira antes de completarlo y BH usa q 0,08."""
    hip = [dict(defn="def_m3", ejec="M_sl0.5_tp1.0_N", filtro="todos")]
    with pytest.raises(ValueError): AT.congelar(P, hip, "PLANTILLA", tmp_path, [], None, horizonte_forward_meses=6)
    p = AT.congelar(P, hip, "PLANTILLA", tmp_path, [dict(fuente="NQ", desde=20230101, hasta=20231231)], None, horizonte_forward_meses=12)
    C = AT.verificar_congeladas(p); fw = C["forward"]; mes0 = int(C["ts"][:7].replace("-", ""))
    assert fw["horizonte_meses"] == 12 and fw["q_bh"] == AT.Q_BH_FORWARD == 0.08 and fw["mirada"] == "una"
    assert fw["desde_mes"] == AT._sumar_meses(mes0, 1) and fw["hasta_mes"] == AT._sumar_meses(mes0, 12)
    rep = _tabla(9, desde=20230101)
    with pytest.raises(ValueError, match="mirada anticipada"): AT.confirmar(P, rep, p)           # sin los 12 meses no se mira
    fwd = _tabla(10, dias=13 * 20, desde=0); u = {v: i for i, v in enumerate(sorted(fwd.ses.unique()))}
    fwd["ses"] = fwd.ses.map(lambda v: AT._sumar_meses(fw["desde_mes"], u[v] // 20) * 100 + 1 + u[v] % 20)   # 20 sesiones por mes, 13 meses
    T = pd.concat([rep, fwd], ignore_index=True)
    T.loc[T.index[-1], "ses"] = AT._sumar_meses(fw["hasta_mes"], 3) * 100 + 1                    # una fila después del horizonte: se descarta
    r = AT.confirmar(P, T, p)
    assert r["q_bh"] == 0.08 and r["forward"]["horizonte_meses"] == 12
    assert r["forward"]["filas_tabla"] < len(T) and "Forward de una sola mirada" in AT.informe_confirmacion(r)
    assert AT.confirmar(P, T, p, con_forward=False)["q_bh"] == AT.Q_BH == 0.10                    # la apertura del holdout no usa forward
    d = json.loads(p.read_text()); d["forward"]["horizonte_meses"] = 24; p.write_text(json.dumps(d))
    with pytest.raises(ValueError): AT.verificar_congeladas(p)                                     # cambiar el horizonte rompe el hash


def test_sumar_meses():
    assert AT._sumar_meses(202612, 1) == 202701 and AT._sumar_meses(202612, 24) == 202812 and AT._sumar_meses(202601, 0) == 202601
