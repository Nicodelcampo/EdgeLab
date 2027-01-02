"""Dimensionador de riesgo, frenos de drawdown y boleta diaria para IBKR + Lighter."""
from __future__ import annotations

from typing import Any


def aplicar_freno_drawdown(dd_pata_pct: float) -> float:
    """Escala de riesgo por drawdown de pata: -10% -> 0,5x; -15% -> 0,0x (pausa)."""
    dd = float(dd_pata_pct)
    if dd <= -0.15:
        return 0.0
    if dd <= -0.10:
        return 0.5
    return 1.0


# Todo IBS largo en acciones de EE. UU. es una sola apuesta: en la cola de pérdidas IBS_US2 e IBS_11ETF correlacionan 0,97.
TOPE_RIESGO_IBS = 0.010   # riesgo conjunto (1 ATR20) de todas las patas IBS, como fracción del capital
PATAS_IBS = ("IBS_US2", "IBS_11ETF", "IBS_U20_SECTORES_11ETF", "IBS_NQ", "IBS_DEUIDXEUR_M1")


def limitar_riesgo_ibs(ordenes: list[dict[str, Any]], capital_usd: float, tope: float = 0.010) -> float:
    """Recorta en proporción las órdenes IBS (con `riesgo_usd`) si juntas pasan `tope` del capital. Devuelve el factor aplicado."""
    ibs = [o for o in ordenes if o["pata"] in PATAS_IBS and o.get("riesgo_usd", 0.0) > 0]
    total = sum(o["riesgo_usd"] for o in ibs)
    f = min(1.0, tope * float(capital_usd) / total) if total > 0 else 1.0
    if f < 1.0:
        for o in ibs:
            if "contratos" in o:
                r1 = o["riesgo_usd"] / o["contratos"]
                o["contratos"] = int(o["contratos"] * f + 1e-9)   # hacia abajo: el tope no se pasa por redondeo
                o["riesgo_usd"] = round(r1 * o["contratos"], 2)
            else:
                o["nocional_usd"] = round(o["nocional_usd"] * f, 2)
                o["riesgo_usd"] = round(o["riesgo_usd"] * f, 2)
    return f


