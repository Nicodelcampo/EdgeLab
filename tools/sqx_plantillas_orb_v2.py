#!/usr/bin/env python3
"""Fábrica SQX, tanda ORB-V2 (2026-12-01): 48 estrategias de 5 familias estructurales (K01–K05).

Reusa los bloques XML verificados de `sqx_plantillas.py` y `sqx_plantillas_t4.py`, con:
  - piso de riesgo estructural >= 0.70 * ATR(20) de D1 cerrado (`Chart 1, Shift1`),
  - salida fija al cierre nativo de cada clase (sin TPs técnicos tempranos),
  - aperturas nativas en reloj EST+07 (`desfase = 7`): EQ 09:30 NY, MET 08:20 NY,
    ENE 09:00 NY, FX 03:00 NY.
  - causalidad estricta: D1 siempre `Shift1`, M1 lectura `Close[1]` o `Open[0]`.

Uso:
  python tools/sqx_plantillas_orb_v2.py <FAM|TODAS> <carpeta .sqx relativa o absoluta> [NULO_]
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sqx_plantillas import (  # noqa: E402
    _o,
    _vars_base,
    asignar,
    atr,
    booleano,
    cerrar,
    empaquetar,
    entrar_mercado,
    estrategia,
    no,
    no_posicion,
    num,
    op2,
    posicion,
    precio,
    regla,
    var_bool,
    var_num,
    y,
)
from sqx_plantillas_t4 import V, _h, entre, hora_es, minuto_mayor, stop_atr, tiempo  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/research/fabrica_sqx_20261130/PLAN_ORB_V2.csv"

# (hora_open, min_open, hora_eval30, min_eval30, hora_sal, min_sal, hora_borrar) en hora NY
_PERFILES = {
    "EQ": (9, 30, 10, 0, 15, 55, 8),
    "MET": (8, 20, 8, 50, 16, 30, 7),
    "ENE": (9, 0, 9, 30, 16, 30, 8),
    "FX": (3, 0, 3, 30, 16, 30, 2),
}

VENTANA_INST = {
    "NQ": _PERFILES["EQ"],
    "ES": _PERFILES["EQ"],
    "YM": _PERFILES["EQ"],
    "RTY": _PERFILES["EQ"],
    "GC": _PERFILES["MET"],
    "SI": _PERFILES["MET"],
    "HG": _PERFILES["MET"],
    "CL": _PERFILES["ENE"],
    "NG": _PERFILES["ENE"],
    "EURUSD": _PERFILES["FX"],
    "GBPUSD": _PERFILES["FX"],
    "USDJPY": _PERFILES["FX"],
}


def _ventana_vars(inst: str, desfase: int) -> tuple[dict, list]:
    h_op, m_op, h_ev, m_ev, h_sa, m_sa, h_bo = VENTANA_INST[inst]
    info = {
        "h_op": _h(h_op, desfase),
        "m_op_lo": m_op - 1,
        "h_ev": _h(h_ev, desfase),
        "m_ev_lo": m_ev - 1,
        "h_sa": _h(h_sa, desfase),
        "m_sa_lo": m_sa - 1,
        "h_bo": _h(h_bo, desfase),
    }
    vs = [
        V("Ref", 0.0),
        V("RefHoy", "false", "boolean", "ParamTypeBoolean"),
        V("Evaluada", "false", "boolean", "ParamTypeBoolean"),
        V("HoraBorrar", info["h_bo"]),
        V("HoraOpen", info["h_op"]),
        V("MinOpenLo", info["m_op_lo"]),
        V("HoraEval", info["h_ev"]),
        V("MinEvalLo", info["m_ev_lo"]),
        V("HoraSalida", info["h_sa"]),
        V("MinSalidaLo", info["m_sa_lo"]),
    ]
    return info, vs


def _reglas_base(nombre_stop_var: str):
    """Reglas comunes de ciclo diario: limpiar marcas, capturar apertura nativa, cerrar al fin de sesión."""
    borrar = regla(
        "Borrar marcas",
        hora_es("HoraBorrar"),
        asignar("RefHoy", "boolean", booleano("Falso")) + asignar("Evaluada", "boolean", booleano("Falso")),
    )
    guardar = regla(
        "Guardar apertura",
        y(hora_es("HoraOpen"), minuto_mayor("MinOpenLo"), no(var_bool("RefHoy"))),
        asignar("Ref", "double", precio("Open", 0, "Shift0")) + asignar("RefHoy", "boolean", booleano("Verdadero")),
    )
    v_salida = y(hora_es("HoraSalida"), minuto_mayor("MinSalidaLo"))
    sal_l = regla("Long exit", y(v_salida, posicion(1)), cerrar(1))
    sal_s = regla("Short exit", y(v_salida, posicion(-1)), cerrar(-1))
    return borrar, guardar, sal_l, sal_s


def _eval_ventana():
    return y(hora_es("HoraEval"), minuto_mayor("MinEvalLo"), var_bool("RefHoy"), no(var_bool("Evaluada")), no_posicion())


def _consumir_eval():
    return regla(
        "Consumir",
        y(hora_es("HoraEval"), minuto_mayor("MinEvalLo"), var_bool("RefHoy")),
        asignar("Evaluada", "boolean", booleano("Verdadero")),
    )


def _drive_orb(nombre: str, inst: str, celda: dict, desfase: int, con_compresion: bool = False):
    _, vs_win = _ventana_vars(inst, desfase)
    borrar, guardar, sal_l, sal_s = _reglas_base("MultStopORB")
    ventana = _eval_ventana()
    mov = op2("Minus", precio("Close", 0, "Shift1"), var_num("Ref"))
    sube = op2("IsGreater", mov, op2("Multiplication", num("UmbralU"), atr(1, "PeriodoATR", "Shift1")))
    baja = op2("IsLower", mov, op2("Multiplication", num("MenosU"), atr(1, "PeriodoATR", "Shift1")))
    if con_compresion:
        comp = op2("IsLower", atr(1, "PeriodoATR5", "Shift1"), op2("Multiplication", num("UmbralComp"), atr(1, "PeriodoATR", "Shift1")))
        cond_l = y(ventana, sube, comp)
        cond_s = y(ventana, baja, comp)
    else:
        cond_l = y(ventana, sube)
        cond_s = y(ventana, baja)

    reglas = [
        borrar,
        guardar,
        regla("Long entry", cond_l, entrar_mercado(1, stop_atr(1, "MultStopORB"))),
        regla("Short entry", cond_s, entrar_mercado(-1, stop_atr(-1, "MultStopORB"))),
        _consumir_eval(),
        sal_l,
        sal_s,
    ]
    variables = _vars_base() + vs_win + [
        V("MultStopORB", celda["stop"]),
        V("UmbralU", celda["u"]),
        V("MenosU", -float(celda["u"])),
    ]
    if con_compresion:
        variables += [V("PeriodoATR5", 5, "int", "ParamTypePeriod"), V("UmbralComp", celda["comp"])]
    return estrategia(nombre, reglas, variables, charts=2)


def k01(nombre, inst, celda, desfase):
    """K01: Open Drive 30m estructural sin filtro extra, SL = 0.75*ATR20 D1[1], salida al cierre nativo."""
    return _drive_orb(nombre, inst, celda, desfase, con_compresion=False)


def k02(nombre, inst, celda, desfase):
    """K02: Open Drive 30m condicionado a compresión semanal ATR5_D1[1] < comp*ATR20_D1[1]."""
    return _drive_orb(nombre, inst, celda, desfase, con_compresion=True)


def k03(nombre, inst, celda, desfase):
    """K03: Ruptura intradía Dual-Thrust `Open ± k*ATR20_D1[1]` en ventana horaria lineal EST+07."""
    info, vs_win = _ventana_vars(inst, desfase)
    h_op, m_op, _, _, h_sa, m_sa, _ = VENTANA_INST[inst]
    ini = divmod(h_op * 60 + m_op + 60, 60)                            # apertura + 1 h
    fin = divmod(h_sa * 60 + m_sa - 120, 60)                           # cierre − 2 h
    borrar, guardar, sal_l, sal_s = _reglas_base("MultStopORB")
    # 2026-12-01 (Claude, integridad antes de leer P&L): la ventana declarada es «apertura + 1 h → cierre − 2 h»; la versión anterior
    # usaba hora de evaluación → hora de salida sin minutos (entraba en el oro a las 08:21 y hasta las 15:59). Ahora:
    # EQ 10:30–13:54, metales 09:20–14:29, energía 10:00–14:29, FX 04:00–14:29 (NY).
    h = tiempo("BarHour", 0, "Shift0"); mi = tiempo("BarMinute", 0, "Shift0")
    en_horas = _o(y(op2("Equals", h, num("HoraIni")), op2("IsGreater", mi, num("MinIniLo"))),
                  y(op2("IsGreater", h, num("HoraIni")), op2("IsLower", h, num("HoraFin"))),
                  y(op2("Equals", h, num("HoraFin")), op2("IsLower", mi, num("MinFin"))))
    ventana = y(en_horas, var_bool("RefHoy"), no(var_bool("Evaluada")), no_posicion())
    mov = op2("Minus", precio("Close", 0, "Shift1"), var_num("Ref"))
    sube = op2("IsGreater", mov, op2("Multiplication", num("UmbralK"), atr(1, "PeriodoATR", "Shift1")))
    baja = op2("IsLower", mov, op2("Multiplication", num("MenosK"), atr(1, "PeriodoATR", "Shift1")))
    marca = asignar("Evaluada", "boolean", booleano("Verdadero"))
    reglas = [
        borrar,
        guardar,
        regla("Long breakout", y(ventana, sube), entrar_mercado(1, stop_atr(1, "MultStopORB")) + marca),
        regla("Short breakout", y(ventana, baja), entrar_mercado(-1, stop_atr(-1, "MultStopORB")) + marca),
        sal_l,
        sal_s,
    ]
    variables = _vars_base() + vs_win + [
        V("MultStopORB", celda["stop"]),
        V("UmbralK", celda["k"]),
        V("MenosK", -float(celda["k"])),
        V("HoraIni", _h(ini[0], desfase)), V("MinIniLo", ini[1] - 1),
        V("HoraFin", _h(fin[0], desfase)), V("MinFin", fin[1]),
    ]
    return estrategia(nombre, reglas, variables, charts=2)


def k04(nombre, inst, celda, desfase):
    """K04: Impulso 30m alineado con el gap causal `Open_ses - Close_D1[1]` >= g*ATR20_D1[1]."""
    _, vs_win = _ventana_vars(inst, desfase)
    borrar, guardar, sal_l, sal_s = _reglas_base("MultStopORB")
    ventana = _eval_ventana()
    gap = op2("Minus", var_num("Ref"), precio("Close", 1, "Shift1"))
    mov = op2("Minus", precio("Close", 0, "Shift1"), var_num("Ref"))
    gap_pos = op2("IsGreater", gap, op2("Multiplication", num("UmbralGap"), atr(1, "PeriodoATR", "Shift1")))
    gap_neg = op2("IsLower", gap, op2("Multiplication", num("MenosGap"), atr(1, "PeriodoATR", "Shift1")))
    imp_pos = op2("IsGreater", mov, op2("Multiplication", num("UmbralU"), atr(1, "PeriodoATR", "Shift1")))
    imp_neg = op2("IsLower", mov, op2("Multiplication", num("MenosU"), atr(1, "PeriodoATR", "Shift1")))
    reglas = [
        borrar,
        guardar,
        regla("Long gap drive", y(ventana, gap_pos, imp_pos), entrar_mercado(1, stop_atr(1, "MultStopORB"))),
        regla("Short gap drive", y(ventana, gap_neg, imp_neg), entrar_mercado(-1, stop_atr(-1, "MultStopORB"))),
        _consumir_eval(),
        sal_l,
        sal_s,
    ]
    variables = _vars_base() + vs_win + [
        V("MultStopORB", celda["stop"]),
        V("UmbralGap", celda["g"]),
        V("MenosGap", -float(celda["g"])),
        V("UmbralU", celda["u"]),
        V("MenosU", -float(celda["u"])),
    ]
    return estrategia(nombre, reglas, variables, charts=2)


def k05(nombre, inst, celda, desfase):
    """K05: Fade a +30m cuando la extensión desde el cierre D1[1] supera ±ext*ATR20_D1[1]."""
    _, vs_win = _ventana_vars(inst, desfase)
    borrar, guardar, sal_l, sal_s = _reglas_base("MultStopORB")
    ventana = _eval_ventana()
    ext = op2("Minus", precio("Close", 0, "Shift1"), precio("Close", 1, "Shift1"))
    sobre_ext = op2("IsGreater", ext, op2("Multiplication", num("UmbralExt"), atr(1, "PeriodoATR", "Shift1")))
    bajo_ext = op2("IsLower", ext, op2("Multiplication", num("MenosExt"), atr(1, "PeriodoATR", "Shift1")))
    reglas = [
        borrar,
        guardar,
        regla("Short fade ext", y(ventana, sobre_ext), entrar_mercado(-1, stop_atr(-1, "MultStopORB"))),
        regla("Long fade ext", y(ventana, bajo_ext), entrar_mercado(1, stop_atr(1, "MultStopORB"))),
        _consumir_eval(),
        sal_l,
        sal_s,
    ]
    variables = _vars_base() + vs_win + [
        V("MultStopORB", celda["stop"]),
        V("UmbralExt", celda["ext"]),
        V("MenosExt", -float(celda["ext"])),
    ]
    return estrategia(nombre, reglas, variables, charts=2)


FAMILIAS = {"K01": k01, "K02": k02, "K03": k03, "K04": k04, "K05": k05}


def main(argv=None) -> int:
    a = argv if argv is not None else sys.argv[1:]
    if len(a) < 2:
        print("Uso: python tools/sqx_plantillas_orb_v2.py <FAM|TODAS> <carpeta_salida> [NULO_]")
        return 1
    fam_arg, out_raw = a[0].upper(), a[1]
    pre = a[2] if len(a) > 2 else ""
    out_base = Path(out_raw)
    filas = list(csv.DictReader(open(PLAN, encoding="utf-8")))
    fams = list(FAMILIAS.keys()) if fam_arg == "TODAS" else [fam_arg]
    for r in filas:
        if r["familia"] not in fams:
            continue
        fam = r["familia"]
        dest = (out_base / fam) if fam_arg == "TODAS" else out_base
        xml = FAMILIAS[fam](pre + r["estrategia"], r["instrumento"], json.loads(r["celda"]), 7)
        empaquetar(xml, dest / f"{pre}{r['estrategia']}.sqx")
        print("escrita", pre + r["estrategia"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
