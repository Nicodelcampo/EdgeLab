"""Plantillas de estrategias fijas para StrategyQuant X (fábrica SQX, pedido de Nico 2026-11-30).

Genera el XML de la estrategia (`strategy_Portfolio.xml`) con bloques de SQX a partir de una regla del catálogo
(`config/fabrica_sqx/ideas.json`) y la empaqueta como `.sqx` (zip con version.txt y META-INF). Sin búsqueda genética: cada celda
de la grilla es una estrategia con su nombre exacto del plan (p. ej. `F01__NQ__k0.5`).

Horas: los símbolos Dukascopy de SQX están en EST+07 (Nueva York + 7 h, sigue el horario de verano de NY) o en UTC (los dados de
alta el 2026-11-30). `HORA_DATOS` convierte la hora de Nueva York de la regla a la hora de los datos de cada símbolo.

  python tools/sqx_plantillas.py F01 <carpeta_salida>      # escribe un .sqx por celda e instrumento
"""
from __future__ import annotations

import io
import json
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SIMBOLO = {"NQ": "NQ_M1_dukas", "ES": "SP_M1_dukas", "YM": "DJ_M1_dukas", "RTY": "USSC2000IDXUSD_EST7", "GC": "XAUUSD_M1_dukas",
           "CL": "LIGHTCMDUSD", "EURUSD": "EURUSD_M1_dukas", "USDJPY": "USDJPY_M1_dukas", "GBPUSD": "GBPUSD_M1_dukas",
           "ZB": "USTBONDTRUSD", "NG": "GASCMDUSD", "SI": "XAGUSD", "HG": "COPPERCMDUSD"}
# Futuros reales de NT8 importados en EST+07 (tools/sqx_futuros_nt8.py, 2026-12-01): mismo reloj, historia desde 2006 (RTY 2017)
SIMBOLO.update({f"FUT_{i}": f"FUT_{i}_EST7" for i in ("NQ", "ES", "YM", "RTY")})
# Tanda 4: clones EST+07 de los símbolos que SQX tiene en UTC (tools/sqx_reloj_est7.py, 2026-12-01)
SIMBOLO.update({"CL_EST7": "LIGHTCMDUSD_EST7", "NG_EST7": "GASCMDUSD_EST7", "SI_EST7": "XAGUSD_EST7", "HG_EST7": "COPPERCMDUSD_EST7"})
DESFASE_NY = {"FUT_NQ": 7, "FUT_ES": 7, "FUT_YM": 7, "FUT_RTY": 7, "NQ": 7, "ES": 7, "YM": 7, "RTY": 7, "GC": 7, "EURUSD": 7, "USDJPY": 7, "GBPUSD": 7}   # EST+07; RTY = clon a EST+07 (tools/sqx_reloj_est7.py); los demás en UTC


# ---------------------------------------------------------------------------------------------------------- bloques
def num(var):
    return f'<Item key="Number" name="(NUM) Number" display="#Number#" mI="Other" categoryType="other" returnType="number"><Param key="#Number#" name="Number" type="double" defaultValue="0" controlType="jspinner" minValue="-999999999" maxValue="999999999" step="1" builderStep="1" variable="true">{var}</Param></Item>'


def precio(key, chart, shift_var):
    nombres = {"Open": "(O) Open", "Close": "(C) Close", "High": "(H) High", "Low": "(L) Low"}
    return (f'<Item key="{key}" name="{nombres[key]}" display="{key}[#Shift#]" mI="Price" categoryType="priceValue" returnType="price">'
            f'<Param key="#Chart#" name="Chart" type="data" controlType="dataVar" defaultValue="0">{chart}</Param>'
            f'<Param key="#Shift#" name="Shift" type="int" defaultValue="1" controlType="jspinnerVar" minValue="0" maxValue="100000" paramType="shift" step="1" builderStep="1" variable="true">{shift_var}</Param></Item>')


def tiempo(key, chart, shift_var):
    nombre = {"BarHour": "Bar Hour", "BarMinute": "Bar Minute", "BarDayOfWeek": "Bar Day Of Week"}[key]
    return (f'<Item key="{key}" name="{nombre}" display="{nombre}" mI="BarAndTime" categoryType="other" returnType="number" customSnippet="false">'
            f'<Param key="#Chart#" name="Chart" type="data" controlType="dataVar" defaultValue="0">{chart}</Param>'
            f'<Param key="#Shift#" name="Shift" type="int" defaultValue="1" controlType="jspinnerVar" minValue="0" maxValue="1000" paramType="shift" step="1" builderStep="1" variable="true">{shift_var}</Param></Item>')


def atr(chart, period_var, shift_var):
    return ('<Item key="ATR" name="(ATR) Average True Range" display="ATR(#Period#)[#Shift#]" mI="ATR" categoryType="priceRange" returnType="pricerange" indicatorStep="0.001" indicatorMax="5000" indicatorMin="0" customSnippet="false">'
            f'<Param key="#Chart#" name="Chart" type="data" controlType="dataVar" defaultValue="0">{chart}</Param>'
            f'<Param key="#Period#" name="Period" type="int" defaultValue="14" paramType="period" controlType="jspinnerVar" minValue="2" maxValue="10000" step="1" builderStep="1" variable="true">{period_var}</Param>'
            f'<Param key="#Shift#" name="Shift" type="int" defaultValue="1" controlType="jspinnerVar" minValue="0" maxValue="1000" paramType="shift" step="1" builderStep="1" variable="true">{shift_var}</Param></Item>')