def construir_boleta_nucleo3p(
    capital_usd: float,
    modo: str,
    senales: dict[str, Any],
    drawdown_patas: dict[str, float] | None = None,
    tasa_rf: float = 0.0415,
) -> dict[str, Any]:
    """Construye la boleta de asignación sin swap excesivo + remanente en SGOV."""
    cap = float(capital_usd)
    if cap <= 0:
        raise ValueError("capital_usd debe ser positivo")
    m = str(modo).lower().strip()
    if m not in ("etf", "futuros"):
        raise ValueError(f"modo inválido {modo!r}: usar 'etf' o 'futuros'")
    dd_map = drawdown_patas or {}

    f_ibs = aplicar_freno_drawdown(min([dd_map.get(p, 0.0) for p in PATAS_IBS]))   # el peor IBS frena a todos
    f_tmp = aplicar_freno_drawdown(dd_map.get("TEMPORADA_INTL4", 0.0))
    f_cr = aplicar_freno_drawdown(dd_map.get("CRIPTO_COMBO", 0.0))

    cap_ibkr = 0.75 * cap
    cap_cripto = 0.25 * cap * f_cr
    riesgo_ibs_usd = 0.010 * cap * f_ibs
    riesgo_tmp_usd = 0.010 * cap * f_tmp

    ordenes: list[dict[str, Any]] = []
    nocional_etf_usado = 0.0
    advertencias: list[str] = list(senales.get("avisos", []))

    if m == "futuros" and cap < 75000.0:
        advertencias.append("Capital < $75k: granularidad de contratos futuros (M2K/FESX) excede 1R objetivo; considerar --modo etf.")

    # Bloque 1: IBS_US2 (+ blend 50/50 opcional con IBS_U20_SECTORES_11ETF en modo ETF)
    ibs11_map = senales.get("ibs_sectores_11etf") if m == "etf" else None
    peso_pilar_us2 = 0.5 if ibs11_map else 1.0
    for sym, info in senales.get("ibs_us2", {}).items():
        atr = max(float(info.get("atr20", 0.0)), 1e-6)
        px = float(info.get("precio_ref", 0.0))
        activo = info.get("accion") in ("COMPRAR", "MANTENER")
        if m == "etf":
            peso_max_noc = (0.50 * cap_ibkr * 0.50 * peso_pilar_us2) * f_ibs
            noc_teorico = (riesgo_ibs_usd * 0.5 * peso_pilar_us2 / (atr / max(px, 1e-6))) if px > 0 else 0.0
            noc_usd = min(noc_teorico, peso_max_noc) if activo else 0.0
            nocional_etf_usado += noc_usd
            ordenes.append({"pata": "IBS_US2", "instrumento": info["etf"], "accion": info["accion"], "nocional_usd": round(noc_usd, 2), "riesgo_usd": round(noc_usd * atr / px, 2) if px > 0 else 0.0, "swap_esperado": "0% (1x cash)"})
        else:
            # Aproximación micro CME ($0.5/pt MYM, $5/pt M2K)
            mult = 0.5 if sym == "YM" else 5.0
            riesgo_1c = atr * mult
            ctos = int(round((riesgo_ibs_usd * 0.5) / max(riesgo_1c, 1.0))) if activo else 0
            ordenes.append({"pata": "IBS_US2", "instrumento": info["micro"], "accion": info["accion"], "contratos": ctos, "riesgo_1c_usd": round(riesgo_1c, 1), "riesgo_usd": round(ctos * riesgo_1c, 2), "swap_esperado": "0% (implícito en futuro)"})

    if ibs11_map:
        n11 = max(len(ibs11_map), 1)
        for sym, info in ibs11_map.items():
            atr = max(float(info.get("atr20", 0.0)), 1e-6)
            px = float(info.get("precio_ref", 0.0))
            activo = info.get("accion") in ("COMPRAR", "MANTENER")
            peso_max_noc = (0.50 * cap_ibkr * 0.50 / n11) * f_ibs
            noc_teorico = (riesgo_ibs_usd * 0.50 / n11 / (atr / max(px, 1e-6))) if px > 0 else 0.0
            noc_usd = min(noc_teorico, peso_max_noc) if activo else 0.0
            nocional_etf_usado += noc_usd
            ordenes.append({"pata": "IBS_11ETF", "instrumento": info["etf"], "accion": info["accion"], "nocional_usd": round(noc_usd, 2), "riesgo_usd": round(noc_usd * atr / px, 2) if px > 0 else 0.0, "swap_esperado": "0% (1x cash)"})

    f_tope = limitar_riesgo_ibs(ordenes, cap, TOPE_RIESGO_IBS)
    if f_tope < 1.0:
        advertencias.append(f"Riesgo conjunto IBS recortado x{f_tope:.2f} (tope {TOPE_RIESGO_IBS:.1%} del capital).")
        if m == "etf":
            nocional_etf_usado = sum(o.get("nocional_usd", 0.0) for o in ordenes)

    # Bloque 2: TEMPORADA_INTL4
    for inst, info in senales.get("temporada_intl4", {}).items():
        atr = max(float(info.get("atr20", 0.0)), 1e-6)
        px = float(info.get("precio_ref", 0.0))
        activo = info.get("accion") in ("COMPRAR", "MANTENER_LARGO")
        if m == "etf":
            peso_max_noc = (0.50 * cap_ibkr * 0.25) * f_tmp  # 4 ETFs reparten hasta 50% de caja IBKR
            noc_teorico = (riesgo_tmp_usd * 0.25 / (atr / max(px, 1e-6))) if px > 0 else 0.0
            noc_usd = min(noc_teorico, peso_max_noc) if activo else 0.0
            nocional_etf_usado += noc_usd
            ordenes.append({"pata": "TEMPORADA_INTL4", "instrumento": info["etf"], "accion": info["accion"], "nocional_usd": round(noc_usd, 2), "swap_esperado": "0% (1x cash)"})
        else:
            ordenes.append({"pata": "TEMPORADA_INTL4", "instrumento": info["futuro"], "accion": info["accion"], "contratos": 1 if (activo and cap >= 75000.0) else 0, "swap_esperado": "0% (futuro)"})

    sgov_usd = max(cap_ibkr - nocional_etf_usado, 0.0) if m == "etf" else 0.85 * cap_ibkr
    ordenes.append({"pata": "CAJA_TBILLS", "instrumento": "SGOV / BIL (IBKR)", "accion": "MANTENER", "nocional_usd": round(sgov_usd, 2), "swap_esperado": f"+{tasa_rf*100:.2f}%/año"})

    detalle = (senales.get("cripto_combo") or {}).get("pesos")
    ordenes.append({"pata": "CRIPTO_COMBO", "instrumento": "Lighter / Binance USDT-M", "accion": "CAJA_DE_LA_PATA" if detalle else "MANTENER_NEUTRAL", "nocional_usd": round(cap_cripto, 2), "swap_esperado": "~0% (funding neutral 50/50)"})
    for sym, w in (detalle or {}).items():      # sólo en vivo: posiciones por moneda dentro de esa caja
        ordenes.append({"pata": "CRIPTO_COMBO", "instrumento": sym, "accion": "LARGO" if w > 0 else "CORTO", "nocional_usd": round(abs(w) * cap_cripto, 2), "swap_esperado": f"peso {w:+.1%}"})
    # XS_TAKER_FLOW_7D_DB: PISTA con peso 0 (DESC q 0,135; HOLDOUT p 0,093 a 0 pb y 0,127 a 10 pb). Se lista para seguimiento.
    taker_info = senales.get("cripto_taker_7d") or {}
    for lado, clave in (("LARGO", "longs"), ("CORTO", "shorts")):
        for item in taker_info.get(clave, []):
            ordenes.append({"pata": "CRIPTO_TAKER_7D", "instrumento": item["sym"], "accion": f"{lado} en papel (flow {item['flow_7d']:+.2f})", "nocional_usd": 0.0, "swap_esperado": "pista, peso 0"})

    # RUPTURA_NY: pista en papel, sin dinero. El nocional es el que llevaría la mitad del riesgo del combo, repartido entre BTC y ETH.
    rup = senales.get("ruptura_ny")
    if rup:
        from .ruptura_ny import PESO_VS_COMBO
        for sym, u in rup["umbrales"].items():
            ordenes.append({"pata": "RUPTURA_NY", "instrumento": sym, "accion": "en papel: ver umbrales" if u else "SIN_DATO", "nocional_usd": 0.0, "swap_esperado": f"pista, peso 0 (en papel ${cap_cripto * PESO_VS_COMBO / 2:,.0f})"})

    # DEVUELVE_CIERRE: pista en papel, sin dinero. Comparte días y riesgo con PÁNICO: no es una apuesta separada.
    dev = senales.get("devuelve_cierre")
    if dev:
        from .devuelve_cierre import INDICES
        for s, q in dev["senal"].items():
            ordenes.append({"pata": "DEVUELVE_CIERRE", "instrumento": INDICES[s], "accion": q["accion"] if q["accion"] in ("NADA", "SIN_DATO") else f"{q['accion']} en papel", "nocional_usd": 0.0, "swap_esperado": "pista, peso 0"})

    return {
        "fecha": senales["fecha"],
        "capital_usd": cap,
        "modo": m,
        "cap_ibkr_usd": round(cap_ibkr, 2),
        "cap_cripto_usd": round(cap_cripto, 2),
        "sgov_tbills_usd": round(sgov_usd, 2),
        "frenos_dd": {"IBS_US2": f_ibs, "TEMPORADA_INTL4": f_tmp, "CRIPTO_COMBO": f_cr},
        "advertencias": advertencias,
        "ordenes": ordenes,
        "ruptura_ny": rup,
        "devuelve_cierre": dev,
    }


