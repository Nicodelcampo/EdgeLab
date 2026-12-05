#!/usr/bin/env python3
"""Fábrica SQX, tanda 5 (ADENDA_V5, 2026-12-01): propuesta de Antigravity (PROPUESTA_TANDA_5_ANTIGRAVITY.md) en lo ejecutable con los datos
de SQX. 27 estrategias de 6 familias (J01–J06). Reusa los bloques verificados de las tandas 1–4.

Novedad: horario de verano EXACTO con bloques de fecha (sin aproximar por mes, como F15 en T4):
  - EE. UU. (NY): de 2.º domingo de marzo a 1.er domingo de noviembre → mes 4–10, o marzo con (día − día_semana) ≥ 8, o noviembre con
    (día − día_semana) ≤ 0. (día − día_semana) = fecha del domingo más reciente (domingo = 0 en SQX).
  - Reino Unido (BST): del último domingo de marzo al último de octubre → mes 4–9, o marzo con (día − día_semana) ≥ 25, u octubre con
    (día − día_semana) ≤ 24.
  La fecha de los datos (NY + 7 h) cambia a las 17:00 NY: el día del cambio de hora queda corrido unas horas (declarado).

  python tools/sqx_plantillas_t5.py <FAM> <carpeta .sqx> [NULO_]
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sqx_plantillas import (num, precio, op2, no, y, posicion, no_posicion, entrar_mercado, cerrar, var_num, var_bool,  # noqa: E402
                            asignar, booleano, regla, estrategia, empaquetar, _vars_base, _o)
from sqx_plantillas_t4 import tiempo, hora_es, minuto_mayor, entre, stop_atr, V, _ventana_globex, _compresion, _h  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/research/fabrica_sqx_20261130/PLAN_T5.csv"


# ------------------------------------------------------------------------------------------------- horario de verano exacto
def _dom_menos_dow():
    return op2("Minus", tiempo("BarDayOfMonth", 0, "Shift0"), tiempo("BarDayOfWeek", 0, "Shift0"))


def dst_eeuu():
    mes = tiempo("BarMonth", 0, "Shift0")
    return _o(entre(mes, "K3", "K11"),
              y(op2("Equals", mes, num("K3")), op2("IsGreater", _dom_menos_dow(), num("K7"))),
              y(op2("Equals", mes, num("K11")), op2("IsLower", _dom_menos_dow(), num("K1"))))


def bst_uk():
    mes = tiempo("BarMonth", 0, "Shift0")
    return _o(entre(mes, "K3", "K10"),
              y(op2("Equals", mes, num("K3")), op2("IsGreater", _dom_menos_dow(), num("K24"))),
              y(op2("Equals", mes, num("K10")), op2("IsLower", _dom_menos_dow(), num("K25"))))


VARS_DST = [V(f"K{i}", i) for i in (1, 3, 7, 10, 11, 24, 25)]


def _gotobi(dias_var):
    dom = tiempo("BarDayOfMonth", 0, "Shift0")
    return _o(*[op2("Equals", dom, num(d)) for d in dias_var])


def _hora_jst(hora_jst, var_edt, var_est):
    """Hora de los datos (NY + 7) de una hora de Tokio: JST = datos + 6 (EE. UU. en verano) o + 7 (invierno)."""
    return _o(y(dst_eeuu(), hora_es(var_edt)), y(no(dst_eeuu()), hora_es(var_est)))


def _vars_hora_jst(nombre, hora_jst):
    return [V(nombre + "E", (hora_jst - 6) % 24), V(nombre + "I", (hora_jst - 7) % 24)]


# ------------------------------------------------------------------------------------------------- J01: gotobi exacto
def j01(nombre, inst, celda, desfase):
    """J01: compra USDJPY a la hora e de Tokio (01:00 o 03:00 JST) en días gotobi (5, 10, 15, 20, 25 de Tokio, hábiles) y vende a las 09:55
    JST; stop 0,5·ATR20. Ambas horas caen el día anterior de Tokio en el reloj de los datos → día del mes − 1, lunes a jueves (un gotobi en
    lunes caería en domingo, mercado cerrado). Horario de verano exacto."""
    e = int(celda["e"][:2])
    ent = _hora_jst(e, "HEntE", "HEntI")
    sal = _o(y(dst_eeuu(), _o(y(hora_es("HSalE"), minuto_mayor("M54")), hora_es("HSalE2"))),
             y(no(dst_eeuu()), _o(y(hora_es("HSalI"), minuto_mayor("M54")), hora_es("HSalI2"))))
    lab = entre(tiempo("BarDayOfWeek", 0, "Shift0"), "Cero", "Cinco")
    dias = ["D4", "D9", "D14", "D19", "D24"]
    reglas = [regla("Borrar marca", hora_es("HBorrar"), asignar("Evaluada", "boolean", booleano("Falso"))),
              regla("Long entry", y(ent, no(var_bool("Evaluada")), _gotobi(dias), lab, no_posicion()), entrar_mercado(1, stop_atr(1, "MultMedio"))),
              regla("Consumir", ent, asignar("Evaluada", "boolean", booleano("Verdadero"))),
              regla("Long exit", y(sal, posicion(1)), cerrar(1))]
    variables = _vars_base() + VARS_DST + [V("Evaluada", "false", "boolean", "ParamTypeBoolean"), V("MultMedio", 0.5), V("Cero", 0), V("Cinco", 5),
                                           V("M54", 54), V("HBorrar", _h(8))] + _vars_hora_jst("HEnt", e) + _vars_hora_jst("HSal", 9)
    variables += [V("HSalE2", (9 - 6 + 1) % 24), V("HSalI2", (9 - 7 + 1) % 24)] + [V(d, int(d[1:])) for d in dias]
    return estrategia(nombre, reglas, variables, charts=2)


# ------------------------------------------------------------------------------------------------- J02: salida del gotobi revertida
def j02(nombre, inst, celda, desfase):
    """J02: en días gotobi, si USDJPY subió > u·ATR20 entre las 03:00 y las 09:55 JST, vende a las 10:00 JST y recompra a las 15:00 JST
    (cierre de Tokio); stop 0,5·ATR20. La fecha de los datos a las 10:00 JST ya es el día de Tokio (día del mes = gotobi, lunes a viernes)."""
    guardar = _hora_jst(3, "H03E", "H03I")
    ent = _hora_jst(10, "HEntE", "HEntI")
    sal = _hora_jst(15, "HSalE", "HSalI")
    dias = ["D5", "D10", "D15", "D20", "D25"]
    lab = entre(tiempo("BarDayOfWeek", 0, "Shift0"), "Cero", "Seis")
    subio = op2("IsGreater", op2("Minus", precio("Close", 0, "Shift1"), var_num("P03")), op2("Multiplication", num("UmbralU"), atr(1)))
    reglas = [regla("Borrar marcas", hora_es("HBorrar"), asignar("Guardada", "boolean", booleano("Falso")) + asignar("Evaluada", "boolean", booleano("Falso"))),
              regla("Guardar 03:00 JST", y(guardar, no(var_bool("Guardada"))), asignar("P03", "double", precio("Open", 0, "Shift0")) + asignar("Guardada", "boolean", booleano("Verdadero"))),
              regla("Short entry", y(ent, no(var_bool("Evaluada")), var_bool("Guardada"), _gotobi(dias), lab, subio, no_posicion()), entrar_mercado(-1, stop_atr(-1, "MultMedio"))),
              regla("Consumir", ent, asignar("Evaluada", "boolean", booleano("Verdadero"))),
              regla("Short exit", y(sal, posicion(-1)), cerrar(-1))]
    variables = _vars_base() + VARS_DST + [V("Guardada", "false", "boolean", "ParamTypeBoolean"), V("Evaluada", "false", "boolean", "ParamTypeBoolean"),
                                           V("P03", 0), V("MultMedio", 0.5), V("UmbralU", celda["u"]), V("Cero", 0), V("Seis", 6), V("HBorrar", _h(12))]
    variables += _vars_hora_jst("H03", 3) + _vars_hora_jst("HEnt", 10) + _vars_hora_jst("HSal", 15) + [V(d, int(d[1:])) for d in dias]
    return estrategia(nombre, reglas, variables, charts=2)


def atr(chart):
    from sqx_plantillas import atr as _atr
    return _atr(chart, "PeriodoATR", "Shift1")


# ------------------------------------------------------------------------------------------------- J03: fixing WMR 16:00 Londres revertido
def j03(nombre, inst, celda, desfase):
    """J03: el fixing WMR es a las 16:00 de Londres = 11:00 NY, o 12:00 NY en las semanas en que EE. UU. ya cambió de hora y el Reino Unido
    todavía no (marzo) o ya volvió (fin de octubre). Si el precio se movió > 0,35·ATR20 entre las 08:00 NY y 5 min antes del fixing,
    entra en contra 5 min después del fixing; sale a las 16:40 NY; stop 0,75·ATR20."""
    desaj = y(dst_eeuu(), no(bst_uk()))
    normal = no(desaj)
    ref = y(hora_es("H08"), no(var_bool("Guardada")))
    pre = _o(y(normal, hora_es("H10"), minuto_mayor("M54")), y(desaj, hora_es("H11"), minuto_mayor("M54")))
    post = _o(y(normal, hora_es("H11"), minuto_mayor("M04")), y(desaj, hora_es("H12"), minuto_mayor("M04")))
    mov = op2("Minus", var_num("PPre"), var_num("P08"))
    um = op2("Multiplication", num("UmbralU"), atr(1))
    reglas = [regla("Borrar marcas", hora_es("HBorrar"), asignar("Guardada", "boolean", booleano("Falso")) + asignar("Pre", "boolean", booleano("Falso"))
                    + asignar("Evaluada", "boolean", booleano("Falso"))),
              regla("Guardar 08:00", ref, asignar("P08", "double", precio("Open", 0, "Shift0")) + asignar("Guardada", "boolean", booleano("Verdadero"))),
              regla("Guardar pre-fixing", y(pre, var_bool("Guardada"), no(var_bool("Pre"))), asignar("PPre", "double", precio("Close", 0, "Shift1")) + asignar("Pre", "boolean", booleano("Verdadero"))),
              regla("Short entry", y(post, var_bool("Pre"), no(var_bool("Evaluada")), op2("IsGreater", mov, um), no_posicion()), entrar_mercado(-1, stop_atr(-1, "MultStopT"))),
              regla("Long entry", y(post, var_bool("Pre"), no(var_bool("Evaluada")), op2("IsLower", mov, op2("Multiplication", num("MenosUno"), um)), no_posicion()),
                    entrar_mercado(1, stop_atr(1, "MultStopT"))),
              regla("Consumir", post, asignar("Evaluada", "boolean", booleano("Verdadero"))),
              regla("Long exit", y(hora_es("H16"), minuto_mayor("M39"), posicion(1)), cerrar(1)),
              regla("Short exit", y(hora_es("H16"), minuto_mayor("M39"), posicion(-1)), cerrar(-1))]
    variables = _vars_base() + VARS_DST + [V("Guardada", "false", "boolean", "ParamTypeBoolean"), V("Pre", "false", "boolean", "ParamTypeBoolean"),
                                           V("Evaluada", "false", "boolean", "ParamTypeBoolean"), V("P08", 0), V("PPre", 0), V("UmbralU", 0.35),
                                           V("MenosUno", -1), V("MultStopT", 0.75), V("M54", 54), V("M04", 4), V("M39", 39),
                                           V("H08", _h(8)), V("H10", _h(10)), V("H11", _h(11)), V("H12", _h(12)), V("H16", _h(16)), V("HBorrar", _h(5))]
    return estrategia(nombre, reglas, variables, charts=2)


# ------------------------------------------------------------------------------------------------- J04: noche vs día, reversión multiclase
def j04(nombre, inst, celda, desfase):
    """J04: guarda la apertura de la sesión (primera vela 18:01–19:59 NY); en la primera vela ≥ 09:31 NY, si (cierre previo − apertura) >
    u·ATR20, entra EN CONTRA; sale a las 16:40 NY; stop 1·ATR20. Misma regla NDR de GEN-SESION2, llevada a 6 mercados de 4 clases."""
    mov = op2("Minus", precio("Close", 0, "Shift1"), var_num("PAp"))
    um = op2("Multiplication", num("UmbralU"), atr(1))
    v931 = y(hora_es("H09"), minuto_mayor("M30"), var_bool("Guardada"), no(var_bool("Evaluada")))
    reglas = [regla("Borrar marca", hora_es("HBorrar"), asignar("Evaluada", "boolean", booleano("Falso"))),
              regla("Guardar apertura", y(_ventana_globex(), no(var_bool("Guardada"))), asignar("PAp", "double", precio("Open", 0, "Shift0")) + asignar("Guardada", "boolean", booleano("Verdadero"))),
              regla("Short entry", y(v931, op2("IsGreater", mov, um), no_posicion()), entrar_mercado(-1, stop_atr(-1, "MultStop"))),
              regla("Long entry", y(v931, op2("IsLower", mov, op2("Multiplication", num("MenosUno"), um)), no_posicion()), entrar_mercado(1, stop_atr(1, "MultStop"))),
              regla("Consumir", y(hora_es("H09"), minuto_mayor("M30")), asignar("Evaluada", "boolean", booleano("Verdadero")) + asignar("Guardada", "boolean", booleano("Falso"))),
              regla("Long exit", y(hora_es("H16"), minuto_mayor("M39"), posicion(1)), cerrar(1)),
              regla("Short exit", y(hora_es("H16"), minuto_mayor("M39"), posicion(-1)), cerrar(-1))]
    variables = _vars_base() + [V("Guardada", "false", "boolean", "ParamTypeBoolean"), V("Evaluada", "false", "boolean", "ParamTypeBoolean"),
                                V("PAp", 0), V("UmbralU", celda["u"]), V("MenosUno", -1), V("MinutoCero", 0), V("M30", 30), V("M39", 39),
                                V("HoraEntrada", _h(18)), V("HoraEntrada2", _h(19)), V("H09", _h(9)), V("H16", _h(16)), V("HBorrar", _h(8))]
    return estrategia(nombre, reglas, variables, charts=2)


# ------------------------------------------------------------------------------------------------- J05: falso quiebre multi-vela
def j05(nombre, inst, celda, desfase):
    """J05: rango de 09:30 a 10:29 NY (máximo y mínimo acumulados vela a vela). Entre 10:35 y 11:59 NY: una vela COMPLETA rompe el rango
    (marca), y una vela COMPLETA POSTERIOR cierra adentro → entra en contra del lado roto; sale 16:40; stop 1·ATR20. La regla de entrada se
    evalúa ANTES que la de marca en cada vela, así la vela que rompe nunca es la misma que la que vuelve (corrige la mecha de 1 vela)."""
    en_rango = y(hora_es("H09"), minuto_mayor("M29"))
    h10 = y(hora_es("H10"), op2("IsLower", tiempo("BarMinute", 0, "Shift0"), num("M30")))
    construir = _o(en_rango, h10)
    ventana = _o(y(hora_es("H10"), minuto_mayor("M34")), hora_es("H11"))
    adentro = y(op2("IsLower", precio("Close", 0, "Shift1"), var_num("Hr")), op2("IsGreater", precio("Close", 0, "Shift1"), var_num("Lr")))
    reglas = [regla("Borrar", hora_es("HBorrar"), asignar("Iniciado", "boolean", booleano("Falso")) + asignar("FueraAlto", "boolean", booleano("Falso"))
                    + asignar("FueraBajo", "boolean", booleano("Falso")) + asignar("Evaluada", "boolean", booleano("Falso"))),
              regla("Iniciar rango", y(construir, no(var_bool("Iniciado"))), asignar("Hr", "double", precio("High", 0, "Shift0")) + asignar("Lr", "double", precio("Low", 0, "Shift0"))
                    + asignar("Iniciado", "boolean", booleano("Verdadero"))),
              regla("Subir máximo", y(construir, var_bool("Iniciado"), op2("IsGreater", precio("High", 0, "Shift1"), var_num("Hr")), op2("IsGreater", tiempo("BarMinute", 0, "Shift0"), num("Cero"))),
                    asignar("Hr", "double", precio("High", 0, "Shift1"))),
              regla("Bajar mínimo", y(construir, var_bool("Iniciado"), op2("IsLower", precio("Low", 0, "Shift1"), var_num("Lr")), op2("IsGreater", tiempo("BarMinute", 0, "Shift0"), num("Cero"))),
                    asignar("Lr", "double", precio("Low", 0, "Shift1"))),
              regla("Short entry", y(ventana, var_bool("FueraAlto"), adentro, no(var_bool("Evaluada")), no_posicion()),
                    entrar_mercado(-1, stop_atr(-1, "MultStop")) + asignar("Evaluada", "boolean", booleano("Verdadero"))),
              regla("Long entry", y(ventana, var_bool("FueraBajo"), adentro, no(var_bool("Evaluada")), no_posicion()),
                    entrar_mercado(1, stop_atr(1, "MultStop")) + asignar("Evaluada", "boolean", booleano("Verdadero"))),
              regla("Marca alto", y(ventana, var_bool("Iniciado"), no(var_bool("FueraAlto")), no(var_bool("FueraBajo")), op2("IsGreater", precio("High", 0, "Shift1"), var_num("Hr"))),
                    asignar("FueraAlto", "boolean", booleano("Verdadero"))),
              regla("Marca bajo", y(ventana, var_bool("Iniciado"), no(var_bool("FueraAlto")), no(var_bool("FueraBajo")), op2("IsLower", precio("Low", 0, "Shift1"), var_num("Lr"))),
                    asignar("FueraBajo", "boolean", booleano("Verdadero"))),
              regla("Long exit", y(hora_es("H16"), minuto_mayor("M39"), posicion(1)), cerrar(1)),
              regla("Short exit", y(hora_es("H16"), minuto_mayor("M39"), posicion(-1)), cerrar(-1))]
    variables = _vars_base() + [V("Iniciado", "false", "boolean", "ParamTypeBoolean"), V("FueraAlto", "false", "boolean", "ParamTypeBoolean"),
                                V("FueraBajo", "false", "boolean", "ParamTypeBoolean"), V("Evaluada", "false", "boolean", "ParamTypeBoolean"),
                                V("Hr", 0), V("Lr", 0), V("Cero", 0), V("M29", 29), V("M30", 30), V("M34", 34), V("M39", 39),
                                V("H09", _h(9)), V("H10", _h(10)), V("H11", _h(11)), V("H16", _h(16)), V("HBorrar", _h(8))]
    return estrategia(nombre, reglas, variables, charts=2)


# ------------------------------------------------------------------------------------------------- J06: compresión, sesión entera
def j06(nombre, inst, celda, desfase):
    """J06: ATR5 < 0,75·ATR20 (D1 cerrado) → compra en la reapertura de Globex (primera vela 18:01–19:59 NY) y vende a las 16:40 NY de esa
    sesión; stop 1·ATR20."""
    reglas = [regla("Borrar marca", y(hora_es("H16"), minuto_mayor("M44")), asignar("Evaluada", "boolean", booleano("Falso"))),
              regla("Long entry", y(_ventana_globex(), no(var_bool("Evaluada")), _compresion(celda), no_posicion()), entrar_mercado(1, stop_atr(1, "MultStop"))),
              regla("Consumir", _ventana_globex(), asignar("Evaluada", "boolean", booleano("Verdadero"))),
              regla("Long exit", y(hora_es("H16"), minuto_mayor("M39"), posicion(1)), cerrar(1))]
    variables = _vars_base() + [V("Evaluada", "false", "boolean", "ParamTypeBoolean"), V("PeriodoATR5", 5, "int", "ParamTypePeriod"),
                                V("UmbralU", celda["u"]), V("MinutoCero", 0), V("M39", 39), V("M44", 44), V("HoraEntrada", _h(18)), V("HoraEntrada2", _h(19)),
                                V("H16", _h(16))]
    return estrategia(nombre, reglas, variables, charts=2)


FAMILIAS = {"J01": j01, "J02": j02, "J03": j03, "J04": j04, "J05": j05, "J06": j06}


def main() -> int:
    fam, out = sys.argv[1], Path(sys.argv[2]); pre = sys.argv[3] if len(sys.argv) > 3 else ""
    for r in csv.DictReader(open(PLAN, encoding="utf-8")):
        if r["familia"] != fam: continue
        empaquetar(FAMILIAS[fam](pre + r["estrategia"], r["instrumento"], json.loads(r["celda"]), 7), out / f"{pre}{r['estrategia']}.sqx")
        print("escrita", pre + r["estrategia"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