def op2(key, a, b):
    """Comparación (Equals, IsLower, IsGreater...) o aritmética (Plus, Minus, Multiplication)."""
    if key in ("Plus", "Minus", "Multiplication"):
        sym = {"Plus": "+", "Minus": "-", "Multiplication": "*"}[key]
        nm = {"Plus": "(+) Plus", "Minus": "(-) Minus", "Multiplication": "(*) Multiplication"}[key]
        return (f'<Item key="{key}" name="{nm}" display="(#Left# {sym} #Right#)" ignoreInBuilder="true" mI="Functions" categoryType="other" returnType="pricenumber" customSnippet="false">'
                f'<Block key="#Left#">{a}</Block><Block key="#Right#">{b}</Block></Item>')
    nm = {"Equals": "(=) Equals", "IsLower": "(&lt;) Is lower", "IsGreater": "(&gt;) Is greater"}[key]
    return (f'<Item key="{key}" name="{nm}" display="#Left# {key} #Right#" mI="Comparisons" returnType="boolean" categoryType="operators" customSnippet="false">'
            f'<Block key="#Left#">{a}</Block><Block key="#Right#">{b}</Block></Item>')


def no(item):
    return ('<Item key="Not" name="Not" display="Not #Value#" mI="Comparisons" returnType="boolean" categoryType="operators" customSnippet="false">'
            f'<Block key="#Value#">{item}</Block></Item>')


def y(*items):
    return '<Item key="AND">' + "".join(f"<Block>{i}</Block>" for i in items) + "</Item>"


def posicion(lado):
    k = "MarketPositionIsLong" if lado > 0 else "MarketPositionIsShort"
    nm = "Market Position Is Long" if lado > 0 else "Market Position Is Short"
    return (f'<Item key="{k}" name="{nm}" display="Market Position" ignoreInBuilder="true" returnType="boolean" categoryType="simpleRules" mI="StrategyControl" forEngine="*,-SP,-SA" customSnippet="false">'
            '<Param key="#Symbol#" name="Symbol" type="string" defaultValue="Current" displayOnDefault="false" controlType="symbolVarWithAny" paramType="symbol">Any</Param>'
            '<Param key="#MagicNumber#" variable="true" variableType="INT" name="Magic Number" type="int" defaultValue="MagicNumber" displayOnDefault="false" controlType="comboVarWithAny">11111111-1111-1111-1111-111111111111</Param>'
            '<Param key="#Comment#" name="Comment" type="string" defaultValue="" displayOnDefault="false" controlType="editbox" /></Item>')


def no_posicion():
    return ('<Item key="Not" name="Not" display="Not #Value#" mI="Comparisons" returnType="boolean" categoryType="operators" customSnippet="false"><Block key="#Value#">'
            + ('<Item key="OR"><Block>' + posicion(1) + '</Block><Block>' + posicion(-1) + '</Block></Item>') + '</Block></Item>')


def entrar_mercado(lado, stop_precio_xml):
    sl = (f'<Formula key="SQ.Formulas.SLPT.PriceLevel"><Block key="#Value#">{stop_precio_xml}</Block></Formula>'
          if stop_precio_xml else '<Formula key="SQ.Formulas.SLPT.None" />')
    return (f'<Item key="EnterAtMarket" name="(MKT) Enter at market" display="EnterAtMarket" mI="Open" returnType="order" categoryType="other" customSnippet="false">'
            '<Param key="#Symbol#" name="Symbol" type="string" defaultValue="Current" displayOnDefault="false" controlType="symbolVar" paramType="symbol" builderStep="1">Current</Param>'
            f'<Param key="#Direction#" name="Direction" type="int" defaultValue="1" controlType="combo" values="Long=1,Short=-1" builderStep="1" label="{"Long" if lado > 0 else "Short"}" generated="fixed">{lado}</Param>'
            '<Param key="#Size#" name="Size" type="double" isFormula="true" controlType="Size" required="true"><Formula key="SQ.Formulas.Size.UseGlobalMM" /></Param>'
            '<Param key="#MagicNumber#" controlType="comboVar" type="int" variable="true" variableType="INT" name="Magic Number" defaultValue="MagicNumber" displayOnDefault="false" generated="fixed">11111111-1111-1111-1111-111111111111</Param>'
            '<Param key="#Comment#" controlType="editbox" type="string" />'
            '<Param key="#AllowDuplicateTrades#" controlType="booleanVar" type="boolean" name="Allow Duplicate Trades" defaultValue="false" displayOnDefault="false" generated="fixed" variable="true">AllowDuplicateTrades</Param>'
            '<Param key="#ExitAfterBars.ExitAfterBars#" controlType="jspinnerVar" type="int" exitMethod="true" variable="true">ExitAfterBarsCero</Param>'
            '<Param key="#MoveSL2BE.MoveSL2BE#" controlType="RangeLevel" type="double" exitMethod="true" exitMethodType="SL"><Formula key="SQ.Formulas.RangeLevel.None" /></Param>'
            '<Param key="#MoveSL2BE.SL2BEAddPips#" controlType="Range" type="double" exitMethod="true" exitMethodType="SL" dependentOn="MoveSL2BE.MoveSL2BE"><Formula key="SQ.Formulas.Range.None" /></Param>'
            '<Param key="#ProfitTarget.ProfitTarget#" controlType="SLPT" type="double" exitMethod="true" exitMethodType="PT"><Formula key="SQ.Formulas.SLPT.None" /></Param>'
            f'<Param key="#StopLoss.StopLoss#" controlType="SLPT" type="double" exitMethod="true" exitMethodType="SL">{sl}</Param>'
            '<Param key="#TrailingStop.TrailingStop#" controlType="RangeLevel" type="double" exitMethod="true" exitMethodType="SL"><Formula key="SQ.Formulas.RangeLevel.None" /></Param>'
            '<Param key="#TrailingStop.TrailingActivation#" controlType="Range" type="double" exitMethod="true" exitMethodType="SL" dependentOn="TrailingStop.TrailingStop"><Formula key="SQ.Formulas.Range.None" /></Param>'
            '</Item>')


