#!/usr/bin/env python3
"""Mide las señales de triage de ideas contra el historial de FACTORES (pre-registro docs/research/triage_ideas_20261212/PREREGISTRO.md).

    python tools/triage_ideas.py cobertura                 # cuántas ideas toca cada señal, SIN mirar desenlaces (construcción)
    python tools/triage_ideas.py medir salida.json         # la medición pre-registrada (exige el pre-registro contado, K51)

Sólo usa el campo `factor` de cada fila (lo que la idea declara); `efecto`, `donde` y `evidencia` llevan resultados y no se leen.
Rótulo: EN_SEGUIMIENTO = 1, NO_REPETIR = 0 (PISTA_VIVA aparte, en la sensibilidad). No toca datos de mercado.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "tools"))
from edgelab.generador_prior import triage as T  # noqa: E402

FACTORES = REPO / "docs/research/FACTORES.jsonl"
PREREG = "docs/research/triage_ideas_20261212/PREREGISTRO.md"
ROTULO = {"EN_SEGUIMIENTO": 1, "NO_REPETIR": 0}
CONTAMINADO = re.compile(r"\bt\s?[=≈]?\s?-?\d|\bp\s?[=<≈]\s?0|R/op|refut|confirm|no pas|sin efecto|\bgan[oó]\b|[+−-]0,\d+\s?R\b|IC ?90", re.I)
FRAC_ENTRENA = 0.6
SEMILLA = 20261212
B = 2000


def filas_con_rasgos(path: Path = FACTORES) -> list[dict]:
    """Una fila por idea rotulable, en orden del libro (es de sólo agregar), con sus rasgos y su antecedente (sólo filas ANTERIORES,
    sin la misma id ni la que esta fila reemplaza)."""
    filas = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    out = []
    for i, r in enumerate(filas):
        if r.get("estado") not in ("EN_SEGUIMIENTO", "NO_REPETIR", "PISTA_VIVA"):
            continue
        texto = r.get("factor", "") or ""
        excl = {r["id"]} | set(r.get("reemplaza") if isinstance(r.get("reemplaza"), list) else [r.get("reemplaza")] if r.get("reemplaza") else [])
        ant = [(f.get("factor", "") or "", f.get("estado")) for f in filas[:i] if f.get("id") not in excl]
        a, _, sim = T.antecedente(texto, ant)
        rg = T.rasgos(texto, a)
        out.append(dict(id=r["id"], orden=i, fecha=r.get("fecha"), estado=r["estado"], texto=texto, rasgos=rg, puntaje=T.puntaje(rg),
                        banda=T.banda(T.puntaje(rg)), sim_antecedente=round(sim, 3), contaminado=bool(CONTAMINADO.search(texto)),
                        tipo=_tipo(texto)))
    return out


def _tipo(texto):
    from tasa_base_v2 import tipo
    return tipo(texto)


def auc(s, y):
    """Mann-Whitney con empates a la mitad."""
    s = np.asarray(s, float); y = np.asarray(y, int)
    pos, neg = s[y == 1], s[y == 0]
    if not len(pos) or not len(neg):
        return float("nan")
    gt = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return float(gt / (len(pos) * len(neg)))


def boot_auc(s, y, s2=None, b=B, seed=SEMILLA):
    rng = np.random.default_rng(seed); s = np.asarray(s, float); y = np.asarray(y, int)
    s2 = None if s2 is None else np.asarray(s2, float)
    a, d = [], []
    for _ in range(b):
        i = rng.integers(0, len(y), len(y))
        if y[i].min() == y[i].max():
            continue
        a.append(auc(s[i], y[i]))
        if s2 is not None:
            d.append(a[-1] - auc(s2[i], y[i]))
    r = dict(ic90=[float(np.percentile(a, 5)), float(np.percentile(a, 95))])
    if s2 is not None:
        r.update(delta_ic90=[float(np.percentile(d, 5)), float(np.percentile(d, 95))], p_delta_pos=float(np.mean(np.array(d) > 0)))
    return r


def ordinal_tipo(t):
    return {"economico": 1, "mixto": 0, "otro": 0, "regla": -1}[t]


def logistica(X, y, l2=1.0, it=50):
    """Logística L2 por Newton (exploratoria; sin dependencias)."""
    X = np.column_stack([np.ones(len(X)), X]); w = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-X @ w)); g = X.T @ (p - y) + l2 * np.r_[0, w[1:]]
        H = X.T @ (X * (p * (1 - p))[:, None]) + l2 * np.diag(np.r_[0, np.ones(len(w) - 1)])
        w -= np.linalg.solve(H, g)
    return w


def cobertura():
    F = filas_con_rasgos()
    print(f"ideas rotulables (EN_SEGUIMIENTO, NO_REPETIR, PISTA_VIVA): {len(F)}; con texto contaminado: {sum(f['contaminado'] for f in F)}")
    for k in T.SIGNOS:
        print(f"  {k:16s} {sum(f['rasgos'][k] for f in F):4d}")
    from collections import Counter
    print("  puntaje:", sorted(Counter(f["puntaje"] for f in F).items()), " bandas:", dict(Counter(f["banda"] for f in F)))
    print("  complejidad (cuartiles):", np.percentile([T.complejidad(f["texto"]) for f in F], [25, 50, 75, 90]).tolist())


def medir(salida: str):
    from registro_global import exigir_contada
    exigir_contada(PREREG)
    F = filas_con_rasgos()
    L = [f for f in F if f["estado"] in ROTULO]
    y = np.array([ROTULO[f["estado"]] for f in L]); s = np.array([f["puntaje"] for f in L]); s0 = np.array([ordinal_tipo(f["tipo"]) for f in L])
    corte = int(round(FRAC_ENTRENA * len(L)))
    res = dict(n=len(L), n_pos=int(y.sum()), n_neg=int((1 - y).sum()), prereg=PREREG)
    # Prueba 1: el puntaje pre-declarado ordena EN_SEGUIMIENTO sobre NO_REPETIR
    res["auc_puntaje"] = auc(s, y); res.update({"auc_puntaje_" + k: v for k, v in boot_auc(s, y, s0).items()})
    res["auc_tipo"] = auc(s0, y)
    res["auc_fuera_de_tiempo"] = auc(s[corte:], y[corte:]); res["n_fuera_de_tiempo"] = int(len(y) - corte)
    res["auc_tipo_fuera_de_tiempo"] = auc(s0[corte:], y[corte:])
    lim = [f for f in L if not f["contaminado"]]
    res["auc_sin_contaminados"] = auc([f["puntaje"] for f in lim], [ROTULO[f["estado"]] for f in lim]); res["n_sin_contaminados"] = len(lim)
    P = [f for f in F if f["estado"] in ("EN_SEGUIMIENTO", "NO_REPETIR", "PISTA_VIVA")]
    res["auc_pista_como_0"] = auc([f["puntaje"] for f in P], [1 if f["estado"] == "EN_SEGUIMIENTO" else 0 for f in P])
    res["auc_viva_vs_no_repetir"] = auc([f["puntaje"] for f in P], [0 if f["estado"] == "NO_REPETIR" else 1 for f in P])
    # Señal por señal (descriptivo: no son pruebas)
    sen = {}
    for k in T.SIGNOS:
        x = np.array([f["rasgos"][k] for f in L])
        r1 = y[x == 1].mean() if (x == 1).any() else float("nan"); r0 = y[x == 0].mean() if (x == 0).any() else float("nan")
        sen[k] = dict(n1=int(x.sum()), tasa_1=round(float(r1), 3), tasa_0=round(float(r0), 3), signo_declarado=T.SIGNOS[k],
                      auc_con_signo=round(auc(T.SIGNOS[k] * x, y), 3), signo_ok=bool((r1 - r0) * T.SIGNOS[k] > 0))
    res["senales"] = sen
    # Bandas: tasa por banda y qué filtra la banda baja
    bandas = {}
    for b in ("bajo", "medio", "alto"):
        m = np.array([f["banda"] == b for f in L])
        bandas[b] = dict(n=int(m.sum()), exitos=int(y[m].sum()), tasa=round(float(y[m].mean()), 3) if m.any() else None)
    res["bandas"] = bandas
    bajo = [f for f in L if f["banda"] == "bajo"]
    res["filtro_bajo"] = dict(no_repetir_filtradas=sum(f["estado"] == "NO_REPETIR" for f in bajo), no_repetir_total=int((1 - y).sum()),
                              en_seguimiento_perdidas=[f["id"] for f in bajo if f["estado"] == "EN_SEGUIMIENTO"], en_seguimiento_total=int(y.sum()))
    # Exploratorio: logística en el 60 % más viejo, AUC en el 40 % nuevo
    ks = list(T.SIGNOS)
    X = np.array([[f["rasgos"][k] for k in ks] for f in L], float)
    w = logistica(X[:corte], y[:corte])
    res["exploratorio_logistica"] = dict(coef=dict(zip(["const"] + ks, np.round(w, 3).tolist())),
                                         auc_fuera_de_tiempo=auc(np.column_stack([np.ones(len(X) - corte), X[corte:]]) @ w, y[corte:]))
    # Regla de decisión pre-registrada
    ok_a = res["auc_puntaje_ic90"][0] > 0.55
    ok_b = res["auc_fuera_de_tiempo"] > 0.55
    ok_c = (res["auc_puntaje"] - res["auc_tipo"] >= 0.03) and res["auc_puntaje_p_delta_pos"] >= 0.80
    res["decision"] = dict(a_ic90_inferior_mayor_055=ok_a, b_fuera_de_tiempo_mayor_055=ok_b, c_suma_sobre_tipo=ok_c,
                           vinculante=bool(ok_a and ok_b and ok_c),
                           lectura="VINCULANTE" if ok_a and ok_b and ok_c else "DIAGNOSTICO" if ok_a and ok_b else "NO_PREDICE")
    res["ideas"] = [dict(id=f["id"], estado=f["estado"], puntaje=f["puntaje"], banda=f["banda"], contaminado=f["contaminado"],
                         **{k: v for k, v in f["rasgos"].items() if v}) for f in F]
    Path(salida).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "ideas"}, indent=1, ensure_ascii=False))
    return res


def escribir_calibracion(res_path: str, destino: Path = T.CALIBRACION):
    """Tasas por banda (éxitos, n) del resultado y si la regla pre-registrada las dejó vinculantes."""
    r = json.loads(Path(res_path).read_text(encoding="utf-8"))
    d = dict(fuente=str(Path(res_path).relative_to(REPO)) if Path(res_path).is_absolute() else res_path,
             vinculante=r["decision"]["vinculante"], lectura=r["decision"]["lectura"],
             tasas_banda={b: [v["exitos"], v["n"]] for b, v in r["bandas"].items()})
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(destino, d)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["cobertura"]:
        cobertura()
    elif a[:1] == ["medir"] and len(a) == 2:
        medir(a[1])
    elif a[:1] == ["calibracion"] and len(a) == 2:
        escribir_calibracion(a[1])
    else:
        print(__doc__); raise SystemExit(2)
