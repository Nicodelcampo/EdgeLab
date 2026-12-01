#!/usr/bin/env python3
"""Fábrica SQX, tanda 4 (ADENDA_V4, 2026-12-01): 48 estrategias de 8 familias (H01–H05, F14, G15, F15). Reusa los bloques de
`sqx_plantillas.py` (mismos XML verificados en las tandas 1–3) y sus patrones:
  - «a las HH:MM» = primera vela de una ventana con marca consumida (Dukascopy tiene minutos faltantes y reaperturas tardías);
  - el gráfico D1 sólo se lee con desplazamiento ≥ 1 (la vela D1 [0] está en formación: leerla sería mirar el futuro);
  - horas en reloj de los datos (NY + 7 h): `desfase` = 7 para todos los símbolos de esta tanda (los UTC se clonan a EST+07).

  python tools/sqx_plantillas_t4.py <FAM> <carpeta .sqx relativa a SQX> [NULO_]
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sqx_plantillas as P  # noqa: E402
from sqx_plantillas import (num, precio, atr, op2, no, y, posicion, no_posicion, entrar_mercado, cerrar, var_num, var_bool,  # noqa: E402
                            asignar, booleano, regla, estrategia, empaquetar, _vars_base, _o)

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/research/fabrica_sqx_20261130/PLAN_T4.csv"


def tiempo(key, chart, shift_var):
    nombre = {"BarHour": "Bar Hour", "BarMinute": "Bar Minute", "BarDayOfWeek": "Bar Day Of Week", "BarMonth": "Bar Month",
              "BarDayOfMonth": "Bar Day Of Month"}[key]
    return (f'<Item key="{key}" name="{nombre}" display="{nombre}" mI="BarAndTime" categoryType="other" returnType="number" customSnippet="false">'
            f'<Param key="#Chart#" name="Chart" type="data" controlType="dataVar" defaultValue="0">{chart}</Param>'
            f'<Param key="#Shift#" name="Shift" type="int" defaultValue="1" controlType="jspinnerVar" minValue="0" maxValue="1000" paramType="shift" step="1" builderStep="1" variable="true">{shift_var}</Param></Item>')


def _h(hny, desfase=7):
    return (hny + desfase) % 24


def hora_es(var):
    return op2("Equals", tiempo("BarHour", 0, "Shift0"), num(var))


def minuto_mayor(var):
    return op2("IsGreater", tiempo("BarMinute", 0, "Shift0"), num(var))


def entre(valor_xml, lo_var, hi_var):
    """lo ≤ valor ≤ hi con enteros: valor > lo−1 y valor < hi+1 (las variables ya traen lo−1 y hi+1)."""
    return y(op2("IsGreater", valor_xml, num(lo_var)), op2("IsLower", valor_xml, num(hi_var)))


def stop_atr(lado, mult_var, periodo_var="PeriodoATR"):
    """Stop del lado contrario a `mult`·ATR(periodo) del D1 cerrado [1], desde el cierre de la M1 previa."""
    return op2("Minus" if lado > 0 else "Plus", precio("Close", 0, "Shift1"), op2("Multiplication", num(mult_var), atr(1, periodo_var, "Shift1")))


def V(nombre, valor, tipo="double", p="ParamTypeConstant"):
    return (nombre, tipo, valor, p)


# ------------------------------------------------------------------------------------------------- H01 / H02: vol realizada comprimida
def _compresion(celda):
    """ATR(5) del D1 cerrado < u · ATR(20) del D1 cerrado: la volatilidad de la última semana es baja respecto del mes."""
    return op2("IsLower", atr(1, "PeriodoATR5", "Shift1"), op2("Multiplication", num("UmbralU"), atr(1, "PeriodoATR", "Shift1")))


def _ventana_globex():
    """Primera vela entre 18:01 y 19:59 NY (reapertura de Globex; la marca se consume)."""
    return _o(y(hora_es("HoraEntrada"), minuto_mayor("MinutoCero")), hora_es("HoraEntrada2"))


def h01(nombre, inst, celda, desfase):
    """H01 VCN: si ATR5 < u·ATR20 (D1 cerrado), compra en la reapertura de Globex (primera vela 18:01–19:59 NY) y vende a las 09:31 NY;
    stop 1·ATR20. Forma de la C2VZ-Globex (PISTA_VIVA F-C2VZ-GLOBEX-SESION-CME) con la compresión medida en el precio en vez del VIX."""
    reglas = [regla("Borrar marca", hora_es("HoraBorrar"), asignar("Evaluada", "boolean", booleano("Falso"))),
              regla("Long entry", y(_ventana_globex(), no(var_bool("Evaluada")), _compresion(celda), no_posicion()), entrar_mercado(1, stop_atr(1, "MultStop"))),
              regla("Consumir", _ventana_globex(), asignar("Evaluada", "boolean", booleano("Verdadero"))),
              regla("Long exit", y(hora_es("HoraSalida"), minuto_mayor("MinutoSalida0"), posicion(1)), cerrar(1))]
    variables = _vars_base() + [V("Evaluada", "false", "boolean", "ParamTypeBoolean"), V("PeriodoATR5", 5, "int", "ParamTypePeriod"),
                                V("UmbralU", celda["u"]), V("MinutoCero", 0), V("HoraEntrada", _h(18, desfase)), V("HoraEntrada2", _h(19, desfase)),
                                V("HoraBorrar", _h(8, desfase)), V("HoraSalida", _h(9, desfase)), V("MinutoSalida0", 30)]
    return estrategia(nombre, reglas, variables, charts=2)


def h02(nombre, inst, celda, desfase):
    """H02 VC3: misma entrada que H01; sale a las 15:55 NY de la TERCERA sesión regular (≈ 3 días; la C2_VZ diaria mantiene 2–4 días).
    Contador de sesiones: +1 en la primera vela ≥ 15:55 de cada día con posición; sale cuando llega a 3. Stop 1,5·ATR20."""
    v1555 = y(hora_es("HoraSalida"), minuto_mayor("Minuto54"))
    reglas = [regla("Borrar marcas", hora_es("HoraBorrar"), asignar("Evaluada", "boolean", booleano("Falso")) + asignar("Contado", "boolean", booleano("Falso"))),
              regla("Contar sesion", y(v1555, no(var_bool("Contado")), posicion(1)),
                    asignar("Sesiones", "double", op2("Plus", var_num("Sesiones"), num("Uno"))) + asignar("Contado", "boolean", booleano("Verdadero"))),
              regla("Long exit", y(v1555, posicion(1), op2("IsGreater", var_num("Sesiones"), num("DosYMedio"))), cerrar(1)),
              regla("Long entry", y(_ventana_globex(), no(var_bool("Evaluada")), _compresion(celda), no_posicion()),
                    entrar_mercado(1, stop_atr(1, "MultStopH02")) + asignar("Sesiones", "double", num("Cero"))),
              regla("Consumir", _ventana_globex(), asignar("Evaluada", "boolean", booleano("Verdadero")))]
    variables = _vars_base() + [V("Evaluada", "false", "boolean", "ParamTypeBoolean"), V("Contado", "false", "boolean", "ParamTypeBoolean"),
                                V("Sesiones", 0), V("Uno", 1), V("Cero", 0), V("DosYMedio", 2.5), V("PeriodoATR5", 5, "int", "ParamTypePeriod"),
                                V("UmbralU", celda["u"]), V("MultStopH02", 1.5), V("MinutoCero", 0), V("Minuto54", 54),
                                V("HoraEntrada", _h(18, desfase)), V("HoraEntrada2", _h(19, desfase)), V("HoraBorrar", _h(8, desfase)),
                                V("HoraSalida", _h(15, desfase))]
    return estrategia(nombre, reglas, variables, charts=2)


# ------------------------------------------------------------------------------------------------- H03 / H04: tendencia multi-horizonte
def tendencia(nombre, inst, celda, desfase):
    """H03 (L = 21/63/126/252) y H04 (L = 10/21/42/63): cada 10 sesiones decide el lado por el precio contra el PROMEDIO de los cierres
    D1 de hace L sesiones (4·C[1] > ΣC[1+L] → compra; < → vende); mantiene 10 sesiones (incluye fines de semana); stop 3·ATR20.
    Forma de MVC1 (CTA multi-horizonte, PISTA_VIVA) con rebalanceo quincenal en vez de mensual para tener N (V1 de la ADENDA_V3).
    Reloj: sale a las 10:00–10:59 NY (primera vela) del día 10 y vuelve a decidir a las 11:00–11:59 NY del MISMO día (sin hueco)."""
    L = celda["L"]
    suma = precio("Close", 1, f"ShiftL{L[0]}")
    for l in L[1:]: suma = op2("Plus", suma, precio("Close", 1, f"ShiftL{l}"))
    cuatro_c = op2("Multiplication", num("Cuatro"), precio("Close", 1, "Shift1"))
    v_sal = y(hora_es("HoraSalida"), no(var_bool("Contado")))
    v_ent = y(hora_es("HoraEntrada"), no(var_bool("Evaluada")))
    pos = _o(posicion(1), posicion(-1))
    reglas = [regla("Borrar marcas", hora_es("HoraBorrar"), asignar("Evaluada", "boolean", booleano("Falso")) + asignar("Contado", "boolean", booleano("Falso"))),
              regla("Contar sesion", y(v_sal, pos), asignar("Sesiones", "double", op2("Plus", var_num("Sesiones"), num("Uno")))),
              regla("Long exit", y(v_sal, posicion(1), op2("IsGreater", var_num("Sesiones"), num("NueveYMedio"))), cerrar(1)),
              regla("Short exit", y(v_sal, posicion(-1), op2("IsGreater", var_num("Sesiones"), num("NueveYMedio"))), cerrar(-1)),
              regla("Consumir salida", hora_es("HoraSalida"), asignar("Contado", "boolean", booleano("Verdadero"))),
              regla("Long entry", y(v_ent, no_posicion(), op2("IsGreater", cuatro_c, suma)),
                    entrar_mercado(1, stop_atr(1, "MultStopTend")) + asignar("Sesiones", "double", num("Cero"))),
              regla("Short entry", y(v_ent, no_posicion(), op2("IsLower", cuatro_c, suma)),
                    entrar_mercado(-1, stop_atr(-1, "MultStopTend")) + asignar("Sesiones", "double", num("Cero"))),
              regla("Consumir entrada", hora_es("HoraEntrada"), asignar("Evaluada", "boolean", booleano("Verdadero")))]
    variables = _vars_base() + [V("Evaluada", "false", "boolean", "ParamTypeBoolean"), V("Contado", "false", "boolean", "ParamTypeBoolean"),
                                V("Sesiones", 0), V("Uno", 1), V("Cero", 0), V("Cuatro", 4), V("NueveYMedio", 9.5), V("MultStopTend", 3.0),
                                V("HoraBorrar", _h(8, desfase)), V("HoraSalida", _h(10, desfase)), V("HoraEntrada", _h(11, desfase))]
    variables += [V(f"ShiftL{l}", 1 + l, "int", "ParamTypeShift") for l in L]
    return estrategia(nombre, reglas, variables, charts=2)


# ------------------------------------------------------------------------------------------------- F14 / G15: inventarios de energía
def inventario(nombre, inst, celda, desfase, dia_semana):
    """F14 (CL, miércoles) y G15 (NG, jueves): guarda la apertura de la primera vela ≥ 10:30 NY; en la primera vela ≥ 10:45 NY compara el
    cierre de la M1 previa contra esa apertura: si el movimiento > u·ATR20 entra a favor (cont) o en contra (rev). Sale a las 14:25 NY;
    stop 0,5·ATR20. Semana con feriado: el dato sale otro día y la regla no lo sigue (declarado en la ADENDA_V4)."""
    cont = celda["sentido"] == "cont"; u = celda.get("u", 0.0)
    dia = op2("Equals", tiempo("BarDayOfWeek", 0, "Shift0"), num("DiaDato"))
    v1030 = y(dia, hora_es("HoraDato"), minuto_mayor("Minuto29"), no(var_bool("Guardada")))
    v1045 = y(dia, hora_es("HoraDato"), minuto_mayor("Minuto44"), no(var_bool("Evaluada")), var_bool("Guardada"))
    mov = op2("Minus", precio("Close", 0, "Shift1"), var_num("Apertura1030"))
    umbral = op2("Multiplication", num("UmbralU"), atr(1, "PeriodoATR", "Shift1"))
    sube = op2("IsGreater", mov, umbral); baja = op2("IsLower", mov, op2("Multiplication", num("MenosUno"), umbral))
    l_sube, l_baja = (1, -1) if cont else (-1, 1)
    # salida: primera vela ≥ 14:25 NY o, si falta (cierre anticipado), cualquier vela de 15:00 a 16:59 NY (2026-12-01: sin respaldo una
    # operación quedaba abierta hasta el miércoles siguiente)
    sal = _o(y(hora_es("HoraSalida"), minuto_mayor("Minuto24")), hora_es("HoraSalida2"), hora_es("HoraSalida3"))
    reglas = [regla("Borrar marcas", hora_es("HoraBorrar"), asignar("Guardada", "boolean", booleano("Falso")) + asignar("Evaluada", "boolean", booleano("Falso"))),
              regla("Entrada si sube", y(v1045, sube, no_posicion()), entrar_mercado(l_sube, stop_atr(l_sube, "MultStopMedio"))),
              regla("Entrada si baja", y(v1045, baja, no_posicion()), entrar_mercado(l_baja, stop_atr(l_baja, "MultStopMedio"))),
              regla("Consumir", y(dia, hora_es("HoraDato"), minuto_mayor("Minuto44")), asignar("Evaluada", "boolean", booleano("Verdadero"))),
              regla("Guardar 10:30", v1030, asignar("Apertura1030", "double", precio("Open", 0, "Shift0")) + asignar("Guardada", "boolean", booleano("Verdadero"))),
              regla("Long exit", y(sal, posicion(1)), cerrar(1)),
              regla("Short exit", y(sal, posicion(-1)), cerrar(-1))]
    variables = _vars_base() + [V("Guardada", "false", "boolean", "ParamTypeBoolean"), V("Evaluada", "false", "boolean", "ParamTypeBoolean"),
                                V("Apertura1030", 0), V("DiaDato", dia_semana), V("UmbralU", u), V("MenosUno", -1), V("MultStopMedio", 0.5),
                                V("Minuto29", 29), V("Minuto44", 44), V("Minuto24", 24), V("HoraDato", _h(10, desfase)),
                                V("HoraSalida", _h(14, desfase)), V("HoraBorrar", _h(8, desfase)),
                                V("HoraSalida2", _h(15, desfase)), V("HoraSalida3", _h(16, desfase))]
    return estrategia(nombre, reglas, variables, charts=2)


def f14(nombre, inst, celda, desfase):
    return inventario(nombre, inst, celda, desfase, 3)


def g15(nombre, inst, celda, desfase):
    return inventario(nombre, inst, celda, desfase, 4)


# ------------------------------------------------------------------------------------------------- F15: gotobi
def f15(nombre, inst, celda, desfase):
    """F15: compra USDJPY a la hora e de Tokio (03:00 o 07:00 JST) los días gotobi (5, 10, 15, 20, 25; si caen en fin de semana no se
    operan, y el «fin de mes» se omite) y vende a las 09:55 JST; stop 0,5·ATR20. JST = NY + 13 h (abril–octubre, horario de verano de NY)
    o + 14 h (noviembre–marzo): se usa el MES como aproximación del cambio de hora (2–3 semanas al año quedan 1 h corridas; declarado).
    Reloj de los datos NY + 7: 07:00 JST cae el mismo día de Tokio; 03:00 JST cae el día anterior (día del mes − 1)."""
    e = celda["e"]
    verano = entre(tiempo("BarMonth", 0, "Shift0"), "Mes3", "Mes11")              # abril..octubre
    invierno = no(verano)
    dom = tiempo("BarDayOfMonth", 0, "Shift0")
    dias = ["Dia5", "Dia10", "Dia15", "Dia20", "Dia25"]
    es_gotobi = _o(*[op2("Equals", dom, num(d)) for d in dias])
    # hora de los datos (NY + 7) de la entrada y de la salida
    ent_v, ent_i = (_h(18, desfase), _h(17, desfase)) if e == "07:00" else (_h(14, desfase), _h(13, desfase))
    sal_v, sal_i = _h(20, desfase), _h(19, desfase)                                   # 09:55 JST = 20:55 EDT / 19:55 EST
    ventana_ent = _o(y(verano, hora_es("HoraEntV")), y(invierno, hora_es("HoraEntI")))
    # salida: primera vela ≥ 09:55 JST; si falta, cualquier vela de la hora siguiente (no queda abierta hasta el próximo gotobi)
    ventana_sal = _o(y(verano, _o(y(hora_es("HoraSalV"), minuto_mayor("Minuto54")), hora_es("HoraSalV2"))),
                     y(invierno, _o(y(hora_es("HoraSalI"), minuto_mayor("Minuto54")), hora_es("HoraSalI2"))))
    # día hábil del gotobi en Tokio: con e=07:00 la fecha de los datos ES la de Tokio (lunes–viernes); con e=03:00 es la víspera, así que
    # sólo lunes–jueves (2026-12-01: con viernes entraba en gotobis de sábado y la salida del sábado no existe → quedaba abierta al lunes)
    lab = y(op2("IsGreater", tiempo("BarDayOfWeek", 0, "Shift0"), num("Cero")), op2("IsLower", tiempo("BarDayOfWeek", 0, "Shift0"), num("TopeDia")))
    reglas = [regla("Borrar marca", hora_es("HoraBorrar"), asignar("Evaluada", "boolean", booleano("Falso"))),
              regla("Long entry", y(ventana_ent, no(var_bool("Evaluada")), es_gotobi, lab, no_posicion()), entrar_mercado(1, stop_atr(1, "MultStopMedio"))),
              regla("Consumir", ventana_ent, asignar("Evaluada", "boolean", booleano("Verdadero"))),
              regla("Long exit", y(ventana_sal, posicion(1)), cerrar(1))]
    off = -1 if e == "03:00" else 0                                                    # 03:00 JST = día de Tokio − 1 en el reloj de los datos
    variables = _vars_base() + [V("Evaluada", "false", "boolean", "ParamTypeBoolean"), V("MultStopMedio", 0.5), V("Cero", 0), V("TopeDia", 5 if e == "03:00" else 6),
                                V("Mes3", 3), V("Mes11", 11), V("Minuto54", 54), V("HoraBorrar", _h(12, desfase)),
                                V("HoraEntV", ent_v), V("HoraEntI", ent_i), V("HoraSalV", sal_v), V("HoraSalI", sal_i),
                                V("HoraSalV2", (sal_v + 1) % 24), V("HoraSalI2", (sal_i + 1) % 24)]
    variables += [V(d, int(d[3:]) + off) for d in dias]
    return estrategia(nombre, reglas, variables, charts=2)


# ------------------------------------------------------------------------------------------------- H05: víspera de feriado
def _vispera():
    """Día D (fecha de los datos = fecha de la sesión CME) que es la víspera hábil de un feriado de la bolsa de EE. UU. Reglas de
    calendario (sin Viernes Santo ni Juneteenth: no se calculan con bloques; declarado):
      MLK y Presidents (3.er lunes ene/feb) → viernes 12–18; Memorial (último lunes may) → viernes 22–28; Labor (1.er lunes sep) →
      viernes 29–31 ago o 1–4 sep; Thanksgiving (4.º jueves nov) → miércoles 21–27; 4 de julio, Navidad y Año Nuevo con su día observado."""
    mes = tiempo("BarMonth", 0, "Shift0"); dom = tiempo("BarDayOfMonth", 0, "Shift0"); dow = tiempo("BarDayOfWeek", 0, "Shift0")
    def es(var, valor_var): return op2("Equals", var, num(valor_var))
    viernes, miercoles, jueves = es(dow, "DOW5"), es(dow, "DOW3"), es(dow, "DOW4")
    lu_ju = entre(dow, "DOW0", "DOW5")                                                  # lunes..jueves
    ju_vi = entre(dow, "DOW3", "DOW6")                                                  # jueves..viernes
    def fijo(m, d_vis, d_ant, d_ant2):
        """Feriado fijo del mes m: víspera = d_vis si es lunes–jueves; d_ant si es jueves/viernes (feriado sábado o domingo observado);
        d_ant2 si es viernes (feriado en lunes)."""
        return y(es(mes, m), _o(y(es(dom, d_vis), lu_ju), y(es(dom, d_ant), ju_vi), y(es(dom, d_ant2), viernes)))
    return _o(y(es(mes, "M1"), viernes, entre(dom, "D11", "D19")),
              y(es(mes, "M2"), viernes, entre(dom, "D11", "D19")),
              y(es(mes, "M5"), viernes, entre(dom, "D21", "D29")),
              y(es(mes, "M8"), viernes, entre(dom, "D28", "D32")),
              y(es(mes, "M9"), viernes, entre(dom, "D0", "D5")),
              y(es(mes, "M11"), miercoles, entre(dom, "D20", "D28")),
              fijo("M7", "D3", "D2", "D1"), fijo("M12", "D24", "D23", "D22"), fijo("M12", "D31", "D30", "D29"))


def h05(nombre, inst, celda, desfase):
    """H05: en la víspera hábil de un feriado de EE. UU. compra en la reapertura de Globex de esa sesión (18:01–19:59 NY del día anterior;
    `entrada`=noche) o a las 09:31 NY (`entrada`=dia) y vende en la primera vela ≥ 12:59 NY (antes del cierre anticipado de 13:00/13:15 de
    algunas vísperas); stop 1·ATR20. Efecto pre-feriado (Ariel 1990). El F04 del catálogo dice «compra al cierre de la víspera y vende al
    cierre siguiente», que mide el día POSTERIOR al feriado y contradice su propia justificación: se implementa la forma que mide la víspera
    (decisión declarada en la ADENDA_V4)."""
    noche = celda["entrada"] == "noche"
    v_ent = _ventana_globex() if noche else y(hora_es("HoraDia"), minuto_mayor("Minuto30m"))
    reglas = [regla("Borrar marca", hora_es("HoraBorrar"), asignar("Evaluada", "boolean", booleano("Falso"))),
              regla("Long entry", y(v_ent, no(var_bool("Evaluada")), _vispera(), no_posicion()), entrar_mercado(1, stop_atr(1, "MultStop"))),
              regla("Consumir", v_ent, asignar("Evaluada", "boolean", booleano("Verdadero"))),
              regla("Long exit", y(_o(y(hora_es("HoraSalida"), minuto_mayor("Minuto58")), hora_es("HoraSalida2")), posicion(1)), cerrar(1))]
    variables = _vars_base() + [V("Evaluada", "false", "boolean", "ParamTypeBoolean"), V("MinutoCero", 0), V("Minuto30m", 30), V("Minuto58", 58),
                                V("HoraEntrada", _h(18, desfase)), V("HoraEntrada2", _h(19, desfase)), V("HoraDia", _h(9, desfase)),
                                V("HoraBorrar", _h(8, desfase) if not noche else _h(16, desfase)),
                                V("HoraSalida", _h(12, desfase)), V("HoraSalida2", _h(13, desfase))]
    variables += [V(f"DOW{i}", i) for i in range(7)] + [V(f"M{i}", i) for i in (1, 2, 5, 7, 8, 9, 11, 12)]
    variables += [V(f"D{i}", i) for i in sorted({0, 1, 2, 3, 5, 11, 19, 20, 21, 22, 23, 24, 28, 29, 30, 31, 32})]
    return estrategia(nombre, reglas, variables, charts=2)


FAMILIAS = {"H01": h01, "H02": h02, "H03": tendencia, "H04": tendencia, "F14": f14, "G15": g15, "F15": f15, "H05": h05}


def main(argv=None) -> int:
    fam, out = sys.argv[1], Path(sys.argv[2]); pre = sys.argv[3] if len(sys.argv) > 3 else ""
    for r in csv.DictReader(open(PLAN, encoding="utf-8")):
        if r["familia"] != fam: continue
        xml = FAMILIAS[fam](pre + r["estrategia"], r["instrumento"], json.loads(r["celda"]), 7)
        empaquetar(xml, out / f"{pre}{r['estrategia']}.sqx"); print("escrita", pre + r["estrategia"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