def cerrar(lado):
    return ('<Item key="ClosePosition" name="Close Position" ignoreInBuilder="true" returnType="none" categoryType="other" mI="Close" customSnippet="false">'
            '<Param key="#Symbol#" name="Symbol" type="string" defaultValue="Current" displayOnDefault="false" controlType="symbolVarWithAny" paramType="symbol">Any</Param>'
            f'<Param label="{"Long" if lado > 0 else "Short"}" key="#Direction#" name="Direction" type="int" defaultValue="0" controlType="combo" values="Long=1,Short=-1,Any=0">{lado}</Param>'
            '<Param key="#MagicNumber#" variable="true" variableType="INT" name="Magic Number" type="int" defaultValue="MagicNumber" displayOnDefault="false" controlType="comboVarWithAny">11111111-1111-1111-1111-111111111111</Param>'
            '<Param key="#Comment#" name="Comment" type="string" defaultValue="" displayOnDefault="false" controlType="editbox" />'
            '<Param key="#Size#" name="Size" type="double" isFormula="true" controlType="CloseSize"><Formula key="SQ.Formulas.CloseSize.FullPosition" /></Param></Item>')


def var_num(vid):
    return (f'<Item key="DoubleVariable" name="(DVAR) Double Variable" display="#Variable#" ignoreInBuilder="true" mI="Other" returnType="number" categoryType="other" notFirstValue="true" customSnippet="false">'
            f'<Param key="#Variable#" variable="true" variableType="DOUBLE" name="Variable" type="double" defaultValue="0" controlType="comboVar" builderStep="1">{vid}</Param></Item>')


def var_bool(vid):
    return (f'<Item key="BooleanVariable" name="(BVAR) Boolean Variable" display="#Variable#" ignoreInBuilder="true" mI="Other" returnType="number" categoryType="other" notFirstValue="true" customSnippet="false">'
            f'<Param key="#Variable#" variable="true" variableType="BOOLEAN" name="Variable" type="boolean" defaultValue="10" controlType="comboVar" builderStep="1">{vid}</Param></Item>')


def asignar(vid, tipo, valor_xml):
    vt = {"double": "DOUBLE", "boolean": "BOOLEAN"}[tipo]
    return (f'<Item key="AssignVariable" name="(VAR) Assign variable" display="Assign variable" ignoreInBuilder="true" mI="OtherActions" returnType="action" categoryType="other" customSnippet="false">'
            f'<Param key="#Variable#" variable="true" variableType="{vt}" name="Variable" type="{tipo}" controlType="comboVar" builderStep="1">{vid}</Param>'
            f'<Param key="#Value#" name="Value" type="double" isFormula="true" controlType="Price" required="true"><Formula key="SQ.Formulas.Price.UseFormula"><Block key="#Value#">{valor_xml}</Block></Formula></Param></Item>')


def booleano(vid):
    return (f'<Item key="Boolean" name="(BOOL) Boolean" display="#Value#" returnType="number" categoryType="other" notFirstValue="true" ignoreInBuilder="true" mI="Other" customSnippet="false">'
            f'<Param key="#Value#" name="Value" type="boolean" defaultValue="false" controlType="booleanVar" variable="true">{vid}</Param></Item>')


def regla(nombre, si, entonces):
    return f'<Rule type="IfThen" everyTick="false" name="{nombre}"><Descriptions /><If>{si}</If><Then>{entonces}</Then></Rule>'


def variable(vid, tipo, valor, ptype="ParamTypeConstant"):
    return (f"<variable><id>{vid}</id><name>{vid}</name><type>{tipo}</type><value>{valor}</value>"
            f"<paramType>{ptype}</paramType><makeExternal>true</makeExternal></variable>")


def estrategia(nombre, reglas, variables, charts):
    vars_xml = variable("11111111-1111-1111-1111-111111111111", "int", 11111).replace("<name>11111111-1111-1111-1111-111111111111</name>", "<name>MagicNumber</name>")
    vars_xml += variable("AllowDuplicateTrades", "boolean", "false", "ParamTypeBoolean") + variable("ExitAfterBarsCero", "int", 0, "ParamTypeExitUsed")
    vars_xml += "".join(variable(k, t, v, p) for k, t, v, p in variables)
    datas = "".join(f"<data><id>{i}</id><chart>{'Main chart' if i == 0 else 'Chart ' + str(i)}</chart><symbol>NULL</symbol><timeFrame>0</timeFrame></data>" for i in range(charts))
    return (f'<StrategyFile Version="3.9.133"><Strategy name="{escape(nombre)}" engine="MetaTrader">'
            '<Note width="0" height="0" left="0" top="0" type="NONE" /><Description />'
            '<MoneyManagement type="FixedSize"><Method type="FixedSize" use="true"><Params><Param key="#Size#" varname="null" type="double">1</Param></Params></Method></MoneyManagement>'
            '<GlobalSLPT><useSameSLPTforBothDirections>true</useSameSLPTforBothDirections><values><globalSL><values type="fixed"><value>0</value></values></globalSL>'
            '<globalPT><values type="fixed"><value>0</value></values></globalPT></values></GlobalSLPT>'
            '<Rules><Events><Event key="OnInit" /><Event key="OnBarUpdate">' + "".join(reglas) + '</Event><Event key="OnDeinit" /></Events></Rules>'
            f'<Variables>{vars_xml}</Variables><Datas>{datas}</Datas></Strategy></StrategyFile>')


