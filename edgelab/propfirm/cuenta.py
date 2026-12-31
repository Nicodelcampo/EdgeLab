"""Evaluador único de cuentas prop por saldo (HyroTrader, FTMO y las que se agreguen en config/propfirms/cuentas_saldo_fijo.json).

Antes cada prueba reescribía las reglas y el simulador. Acá las reglas son datos y hay un solo simulador calibrado
(tests/propfirm/test_cuenta.py, que además lo iguala al de CRIPTO_PROP_HYRO_20261215). Entrada: una serie diaria de resultado como
fracción del saldo a tamaño 1x y, si existe, el mínimo del día con posiciones abiertas.

  python -m edgelab cuenta <serie.csv.gz> --col <neto> --minimo <min_dia> --plan HYRO_UN_PASO

La serie tiene que venir ya filtrada a días permitidos (DESC/REP): este módulo no sabe de fechas."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
CATALOGO = "config/propfirms/cuentas_saldo_fijo.json"


def planes(root: Path | None = None) -> dict[str, dict[str, Any]]:
    return json.loads(((Path(root) if root else ROOT) / CATALOGO).read_text(encoding="utf-8"))["planes"]


@njit(cache=False)
def _sim_cuenta(p, lo, N, H, B, obj1, obj2, dia, total, movil, min_dias, precio, devuelve, tope_dia, consist, plano,
                r_min, r_max, r_cada, reparto, saldo, seed):
    """Una cuenta por vez durante H días; al romper se compra otra. Columnas: neto a la mitad, neto al final, evaluaciones, fondeadas,
    retiros, día del primer retiro (-1 si no hubo) y evaluaciones compradas hasta ese retiro (0 si no hubo)."""
    np.random.seed(seed); L = len(p); out = np.zeros((N, 7))
    for k in range(N):
        c = -precio; fase = 0; e = 0.0; cuenta = 0.0; alto = 0.0; mejor = 0.0; nd = 0; dr = 0; primero = True; j = 0
        out[k, 2] = 1; out[k, 5] = -1
        for d in range(H):
            if d % B == 0: j = np.random.randint(L)
            i = (j + d % B) % L; dr += 1
            if p[i] != 0.0 or lo[i] != 0.0: nd += 1
            if lo[i] <= -dia or e + lo[i] <= (alto if movil else 0.0) - total:
                c -= precio; out[k, 2] += 1; fase = 0; e = 0.0; cuenta = 0.0; alto = 0.0; mejor = 0.0; nd = 0; dr = 0; primero = True
            else:
                e += p[i]; alto = max(alto, e); mejor = max(mejor, p[i])
                parejo = mejor <= consist * e
                if fase < 2:
                    o = obj1 if fase == 0 else obj2
                    cuenta += min(p[i], tope_dia * o)
                    if cuenta >= o + plano and e >= o + plano and nd >= min_dias and parejo:
                        fase = 1 if (fase == 0 and obj2 > 0) else 2
                        if fase == 2: out[k, 3] += 1
                        e = 0.0; cuenta = 0.0; alto = 0.0; mejor = 0.0; nd = 0; dr = 0
                elif e >= r_min + plano and dr >= r_cada and parejo:
                    c += reparto * min(e - plano, r_max) * saldo + (precio if (devuelve and primero) else 0.0); primero = False
                    out[k, 4] += 1; e = 0.0; alto = 0.0; mejor = 0.0; dr = 0
                    if out[k, 5] < 0: out[k, 5] = d + 1; out[k, 6] = out[k, 2]
            if d == H // 2 - 1: out[k, 0] = c
        out[k, 1] = c
    return out


def correr(p, lo, plan: dict[str, Any], *, caminos: int = 6000, dias: int = 730, bloque: int = 10, costo_plano: float = 0.0, seed: int = 11) -> np.ndarray:
    """Caminos crudos de una cuenta con las reglas de `plan` (una entrada de `planes()`)."""
    p = np.asarray(p, float); lo = np.minimum(np.minimum(np.asarray(lo, float), p), 0.0); o = list(plan["objetivos"]) + [0.0]
    inf = float("inf"); v = lambda k: inf if plan.get(k) is None else float(plan[k])
    if plan.get("consistencia") is not None and plan.get("tope_dia_objetivo") is not None: raise ValueError("tope diario y consistencia a la vez: sin calibrar")
    return _sim_cuenta(p, lo, int(caminos), int(dias), int(bloque), float(o[0]), float(o[1]), float(plan["dia"]), float(plan["total"]), bool(plan["movil"]),
                       int(plan["min_dias"]), float(plan["precio"]), bool(plan["devuelve"]), 1e9 if np.isinf(v("tope_dia_objetivo")) else v("tope_dia_objetivo"),
                       1e9 if np.isinf(v("consistencia")) else v("consistencia"), float(costo_plano), float(plan["retiro_min"]), v("retiro_max"),
                       int(plan["retiro_cada_dias"]), float(plan["reparto"]), float(plan["saldo"]), int(seed))


def resumir(x: np.ndarray, dias_anio: int) -> dict[str, Any]:
    c = x[:, 5] > 0
    return dict(neto12=round(float(x[:, 0].mean())), neto24=round(float(x[:, 1].mean())), p_retiro12=round(float((c & (x[:, 5] <= dias_anio)).mean()), 3),
                p_una12=round(float((c & (x[:, 5] <= dias_anio) & (x[:, 6] == 1)).mean()), 3),
                p_pos24=round(float((x[:, 1] > 0).mean()), 3), evals24=round(float(x[:, 2].mean()), 2), retiros24=round(float(x[:, 4].mean()), 2),
                meses_primer_retiro=round(float(np.median(x[c, 5]) / dias_anio * 12), 1) if c.any() else None)


def evaluar(neto, minimo, nombres: list[str], *, vols=(0.06, 0.08, 0.10, 0.12, 0.15, 0.20), dias_anio: int = 252, costo_plano_1x: float = 0.0,
            caminos: int = 6000, root: Path | None = None, bruto=None) -> dict[str, Any]:
    """Planes × volatilidad anual × media (contraída a la mitad, cero, medida), dos años. Regla fija, la de CRIPTO_PROP_HYRO: se elige por neto a
    12 meses con la media contraída y es APTA si P(primer retiro en 12 meses) >= 0,5 y el neto supera a cero y a la misma cuenta sin ventaja.
    «cero» es neto cero: supone una señal que justo paga sus costos. Con `bruto` (la serie antes de costos) se suma «bruto_cero», la señal que no
    vale nada y pierde el costo. `p_retiro12` cuenta recompras sin límite; `p_una12`, una sola evaluación."""
    p = np.asarray(neto, float); lo = p if minimo is None else np.asarray(minimo, float)
    if not (np.isfinite(p).all() and np.isfinite(lo).all()): raise ValueError("la serie tiene huecos: completar o filtrar antes")
    if len(p) < 200: raise ValueError(f"muy pocos días ({len(p)}): mínimo 200")
    cat = planes(root); mu, sd = float(p.mean()), float(p.std(ddof=1) * np.sqrt(dias_anio)); T = {}
    extra = ()
    if bruto is not None:
        g = np.asarray(bruto, float)
        if len(g) != len(p) or not np.isfinite(g).all() or g.mean() < mu or mu == 0: raise ValueError("la serie bruta no corresponde a la neta")
        extra = (("bruto_cero", (mu - float(g.mean())) / mu),)
    for n in nombres:
        for v in vols:
            k = v / sd
            for medio, f in (("contraida", 0.5), ("cero", 0.0), ("medida", 1.0)) + extra:
                x = correr((p - (1 - f) * mu) * k, np.minimum(lo - (1 - f) * mu, 0.0) * k, cat[n], caminos=caminos, dias=2 * dias_anio, costo_plano=costo_plano_1x * k)
                T[f"{n}|vol{round(v * 100)}|{medio}"] = resumir(x, dias_anio)
    el = max((k for k in T if k.endswith("|contraida")), key=lambda k: T[k]["neto12"]); e, z = T[el], T[el.replace("contraida", "cero")]
    apta = bool(e["p_retiro12"] >= 0.5 and e["neto12"] > max(0, z["neto12"]))
    rentable_propia = bool(mu > 0.0)
    sharpe_1x = round(float(mu * dias_anio / sd), 3) if sd > 0 else 0.0
    if apta:
        v_guia, nota_guia = "APTA_PROP", "Guía positiva para este plan prop; igual validar ejecución y costos reales."
    elif rentable_propia:
        v_guia = "RENTABLE_NO_DESCARTAR"
        nota_guia = "No encaja en esta simulación prop específica, pero TIENE ventaja neta positiva: NO descartar (evaluar capital propio, cartera u otro plan prop)."
    else:
        v_guia, nota_guia = "SIN_VENTAJA_NETA", "Media neta <= 0 en esta serie; revisar costos, ejecución o descartar."
    return dict(dias=len(p), vol_anual_1x=round(sd, 4), minimo_intradia=minimo is not None, elegido=el, apta=apta,
                guia_prop=dict(es_guia=True, rentable_propia=rentable_propia, sharpe_1x=sharpe_1x, veredicto_guia=v_guia, nota_guia=nota_guia), tabla=T)
