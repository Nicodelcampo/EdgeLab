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


def _aplicar_choques(p_base: np.ndarray, lo_base: np.ndarray, frac_dias: float, mult: float, drag: float, rng: np.random.Generator | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Aplica choques de deslizamiento/gap sobre la cola peor (`frac_dias` de días activos) + fricción extra diaria."""
    p_s = p_base.copy()
    lo_s = lo_base.copy()
    act = (p_base != 0.0) | (lo_base != 0.0)
    neg_idx = np.flatnonzero(act & ((p_base < 0.0) | (lo_base < 0.0)))
    if len(neg_idx) > 0 and frac_dias > 0.0 and mult > 1.0:
        n_shocks = max(1, int(round(frac_dias * int(act.sum()))))
        n_shocks = min(n_shocks, len(neg_idx))
        # Ordenar por peor excursión intradía/diaria para estresar realmente la cola (no días de ruido).
        order = np.argsort(lo_base[neg_idx], kind="stable")
        chosen = neg_idx[order[:n_shocks]]
        p_s[chosen] = np.where(p_s[chosen] < 0.0, p_s[chosen] * mult, p_s[chosen])
        lo_s[chosen] = np.minimum(lo_s[chosen] * mult, p_s[chosen])
    if drag > 0.0:
        p_s[act] -= drag
        lo_s[act] = np.minimum(lo_s[act] - drag, p_s[act])
    return p_s, np.minimum(np.minimum(lo_s, p_s), 0.0)


def estres_ejecucion(neto, minimo, plan: dict[str, Any], *, vol_anual: float | None = None, dias_anio: int = 252,
                     costo_plano_1x: float = 0.0, caminos: int = 6000, seed: int = 11) -> dict[str, Any]:
    """Estrés consultivo de brecha backtest→vivo para cuentas prop (noticias que atraviesan stops, slippage y decaimiento).

    Nunca descarta una estrategia rentable: devuelve métricas de cola, factor de tamaño seguro ante choque 2× y DLL sugerido."""
    p = np.asarray(neto, float)
    lo = p if minimo is None else np.asarray(minimo, float)
    if not (np.isfinite(p).all() and np.isfinite(lo).all()):
        raise ValueError("la serie tiene huecos: completar o filtrar antes")
    if len(p) < 50:
        raise ValueError(f"muy pocos días ({len(p)}): mínimo 50")
    mu = float(p.mean())
    sd_dia = float(p.std(ddof=1)) if len(p) > 1 else 0.0
    sd_anual = sd_dia * float(np.sqrt(dias_anio))
    k = float(vol_anual / sd_anual) if (vol_anual is not None and sd_anual > 0.0) else 1.0
    p_05 = (p - 0.5 * mu) * k
    lo_05 = np.minimum(lo - 0.5 * mu, 0.0) * k
    p_035 = (p - 0.65 * mu) * k
    lo_035 = np.minimum(lo - 0.65 * mu, 0.0) * k
    drag = max(0.05 * sd_dia, 0.0002) * k

    rng = np.random.default_rng(seed + 101)
    p_x2, lo_x2 = _aplicar_choques(p_05, lo_05, 0.02, 2.0, 0.0, rng)
    p_sl, lo_sl = _aplicar_choques(p_05, lo_05, 0.02, 2.0, drag, np.random.default_rng(seed + 101))
    p_x3, lo_x3 = _aplicar_choques(p_035, lo_035, 0.01, 3.0, drag, np.random.default_rng(seed + 202))

    escenarios = {}
    for nombre, ps, ls in (
        ("BASE_05X", p_05, lo_05),
        ("SLIP_NOTICIA_X2", p_x2, lo_x2),
        ("SLIP_Y_LATENCIA", p_sl, lo_sl),
        ("GAP_EXTREMO_X3_DECAIMIENTO", p_x3, lo_x3),
    ):
        x = correr(ps, ls, plan, caminos=caminos, dias=2 * dias_anio, costo_plano=costo_plano_1x * k, seed=seed)
        escenarios[nombre] = resumir(x, dias_anio)

    dia = float(plan["dia"])
    peor_lo_base = float(lo_05.min())
    peor_lo_x2 = peor_lo_base * 2.0
    factor_seguro = min(1.0, (0.80 * dia) / max(abs(peor_lo_base) * 2.0, 1e-9))
    dll_sugerido = 0.70 * dia

    b = escenarios["BASE_05X"]
    s2 = escenarios["SLIP_NOTICIA_X2"]
    sl = escenarios["SLIP_Y_LATENCIA"]
    if abs(peor_lo_x2) >= dia or (s2["evals24"] > b["evals24"] * 1.5 and s2["neto12"] <= 0):
        veredicto = "VULNERABLE_A_BREACH_NOTICIA"
        nota = "Un choque 2× en stop cruza el límite diario prop: reducir tamaño, usar Stop-Market en servidor y DLL interno."
    elif sl["neto12"] <= 0 and b["neto12"] > 0:
        veredicto = "FRAGIL_A_SLIPPAGE"
        nota = "Sensible a fricción extra de ejecución: vigilar spreads, blackout de noticias y demoras antes de escalar."
    else:
        veredicto = "ROBUSTA_A_COLAS"
        nota = "Soporta choques 2× y fricción extra manteniendo control; conservar DLL interno 30% adentro del límite prop."

    return dict(
        es_guia=True,
        escala_aplicada=round(k, 4),
        peor_lo_base=round(peor_lo_base, 4),
        peor_lo_shock_x2=round(peor_lo_x2, 4),
        limite_dia_prop=dia,
        factor_tamano_seguro_x2=round(float(factor_seguro), 3),
        dll_broker_sugerido=round(float(dll_sugerido), 4),
        veredicto_estres=veredicto,
        nota_estres=nota,
        escenarios=escenarios,
    )


def _sim_capital_propio(p: np.ndarray, lo: np.ndarray, *, capital: float, caminos: int, dias: int, bloque: int,
                        shock_cisne: float, rng: np.random.Generator) -> dict[str, Any]:
    """Bootstrap por bloques vectorizado para cuenta propia sin reglas prop (equity compuesta + DD intradía)."""
    L = len(p)
    n_blocks = (dias + bloque - 1) // bloque
    starts = rng.integers(0, L, size=(caminos, n_blocks))
    offsets = np.arange(bloque)
    idx = (starts[:, :, None] + offsets[None, None, :]).reshape(caminos, n_blocks * bloque)[:, :dias] % L
    rp = p[idx].copy()
    rlo = np.minimum(np.minimum(lo[idx], rp), 0.0)
    if shock_cisne > 0.0:
        shock_days = rng.integers(0, dias, size=caminos)
        rows = np.arange(caminos)
        rp[rows, shock_days] = np.minimum(rp[rows, shock_days], -shock_cisne)
        rlo[rows, shock_days] = np.minimum(rlo[rows, shock_days], -shock_cisne)

    mult = np.maximum(1.0 + rp, 1e-6)
    eq_after = np.cumprod(mult, axis=1)
    eq_prev = np.empty_like(eq_after)
    eq_prev[:, 0] = 1.0
    eq_prev[:, 1:] = eq_after[:, :-1]
    peak_prev = np.maximum.accumulate(eq_prev, axis=1)
    eq_lo = eq_prev * np.maximum(1.0 + rlo, 0.0)
    peak_all = np.maximum(peak_prev, eq_after)
    dd_close = 1.0 - eq_after / peak_all
    dd_lo = 1.0 - eq_lo / peak_prev
    max_dd = np.maximum(dd_close.max(axis=1), dd_lo.max(axis=1))
    eq_end = eq_after[:, -1]

    return dict(
        capital_final_mediano=round(float(np.median(eq_end) * capital)),
        neto24_medio_usd=round(float((eq_end.mean() - 1.0) * capital)),
        max_dd_mediano_pct=round(float(np.median(max_dd)), 4),
        max_dd_p95_pct=round(float(np.quantile(max_dd, 0.95)), 4),
        p_dd_gt_15=round(float((max_dd >= 0.15).mean()), 3),
        p_dd_gt_25=round(float((max_dd >= 0.25).mean()), 3),
        p_positivo_24m=round(float((eq_end > 1.0).mean()), 3),
    )


def estres_capital_propio(neto, minimo=None, *, capital: float = 100_000.0, vol_anual: float | None = None,
                          dias_anio: int = 252, caminos: int = 4000, bloque: int = 10, shock_cisne_pct: float = 0.15,
                          seed: int = 11) -> dict[str, Any]:
    """Estrés consultivo para cuenta de capital propio swing ($100K por defecto): gaps overnight, correlación/decaimiento y Cisne Negro."""
    p = np.asarray(neto, float)
    lo = p if minimo is None else np.asarray(minimo, float)
    if not (np.isfinite(p).all() and np.isfinite(lo).all()):
        raise ValueError("la serie tiene huecos: completar o filtrar antes")
    if len(p) < 50:
        raise ValueError(f"muy pocos días ({len(p)}): mínimo 50")
    mu = float(p.mean())
    sd_dia = float(p.std(ddof=1)) if len(p) > 1 else 0.0
    sd_anual = sd_dia * float(np.sqrt(dias_anio))
    k = float(vol_anual / sd_anual) if (vol_anual is not None and sd_anual > 0.0) else 1.0
    p_05 = (p - 0.5 * mu) * k
    lo_05 = np.minimum(lo - 0.5 * mu, 0.0) * k
    p_035 = (p - 0.65 * mu) * k
    lo_035 = np.minimum(lo - 0.65 * mu, 0.0) * k
    drag = max(0.03 * sd_dia, 0.0001) * k

    p_gap, lo_gap = _aplicar_choques(p_05, lo_05, 0.015, 2.5, drag, np.random.default_rng(seed + 303))
    p_cor, lo_cor = _aplicar_choques(p_035, lo_035, 0.02, 2.5, drag, np.random.default_rng(seed + 404))

    dias = 2 * dias_anio
    escenarios = {
        "BASE_05X": _sim_capital_propio(p_05, lo_05, capital=capital, caminos=caminos, dias=dias, bloque=bloque, shock_cisne=0.0, rng=np.random.default_rng(seed + 1)),
        "GAP_OVER_X25": _sim_capital_propio(p_gap, lo_gap, capital=capital, caminos=caminos, dias=dias, bloque=bloque, shock_cisne=0.0, rng=np.random.default_rng(seed + 2)),
        "CORRELACION_Y_DECAIMIENTO": _sim_capital_propio(p_cor, lo_cor, capital=capital, caminos=caminos, dias=dias, bloque=bloque, shock_cisne=0.0, rng=np.random.default_rng(seed + 3)),
        "CISNE_NEGRO_UNICO": _sim_capital_propio(p_05, lo_05, capital=capital, caminos=caminos, dias=dias, bloque=bloque, shock_cisne=shock_cisne_pct, rng=np.random.default_rng(seed + 4)),
    }

    dd95_gap = escenarios["GAP_OVER_X25"]["max_dd_p95_pct"]
    factor_dd20 = min(1.0, 0.20 / max(dd95_gap, 1e-9))
    if dd95_gap > 0.30:
        veredicto = "REVISAR_COLA_Y_PESOS"
        nota = "DD p95 bajo gaps > 30%: reducir exposición neta equity, sumar no-correlación y sostener SGOV/Excess Liquidity >= 60%."
    elif dd95_gap > 0.20:
        veredicto = "REDUCIR_APALANCAMIENTO"
        nota = "DD p95 bajo gaps entre 20% y 30%: escalar tamaño por factor_tamano_max_dd20 para acotar pérdida de cola."
    else:
        veredicto = "SOLIDA_CAPITAL_PROPIO"
        nota = "DD p95 bajo gaps <= 20%; mantener frenos globales (-10% mitad / -18% pausa) y techos por bloque."

    return dict(
        es_guia=True,
        capital=round(float(capital)),
        escala_aplicada=round(k, 4),
        shock_cisne_pct=round(float(shock_cisne_pct), 4),
        perdida_cisne_usd=round(float(capital * shock_cisne_pct)),
        peor_dia_base_pct=round(float(lo_05.min()), 4),
        peor_dia_gap_x25_pct=round(float(lo_gap.min()), 4),
        factor_tamano_max_dd20=round(float(factor_dd20), 3),
        freno_mitad_usd=round(float(capital * 0.10)),
        freno_pausa_usd=round(float(capital * 0.18)),
        veredicto_propio=veredicto,
        nota_propio=nota,
        escenarios=escenarios,
    )