def empaquetar(xml: str, destino: Path):
    destino.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("META-INF/MANIFEST.MF", "Manifest-Version: 1.0\r\n\r\n")
        z.writestr("version.txt", "1")
        z.writestr("strategy_Portfolio.xml", xml)


# ---------------------------------------------------------------------------------------------------------- familias
def _hora(h, m, desfase):
    return (h + desfase) % 24, m


def _vars_base():
    return [("Shift0", "int", 0, "ParamTypeShift"), ("Shift1", "int", 1, "ParamTypeShift"),
            ("Verdadero", "boolean", "true", "ParamTypeBoolean"), ("Falso", "boolean", "false", "ParamTypeBoolean"),
            ("PeriodoATR", "int", 20, "ParamTypePeriod"), ("MultStop", "double", 1.0, "ParamTypeConstant")]


def _a_la_hora(hvar, mvar):
    return [op2("Equals", tiempo("BarHour", 0, "Shift0"), num(hvar)), op2("Equals", tiempo("BarMinute", 0, "Shift0"), num(mvar))]


def _stop(lado):
    """Stop a 1·ATR20 diario del cierre de la vela previa a la entrada, del lado contrario a la posición."""
    return op2("Minus" if lado > 0 else "Plus", precio("Close", 0, "Shift1"),
               op2("Multiplication", num("MultStop"), atr(1, "PeriodoATR", "Shift1")))


def noche_rth(nombre, inst, k, desfase, lado=1):
    """F01 (lado=+1) y G01 (lado=-1): a las 15:59 ET, si (cierre 15:58 - apertura 09:30) < -k·ATR20 diario (F01) o > +k·ATR20 (G01),
    entra a favor de `lado`; sale a las 09:31 ET del día siguiente; stop 1,0·ATR20.
    La apertura de las 09:30 se GUARDA en una variable a esa hora (contar velas hacia atrás fallaba en los días con minutos faltantes de
    Dukascopy: 445 de 3.711 en NQ); la marca AperturaHoy se borra en la hora 0 de los datos (17:00 ET) y habilita la entrada."""
    h_ap, m_ap = _hora(9, 30, desfase); h_ent, m_ent = _hora(15, 59, desfase); h_sal, m_sal = _hora(9, 31, desfase)
    guardar = regla("Guardar apertura", y(*_a_la_hora("HoraApertura", "MinutoApertura")),
                    asignar("AperturaRTH", "double", precio("Open", 0, "Shift0")) + asignar("AperturaHoy", "boolean", booleano("Verdadero")))
    borrar = regla("Borrar marca", op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraCero")),
                   asignar("AperturaHoy", "boolean", booleano("Falso")))
    mov = op2("Minus", precio("Close", 0, "Shift1"), var_num("AperturaRTH"))
    umbral = op2("Multiplication", num("UmbralK"), atr(1, "PeriodoATR", "Shift1"))
    cond = y(*_a_la_hora("HoraEntrada", "MinutoEntrada"), var_bool("AperturaHoy"),
             op2("IsLower", mov, umbral) if lado > 0 else op2("IsGreater", mov, umbral), no_posicion())
    salida = y(*_a_la_hora("HoraSalida", "MinutoSalida"), posicion(lado))
    tag = "Long" if lado > 0 else "Short"
    reglas = [borrar, guardar, regla(f"{tag} entry", cond, entrar_mercado(lado, _stop(lado))), regla(f"{tag} exit", salida, cerrar(lado))]
    variables = _vars_base() + [
        ("AperturaRTH", "double", 0, "ParamTypeConstant"), ("AperturaHoy", "boolean", "false", "ParamTypeBoolean"),
        ("HoraApertura", "double", h_ap, "ParamTypeConstant"), ("MinutoApertura", "double", m_ap, "ParamTypeConstant"),
        ("HoraCero", "double", 0, "ParamTypeConstant"),
        ("HoraEntrada", "double", h_ent, "ParamTypeConstant"), ("MinutoEntrada", "double", m_ent, "ParamTypeConstant"),
        ("HoraSalida", "double", h_sal, "ParamTypeConstant"), ("MinutoSalida", "double", m_sal, "ParamTypeConstant"),
        ("UmbralK", "double", -k if lado > 0 else k, "ParamTypeConstant")]
    return estrategia(nombre, reglas, variables, charts=2)


def f01(nombre, inst, celda, desfase):
    return noche_rth(nombre, inst, celda.get("k", 0.0), desfase, 1)


def g01(nombre, inst, celda, desfase):
    return noche_rth(nombre, inst, celda["k"], desfase, -1)


