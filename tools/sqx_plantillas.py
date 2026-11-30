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
SIMBOLO = {"NQ": "NQ_M1_dukas", "ES": "SP_M1_dukas", "YM": "DJ_M1_dukas", "RTY": "USSC2000IDXUSD", "GC": "XAUUSD_M1_dukas",
           "CL": "LIGHTCMDUSD", "EURUSD": "EURUSD_M1_dukas", "USDJPY": "USDJPY_M1_dukas", "GBPUSD": "GBPUSD_M1_dukas",
           "ZB": "USTBONDTRUSD", "NG": "GASCMDUSD", "SI": "XAGUSD", "HG": "COPPERCMDUSD"}
DESFASE_NY = {"NQ": 7, "ES": 7, "YM": 7, "GC": 7, "EURUSD": 7, "USDJPY": 7, "GBPUSD": 7}   # EST+07; los demás en UTC (variable, ver nota)


# ---------------------------------------------------------------------------------------------------------- bloques
def num(var):
    return f'<Item key="Number" name="(NUM) Number" display="#Number#" mI="Other" categoryType="other" returnType="number"><Param key="#Number#" name="Number" type="double" defaultValue="0" controlType="jspinner" minValue="-999999999" maxValue="999999999" step="1" builderStep="1" variable="true">{var}</Param></Item>'


def precio(key, chart, shift_var):
    nombres = {"Open": "(O) Open", "Close": "(C) Close", "High": "(H) High", "Low": "(L) Low"}
    return (f'<Item key="{key}" name="{nombres[key]}" display="{key}[#Shift#]" mI="Price" categoryType="priceValue" returnType="price">'
            f'<Param key="#Chart#" name="Chart" type="data" controlType="dataVar" defaultValue="0">{chart}</Param>'
            f'<Param key="#Shift#" name="Shift" type="int" defaultValue="1" controlType="jspinnerVar" minValue="0" maxValue="100000" paramType="shift" step="1" builderStep="1" variable="true">{shift_var}</Param></Item>')


def tiempo(key, chart, shift_var):
    nombre = {"BarHour": "Bar Hour", "BarMinute": "Bar Minute"}[key]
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
def f01(nombre, inst, k, desfase):
    """F01: compra 15:59 ET si (cierre 15:58 − apertura 09:30) < −k·ATR20 diario; venta 09:31 ET del día siguiente; stop 1,0·ATR20.
    M1: la regla se evalúa al abrir la vela de las 15:59 (Close[1] = cierre de la vela 15:58) y la apertura 09:30 es Open[389]."""
    h_ent, m_ent = (15 + desfase) % 24, 59
    h_sal, m_sal = (9 + desfase) % 24, 31
    h_ap, m_ap = (9 + desfase) % 24, 30
    # 2026-11-30: la apertura de las 09:30 se GUARDA en una variable a esa hora (contar velas hacia atrás fallaba en los días con minutos
    # faltantes de Dukascopy: 445 de 3.711 en NQ); la marca AperturaHoy se borra en la hora 0 de los datos y habilita la entrada.
    guardar = regla("Guardar apertura", y(op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraApertura")),
                                          op2("Equals", tiempo("BarMinute", 0, "Shift0"), num("MinutoApertura"))),
                    asignar("AperturaRTH", "double", precio("Open", 0, "Shift0")) + asignar("AperturaHoy", "boolean", booleano("Verdadero")))
    borrar = regla("Borrar marca", op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraCero")),
                   asignar("AperturaHoy", "boolean", booleano("Falso")))
    cond = y(op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraEntrada")),
             op2("Equals", tiempo("BarMinute", 0, "Shift0"), num("MinutoEntrada")),
             var_bool("AperturaHoy"),
             op2("IsLower", op2("Minus", precio("Close", 0, "Shift1"), var_num("AperturaRTH")),
                 op2("Multiplication", num("MenosK"), atr(1, "PeriodoATR", "Shift1"))),
             no_posicion())
    stop = op2("Minus", precio("Close", 0, "Shift1"), op2("Multiplication", num("MultStop"), atr(1, "PeriodoATR", "Shift1")))
    salida = y(op2("Equals", tiempo("BarHour", 0, "Shift0"), num("HoraSalida")),
               op2("Equals", tiempo("BarMinute", 0, "Shift0"), num("MinutoSalida")), posicion(1))
    reglas = [borrar, guardar, regla("Long entry", cond, entrar_mercado(1, stop)), regla("Long exit", salida, cerrar(1))]
    variables = [("Shift0", "int", 0, "ParamTypeShift"), ("Shift1", "int", 1, "ParamTypeShift"),
                 ("AperturaRTH", "double", 0, "ParamTypeConstant"), ("AperturaHoy", "boolean", "false", "ParamTypeBoolean"),
                 ("Verdadero", "boolean", "true", "ParamTypeBoolean"), ("Falso", "boolean", "false", "ParamTypeBoolean"),
                 ("HoraApertura", "double", h_ap, "ParamTypeConstant"), ("MinutoApertura", "double", m_ap, "ParamTypeConstant"),
                 ("HoraCero", "double", 0, "ParamTypeConstant"),
                 ("HoraEntrada", "double", h_ent, "ParamTypeConstant"), ("MinutoEntrada", "double", m_ent, "ParamTypeConstant"),
                 ("HoraSalida", "double", h_sal, "ParamTypeConstant"), ("MinutoSalida", "double", m_sal, "ParamTypeConstant"),
                 ("MenosK", "double", -k, "ParamTypeConstant"), ("MultStop", "double", 1.0, "ParamTypeConstant"),
                 ("PeriodoATR", "int", 20, "ParamTypePeriod")]
    return estrategia(nombre, reglas, variables, charts=2)


FAMILIAS = {"F01": f01}


def main(argv=None) -> int:
    fam, out = sys.argv[1], Path(sys.argv[2])
    import csv
    filas = [r for r in csv.DictReader(open(ROOT / "docs" / "research" / "fabrica_sqx_20261130" / "PLAN_CORRIDAS.csv", encoding="utf-8")) if r["familia"] == fam]
    for r in filas:
        celda = json.loads(r["celda"])
        inst = r["instrumento"]
        desfase = DESFASE_NY.get(inst)
        if desfase is None:
            print("SIN DESFASE FIJO (datos en UTC):", r["estrategia"], "-> se omite hasta clonar el símbolo a EST+07"); continue
        xml = FAMILIAS[fam](r["estrategia"], inst, celda.get("k", 0.0), desfase)
        empaquetar(xml, out / f"{r['estrategia']}.sqx"); print("escrita", r["estrategia"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