def formatear_boleta_md(boleta: dict[str, Any]) -> str:
    L = [
        f"# Boleta Operativa Núcleo 3P — {boleta['fecha']} (`{boleta['modo'].upper()}`, `${boleta['capital_usd']:,.0f}`)",
        "",
        f"- **Asignación cuentas:** IBKR `${boleta['cap_ibkr_usd']:,.0f}` (en `SGOV`: **`${boleta['sgov_tbills_usd']:,.0f}`**) | Cripto Post-Only `${boleta['cap_cripto_usd']:,.0f}`.",
        f"- **Frenos DD activos:** `{boleta['frenos_dd']}`.",
    ]
    for av in boleta["advertencias"]:
        L.append(f"- **AVISO:** {av}")
    L += ["", "| Pata | Instrumento | Acción | Tamaño (`USD` o Contratos) | Financiamiento |", "|---|---|---|---:|---|"]
    for o in boleta["ordenes"]:
        tam = f"${o['nocional_usd']:,.2f}" if "nocional_usd" in o else f"{o['contratos']} ctos (1c=${o.get('riesgo_1c_usd', '-')})"
        L.append(f"| {o['pata']} | **{o['instrumento']}** | {o['accion']} | {tam} | {o['swap_esperado']} |")
    rup = boleta.get("ruptura_ny")
    if rup and any(rup["umbrales"].values()):
        U = {s: u for s, u in rup["umbrales"].items() if u}
        L += ["", "## Ruptura de Nueva York (sólo papel)", "",
              "Mirar sólo a estas horas en punto: comprar en la primera en que la suba desde las 09:30 NY supere el umbral, una vez por día. Salir a las 17:00 NY, o antes si una vela de 15 minutos cierra por debajo del precio de las 09:30.", "",
              "| Hora NY | " + " | ".join(f"{s} ({u['sesion']})" for s, u in U.items()) + " |", "|---|" + "---:|" * len(U)]
        L += [f"| {h} | " + " | ".join(f"+{u['suba_pct'][h]:.2f} %" for u in U.values()) + " |" for h in next(iter(U.values()))["suba_pct"]]
        L += [""] + [f"- {r['dia']} {r['simbolo']}: " + ("sin entrada" if r["estado"] == "SIN_ENTRADA" else f"entró {r['entrada']} a {r['precio_entrada']:,.2f}, salió {r['salida']} a {r['precio_salida']:,.2f} ({r['motivo']})") for r in rup["cerrados"]]
    dev = boleta.get("devuelve_cierre")
    if dev:
        marca = {True: "sí", False: "no", None: "sin dato"}
        L += ["", "## Devolución del cierre (sólo papel)", "",
              f"Señal del {dev['sesion']} para la próxima sesión: entrar a las 09:31 NY y salir a las 15:55 NY. No operar si ese día cierra temprano.", "",
              "| Índice | Movimiento del cierre (ATR) | Acción | Día de PÁNICO |", "|---|---:|---|---|"]
        L += [f"| {s} | {'-' if q['movimiento_atr'] is None else format(q['movimiento_atr'], '+.2f')} | {q['accion']} | {marca[q['panico']]} |" for s, q in dev["senal"].items()]
        texto = {"SIN_ENTRADA": "sin entrada", "SIN_DATO": "había señal, pero faltó el precio o el día cerró temprano"}
        L += [""] + [f"- {r['dia']} {r['indice']}: " + (texto[r["estado"]] if r["estado"] in texto else f"{r['lado'].lower()}, entró a {r['precio_entrada']:,.2f}, salió a {r['precio_salida']:,.2f}, pánico: {marca[r['panico']]}") for r in dev["cerrados"]]
    return "\n".join(L) + "\n"