def f02(nombre, inst, celda, desfase):
    """F02: compra a las 18:01 ET (reapertura de Globex) si el día regular (apertura 09:30 -> apertura de la vela de las 16:00) cerró
    < -k·ATR20 diario; venta 09:31 ET; stop 1,0·ATR20. Apertura y cierre regulares se GUARDAN en variables a su hora; la marca se borra
    a las 08:00 ET (antes de la apertura) para que la entrada de las 18:01, que cae en el día siguiente de los datos, la vea.
    El ATR[1] del gráfico D1 a las 18:01 es la sesión que cerró a las 17:00 (ya terminada: sin mirar el futuro).
    Viernes: la marca sobrevive al fin de semana y la entrada es el domingo 18:01, salida lunes 09:31."""
    k = celda.get("k", 0.0)
    h_ap, m_ap = _hora(9, 30, desfase); h_ci, m_ci = _hora(16, 0, desfase); h_ent, m_ent = _hora(18, 1, desfase)
    h_sal, m_sal = _hora(9, 31, desfase); h_bo, _ = _hora(8, 0, desfase)
    borrar = regla("Borrar marca", y(*_a_la_hora("HoraBorrar", "MinutoCero")),
                   asignar("AperturaHoy", "boolean", booleano("Falso")) + asignar("CierreHoy", "boolean", booleano("Falso")))
    g_ap = regla("Guardar apertura", y(*_a_la_hora("HoraApertura", "MinutoApertura")),
                 asignar("AperturaRTH", "double", precio("Open", 0, "Shift0")) + asignar("AperturaHoy", "boolean", booleano("Verdadero")))
    g_ci = regla("Guardar cierre", y(*_a_la_hora("HoraCierre", "MinutoCierre"), var_bool("AperturaHoy")),
                 asignar("CierreRTH", "double", precio("Open", 0, "Shift0")) + asignar("CierreHoy", "boolean", booleano("Verdadero")))
    # 2026-11-30: la reapertura de Dukascopy no siempre tiene vela 18:01 (2024-25 abre 18:05-18:07; 2012 y 2015-17 sin sesión nocturna):
    # se entra en la PRIMERA vela entre 18:01 y 19:59 ET y la marca se consume ahí (una sola entrada por noche, aunque salte el stop).
    ventana = '<Item key="OR"><Block>' + y(op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraEntrada")),
                                         op2("IsGreater", tiempo("BarMinute", 0, "Shift0"), num("MinutoCero"))) + \
              '</Block><Block>' + op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraEntrada2")) + '</Block></Item>'
    cond = y(ventana, var_bool("CierreHoy"),
             op2("IsLower", op2("Minus", var_num("CierreRTH"), var_num("AperturaRTH")),
                 op2("Multiplication", num("UmbralK"), atr(1, "PeriodoATR", "Shift1"))),
             no_posicion())
    consumir = regla("Consumir marca", ventana, asignar("CierreHoy", "boolean", booleano("Falso")))
    salida = y(*_a_la_hora("HoraSalida", "MinutoSalida"), posicion(1))
    reglas = [borrar, g_ap, g_ci, regla("Long entry", cond, entrar_mercado(1, _stop(1))), consumir, regla("Long exit", salida, cerrar(1))]
    variables = _vars_base() + [
        ("AperturaRTH", "double", 0, "ParamTypeConstant"), ("CierreRTH", "double", 0, "ParamTypeConstant"),
        ("AperturaHoy", "boolean", "false", "ParamTypeBoolean"), ("CierreHoy", "boolean", "false", "ParamTypeBoolean"),
        ("HoraBorrar", "double", h_bo, "ParamTypeConstant"), ("MinutoCero", "double", 0, "ParamTypeConstant"),
        ("HoraApertura", "double", h_ap, "ParamTypeConstant"), ("MinutoApertura", "double", m_ap, "ParamTypeConstant"),
        ("HoraCierre", "double", h_ci, "ParamTypeConstant"), ("MinutoCierre", "double", m_ci, "ParamTypeConstant"),
        ("HoraEntrada", "double", h_ent, "ParamTypeConstant"), ("HoraEntrada2", "double", (h_ent + 1) % 24, "ParamTypeConstant"),
        ("HoraSalida", "double", h_sal, "ParamTypeConstant"), ("MinutoSalida", "double", m_sal, "ParamTypeConstant"),
        ("UmbralK", "double", -k, "ParamTypeConstant")]
    return estrategia(nombre, reglas, variables, charts=2)


def f05(nombre, inst, celda, desfase):
    """F05: el viernes a las 15:59 ET compra si (cierre 15:58 - cierre 15:58 del viernes anterior) < -k·ATR20 diario; vende al primer
    15:59 ET de un día que no sea viernes (el lunes, o el martes si el lunes es feriado); sin stop (el catálogo no lo fija).
    Orden de reglas: salida, entrada y recién después se guarda el cierre del viernes (la entrada compara contra la semana anterior).
    Con la variable en 0 (primera semana) no hay entrada."""
    k = celda.get("k", 0.0)
    h_ent, m_ent = _hora(15, 59, desfase)
    es_viernes = op2("Equals", tiempo("BarDayOfWeek", 0, "Shift0"), num("Viernes"))
    cond = y(*_a_la_hora("HoraEntrada", "MinutoEntrada"), es_viernes, op2("IsGreater", var_num("CierreViernes"), num("Cero")),
             op2("IsLower", op2("Minus", precio("Close", 0, "Shift1"), var_num("CierreViernes")),
                 op2("Multiplication", num("UmbralK"), atr(1, "PeriodoATR", "Shift1"))), no_posicion())
    guardar = regla("Guardar viernes", y(*_a_la_hora("HoraEntrada", "MinutoEntrada"), es_viernes),
                    asignar("CierreViernes", "double", precio("Close", 0, "Shift1")))
    salida = y(*_a_la_hora("HoraEntrada", "MinutoEntrada"), no(es_viernes), posicion(1))
    reglas = [regla("Long exit", salida, cerrar(1)), regla("Long entry", cond, entrar_mercado(1, None)), guardar]
    variables = _vars_base() + [
        ("CierreViernes", "double", 0, "ParamTypeConstant"), ("Viernes", "double", 5, "ParamTypeConstant"),
        ("Cero", "double", 0, "ParamTypeConstant"),
        ("HoraEntrada", "double", h_ent, "ParamTypeConstant"), ("MinutoEntrada", "double", m_ent, "ParamTypeConstant"),
        ("UmbralK", "double", -k, "ParamTypeConstant")]
    return estrategia(nombre, reglas, variables, charts=2)




# ---------------------------------------------------------------------------------------------- tanda 3 (2026-11-30, ADENDA_V3)
# Patrón de ventana: Dukascopy tiene minutos faltantes y reaperturas tardías, así que «a las HH:MM» se implementa como «en la primera
# vela de la ventana» con una marca que se consume (una evaluación por día). Las horas de la ventana son horas de los datos (NY + 7 h).
def _o(*items):
    return '<Item key="OR">' + "".join(f"<Block>{i}</Block>" for i in items) + "</Item>"


def _en_horas(horas_vars):
    """Vela en alguna de las horas (variables con la hora de los datos)."""
    return _o(*[op2("Equals", tiempo("BarHour", 0, "Shift0"), num(v)) for v in horas_vars]) if len(horas_vars) > 1 else \
        op2("Equals", tiempo("BarHour", 0, "Shift0"), num(horas_vars[0]))


def _horas(desde_h, hasta_h, desfase, pref):
    """Horas NY [desde_h, hasta_h] (inclusive, puede cruzar medianoche) → variables (nombre, valor) en hora de los datos."""
    hs, h = [], desde_h
    while True:
        hs.append((h + desfase) % 24)
        if h == hasta_h: break
        h = (h + 1) % 24
    return [(f"{pref}{i}", "double", v, "ParamTypeConstant") for i, v in enumerate(hs)]


def _dir(cont, signo_mov):
    """Lado de la operación: a favor del movimiento (cont) o en contra (rev)."""
    return signo_mov if cont else -signo_mov


def sesion_tras_asia(nombre, inst, celda, desfase, salida=(9, 29)):
    """F03 (índices), F17 (oro) y F18 (euro): referencia = apertura de la primera vela entre 18:00 y 19:59 ET; a la primera vela entre
    03:00 y 03:59 ET, mov = Close[1] − referencia; si mov > u·ATR20 → a favor (cont: compra) o en contra (rev: venta); si mov < −u·ATR20,
    al revés. Salida a la hora `salida` ET (F03 09:29; F17/F18 08:20); stop 0,5·ATR20 diario. Una evaluación por noche."""
    u, cont = celda["u"], celda["sentido"] == "cont"
    v_ref = _horas(18, 19, desfase, "HRef"); v_ent = _horas(3, 3, desfase, "HEnt")
    h_bo, _ = _hora(12, 0, desfase); h_sal, m_sal = _hora(*salida, desfase)
    borrar = regla("Borrar marcas", op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraBorrar")),
                   asignar("RefHoy", "boolean", booleano("Falso")) + asignar("Evaluada", "boolean", booleano("Falso")))
    guardar = regla("Guardar referencia", y(_en_horas([n for n, *_ in v_ref]), no(var_bool("RefHoy"))),
                    asignar("Ref", "double", precio("Open", 0, "Shift0")) + asignar("RefHoy", "boolean", booleano("Verdadero")))
    ventana = y(_en_horas([n for n, *_ in v_ent]), var_bool("RefHoy"), no(var_bool("Evaluada")), no_posicion())
    mov = op2("Minus", precio("Close", 0, "Shift1"), var_num("Ref"))
    umbral = op2("Multiplication", num("UmbralU"), atr(1, "PeriodoATR", "Shift1"))
    sube = op2("IsGreater", mov, umbral)
    baja = op2("IsLower", mov, op2("Multiplication", num("MenosU"), atr(1, "PeriodoATR", "Shift1")))
    lado_sube, lado_baja = _dir(cont, 1), _dir(cont, -1)
    def _stop(lado):
        return op2("Minus" if lado > 0 else "Plus", precio("Close", 0, "Shift1"),
                   op2("Multiplication", num("MultStopMedio"), atr(1, "PeriodoATR", "Shift1")))
    e1 = regla("Entrada si sube", y(ventana, sube), entrar_mercado(lado_sube, _stop(lado_sube)))
    e2 = regla("Entrada si baja", y(ventana, baja), entrar_mercado(lado_baja, _stop(lado_baja)))
    consumir = regla("Consumir", y(_en_horas([n for n, *_ in v_ent]), var_bool("RefHoy")), asignar("Evaluada", "boolean", booleano("Verdadero")))
    sal_h = y(*_a_la_hora("HoraSalida", "MinutoSalida"))
    reglas = [borrar, guardar, e1, e2, consumir,
              regla("Long exit", y(sal_h, posicion(1)), cerrar(1)), regla("Short exit", y(sal_h, posicion(-1)), cerrar(-1))]
    variables = _vars_base() + v_ref + v_ent + [
        ("Ref", "double", 0, "ParamTypeConstant"), ("RefHoy", "boolean", "false", "ParamTypeBoolean"),
        ("Evaluada", "boolean", "false", "ParamTypeBoolean"), ("HoraBorrar", "double", h_bo, "ParamTypeConstant"),
        ("HoraSalida", "double", h_sal, "ParamTypeConstant"), ("MinutoSalida", "double", m_sal, "ParamTypeConstant"),
        ("UmbralU", "double", u, "ParamTypeConstant"), ("MenosU", "double", -u, "ParamTypeConstant"),
        ("MultStopMedio", "double", 0.5, "ParamTypeConstant")]
    return estrategia(nombre, reglas, variables, charts=2)


def f03(nombre, inst, celda, desfase):
    return sesion_tras_asia(nombre, inst, celda, desfase, (9, 29))


def f17(nombre, inst, celda, desfase):
    return sesion_tras_asia(nombre, inst, celda, desfase, (8, 20))


f18 = f17


def f19(nombre, inst, celda, desfase):
    """F19: si la sesión CME previa (vela D1 [1], 17:00–17:00 ET) tuvo rango > k·ATR20 de antes de ese día (ATR[2]), en la primera vela
    entre 09:31 y 09:59 ET entra a favor (cont) o en contra (rev) del sentido de esa sesión (Close[1] vs Open[1] del D1).
    Salida 15:55 ET; stop 0,5·ATR20 (ATR[1]). Una evaluación por día."""
    k, cont = celda["k"], celda["sentido"] == "cont"
    h_ent, _ = _hora(9, 31, desfase); h_bo, _ = _hora(8, 0, desfase); h_sal, m_sal = _hora(15, 55, desfase)
    ventana = y(op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraEntrada")),
                op2("IsGreater", tiempo("BarMinute", 0, "Shift0"), num("Treinta")), no(var_bool("Evaluada")), no_posicion())
    rango = op2("IsGreater", op2("Minus", precio("High", 1, "Shift1"), precio("Low", 1, "Shift1")),
                op2("Multiplication", num("UmbralK"), atr(1, "PeriodoATR", "Shift2")))
    alcista = op2("IsGreater", precio("Close", 1, "Shift1"), precio("Open", 1, "Shift1"))
    bajista = op2("IsLower", precio("Close", 1, "Shift1"), precio("Open", 1, "Shift1"))
    def _stop(lado):
        return op2("Minus" if lado > 0 else "Plus", precio("Close", 0, "Shift1"),
                   op2("Multiplication", num("MultStopMedio"), atr(1, "PeriodoATR", "Shift1")))
    l1, l2 = _dir(cont, 1), _dir(cont, -1)
    reglas = [regla("Borrar marca", op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraBorrar")), asignar("Evaluada", "boolean", booleano("Falso"))),
              regla("Entrada tras alcista", y(ventana, rango, alcista), entrar_mercado(l1, _stop(l1))),
              regla("Entrada tras bajista", y(ventana, rango, bajista), entrar_mercado(l2, _stop(l2))),
              regla("Consumir", y(op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraEntrada")),
                                  op2("IsGreater", tiempo("BarMinute", 0, "Shift0"), num("Treinta"))), asignar("Evaluada", "boolean", booleano("Verdadero"))),
              regla("Long exit", y(*_a_la_hora("HoraSalida", "MinutoSalida"), posicion(1)), cerrar(1)),
              regla("Short exit", y(*_a_la_hora("HoraSalida", "MinutoSalida"), posicion(-1)), cerrar(-1))]
    variables = _vars_base() + [
        ("Shift2", "int", 2, "ParamTypeShift"), ("Evaluada", "boolean", "false", "ParamTypeBoolean"),
        ("HoraEntrada", "double", h_ent, "ParamTypeConstant"), ("Treinta", "double", 30, "ParamTypeConstant"),
        ("HoraBorrar", "double", h_bo, "ParamTypeConstant"),
        ("HoraSalida", "double", h_sal, "ParamTypeConstant"), ("MinutoSalida", "double", m_sal, "ParamTypeConstant"),
        ("UmbralK", "double", k, "ParamTypeConstant"), ("MultStopMedio", "double", 0.5, "ParamTypeConstant")]
    return estrategia(nombre, reglas, variables, charts=2)


def g07(nombre, inst, celda, desfase):
    """G07: referencia = apertura de la primera vela entre 18:00 y 19:59 ET. Entre 20:00 y 00:59 ET, la primera vez que Close[1] se aleja
    más de k·ATR20 de la referencia, entra EN CONTRA. Salida 02:00 ET; stop 0,5·ATR20. Una entrada por noche."""
    k = celda["k"]
    v_ref = _horas(18, 19, desfase, "HRef"); v_ent = _horas(20, 0, desfase, "HEnt")
    h_bo, _ = _hora(12, 0, desfase); h_sal, m_sal = _hora(2, 0, desfase)
    borrar = regla("Borrar marcas", op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraBorrar")),
                   asignar("RefHoy", "boolean", booleano("Falso")) + asignar("Hecha", "boolean", booleano("Falso")))
    guardar = regla("Guardar referencia", y(_en_horas([n for n, *_ in v_ref]), no(var_bool("RefHoy"))),
                    asignar("Ref", "double", precio("Open", 0, "Shift0")) + asignar("RefHoy", "boolean", booleano("Verdadero")))
    ventana = y(_en_horas([n for n, *_ in v_ent]), var_bool("RefHoy"), no(var_bool("Hecha")), no_posicion())
    mov = op2("Minus", precio("Close", 0, "Shift1"), var_num("Ref"))
    sube = op2("IsGreater", mov, op2("Multiplication", num("UmbralK"), atr(1, "PeriodoATR", "Shift1")))
    baja = op2("IsLower", mov, op2("Multiplication", num("MenosK"), atr(1, "PeriodoATR", "Shift1")))
    def _stop(lado):
        return op2("Minus" if lado > 0 else "Plus", precio("Close", 0, "Shift1"),
                   op2("Multiplication", num("MultStopMedio"), atr(1, "PeriodoATR", "Shift1")))
    marca = asignar("Hecha", "boolean", booleano("Verdadero"))
    reglas = [borrar, guardar,
              regla("Venta si sube", y(ventana, sube), entrar_mercado(-1, _stop(-1)) + marca),
              regla("Compra si baja", y(ventana, baja), entrar_mercado(1, _stop(1)) + marca),
              regla("Long exit", y(*_a_la_hora("HoraSalida", "MinutoSalida"), posicion(1)), cerrar(1)),
              regla("Short exit", y(*_a_la_hora("HoraSalida", "MinutoSalida"), posicion(-1)), cerrar(-1))]
    variables = _vars_base() + v_ref + v_ent + [
        ("Ref", "double", 0, "ParamTypeConstant"), ("RefHoy", "boolean", "false", "ParamTypeBoolean"),
        ("Hecha", "boolean", "false", "ParamTypeBoolean"), ("HoraBorrar", "double", h_bo, "ParamTypeConstant"),
        ("HoraSalida", "double", h_sal, "ParamTypeConstant"), ("MinutoSalida", "double", m_sal, "ParamTypeConstant"),
        ("UmbralK", "double", k, "ParamTypeConstant"), ("MenosK", "double", -k, "ParamTypeConstant"),
        ("MultStopMedio", "double", 0.5, "ParamTypeConstant")]
    return estrategia(nombre, reglas, variables, charts=2)


def g06(nombre, inst, celda, desfase):
    """G06: fix de Londres (16:00 Londres) aproximado a las 11:00 ET: coincide salvo las ~3 semanas al año en que los cambios de hora de
    Londres y Nueva York no coinciden (los datos están en hora de NY y no permiten la hora de Londres; declarado). Si Close[1] de las
    10:59 − apertura de las 10:00 > u·ATR20, vende en la primera vela de las 11:00; si < −u·ATR20, compra. Salida 12:00 ET; stop 0,5·ATR20."""
    u = celda["u"]
    h_ref, m_ref = _hora(10, 0, desfase); h_ent, _ = _hora(11, 0, desfase); h_sal, m_sal = _hora(12, 0, desfase); h_bo, _ = _hora(8, 0, desfase)
    borrar = regla("Borrar marcas", op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraBorrar")),
                   asignar("RefHoy", "boolean", booleano("Falso")) + asignar("Evaluada", "boolean", booleano("Falso")))
    guardar = regla("Guardar referencia", y(op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraRef")), no(var_bool("RefHoy"))),
                    asignar("Ref", "double", precio("Open", 0, "Shift0")) + asignar("RefHoy", "boolean", booleano("Verdadero")))
    ventana = y(op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraEntrada")), var_bool("RefHoy"), no(var_bool("Evaluada")), no_posicion())
    mov = op2("Minus", precio("Close", 0, "Shift1"), var_num("Ref"))
    sube = op2("IsGreater", mov, op2("Multiplication", num("UmbralU"), atr(1, "PeriodoATR", "Shift1")))
    baja = op2("IsLower", mov, op2("Multiplication", num("MenosU"), atr(1, "PeriodoATR", "Shift1")))
    def _stop(lado):
        return op2("Minus" if lado > 0 else "Plus", precio("Close", 0, "Shift1"),
                   op2("Multiplication", num("MultStopMedio"), atr(1, "PeriodoATR", "Shift1")))
    reglas = [borrar, guardar,
              regla("Venta si sube", y(ventana, sube), entrar_mercado(-1, _stop(-1))),
              regla("Compra si baja", y(ventana, baja), entrar_mercado(1, _stop(1))),
              regla("Consumir", y(op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraEntrada")), var_bool("RefHoy")),
                    asignar("Evaluada", "boolean", booleano("Verdadero"))),
              regla("Long exit", y(*_a_la_hora("HoraSalida", "MinutoSalida"), posicion(1)), cerrar(1)),
              regla("Short exit", y(*_a_la_hora("HoraSalida", "MinutoSalida"), posicion(-1)), cerrar(-1))]
    variables = _vars_base() + [
        ("Ref", "double", 0, "ParamTypeConstant"), ("RefHoy", "boolean", "false", "ParamTypeBoolean"),
        ("Evaluada", "boolean", "false", "ParamTypeBoolean"), ("HoraBorrar", "double", h_bo, "ParamTypeConstant"),
        ("HoraRef", "double", h_ref, "ParamTypeConstant"), ("HoraEntrada", "double", h_ent, "ParamTypeConstant"),
        ("HoraSalida", "double", h_sal, "ParamTypeConstant"), ("MinutoSalida", "double", m_sal, "ParamTypeConstant"),
        ("UmbralU", "double", u, "ParamTypeConstant"), ("MenosU", "double", -u, "ParamTypeConstant"),
        ("MultStopMedio", "double", 0.5, "ParamTypeConstant")]
    return estrategia(nombre, reglas, variables, charts=2)


FAMILIAS = {"F01": f01, "F02": f02, "G01": g01, "F05": f05, "F03": f03, "F17": f17, "F18": f18, "F19": f19, "G06": g06, "G07": g07}


def main(argv=None) -> int:
    fam, out = sys.argv[1], Path(sys.argv[2]); pre = sys.argv[3] if len(sys.argv) > 3 else ""   # pre="NULO_" para el placebo
    import csv
    filas = [r for r in csv.DictReader(open(ROOT / "docs" / "research" / "fabrica_sqx_20261130" / "PLAN_CORRIDAS.csv", encoding="utf-8")) if r["familia"] == fam]
    for r in filas:
        celda = json.loads(r["celda"])
        inst = r["instrumento"]
        desfase = DESFASE_NY.get(inst)
        if desfase is None:
            print("SIN DESFASE FIJO (datos en UTC):", r["estrategia"], "-> se omite hasta clonar el símbolo a EST+07"); continue
        xml = FAMILIAS[fam](pre + r["estrategia"], inst, celda, desfase)
        empaquetar(xml, out / f"{pre}{r['estrategia']}.sqx"); print("escrita", pre + r["estrategia"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
