"""Tanda 1 de ideas baratas para la cartera débil (relectura de fuentes, 2026-12-12).

Estado: experimental. Declara, ANTES de medir nada, una tanda de celdas (idea × mercado) con regla fija, mecanismo, fuente, efecto
de la fuente, frecuencia y costo, y las pasa por el asignador (`presupuesto.evaluar`) y el triage (`triage.rasgos`). No usa retornos.
Pre-registro: docs/research/ideas_baratas_20261212/PREREGISTRO.md. Lista razonada: docs/research/ideas_baratas_20261212/SHORTLIST.md.

Por qué una tanda grande y barata: la cartera débil (PR 219/221) rinde ≈ 0,18 R/mes por idea REAL que entra; las falsas cuestan poco
porque el freno del forward las corta. Con 1 de 40 reales hacen falta ~84 ideas por tanda (nota del hilo de la cartera). Por eso la
tanda junta muchas celdas, pero separa en lotes lo que tiene prima o flujo conocido (lote A) de las reglas genéricas (lote B), que
el libro de factores ya mostró casi sin dirección (F-PROCESO-GENERADOR-V3-SIN-VENTAJA): el lote B entra con el prior de «regla».

Unidades: R = ATR20 de las sesiones previas del mercado (1 R = un ATR20 diario). El bruto y el costo por evento del asignador se
declaran en desvíos del retorno del horizonte (`costo_evento_desvios`); el horizonte de casi todas las celdas es la sesión CME.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from edgelab.generador_prior import presupuesto as P

VERSION = "ideas_baratas_t1_20261212"
MOTIVO_K33 = "IDEAS_BARATAS_T1: spreads estimados declarados en docs/research/ideas_baratas_20261212/PREREGISTRO.md"

# Precio típico y desvío diario del retorno (fracción) 2025-2026, declarados a mano para planificar costo/bruto (no se ajustan).
MERCADO = {
    "ES": (6000, 0.010), "NQ": (21000, 0.013), "YM": (44000, 0.009), "RTY": (2200, 0.015), "EMD": (3100, 0.012),
    "GC": (3500, 0.012), "SI": (38, 0.022), "HG": (4.8, 0.016), "CL": (65, 0.022), "NG": (3.5, 0.035),
    "6E": (1.15, 0.0045), "6B": (1.33, 0.005), "ZN": (111, 0.0035), "ZB": (115, 0.007),
}
CLASE = {**{s: "Equity_US" for s in ("ES", "NQ", "YM", "RTY", "EMD")}, **{s: "Rates" for s in ("ZN", "ZB")},
         **{s: "FX" for s in ("6E", "6B")}, **{s: "Metals" for s in ("GC", "SI", "HG")}, **{s: "Energy" for s in ("CL", "NG")}}
NO_EQUITY = ("GC", "SI", "HG", "CL", "NG", "6E", "6B", "ZN", "ZB")
# Spot sin costo canónico: fricción ida y vuelta declarada como fracción del precio (spread típico Dukascopy + deslizamiento).
SPOT_FRIC = {"USDJPY": 0.6e-4, "EURJPY": 1.2e-4, "GBPJPY": 1.8e-4, "AUDJPY": 1.6e-4, "CHFJPY": 2.0e-4}
SPOT_FRIC["DAX"] = 1.5 / 23000          # DEUIDXEUR (CFD Dukascopy): sin costo canónico, 1,5 puntos ida y vuelta declarados
SPOT_SD = {"USDJPY": 0.006, "EURJPY": 0.007, "GBPJPY": 0.008, "AUDJPY": 0.009, "CHFJPY": 0.007, "DAX": 0.012}
CLASE.update({x: "FX_spot" for x in ("USDJPY", "EURJPY", "GBPJPY", "AUDJPY", "CHFJPY")}, DAX="Equity_EU")


@dataclass
class Idea:
    id: str                  # MECANISMO__MERCADO
    lote: str                # A (prima o flujo conocido) | B (regla genérica del catálogo)
    mecanismo: str           # quién paga
    fuente: str
    publicado: bool
    mercado: str
    regla: str               # entrada, salida, sentido: fija antes de medir
    datos: str
    tipo: str                # economico | mixto | regla
    origen: str = ""         # transferencia_misma_clase | transferencia_otra_clase | plantilla_terceros | ""
    efecto_fuente: float = 0.0   # bruto por evento en desvíos del horizonte, según la fuente (antes de achicar)
    horizonte_sd: float = 1.0    # desvío del horizonte en desvíos DIARIOS (0,4 = un tramo de ~4 h)
    eventos_mes: float = 0.0
    familia_corr: str = ""   # mercado/horario/mecanismo: lo que comparte con otras celdas
    antecedente: str = ""
    desc_ya_mirado: bool = False   # la DESC de esta celda ya se usó para elegirla: la cartera debe medirla sólo en REP
    calc: dict = field(default_factory=dict)


# Spread en ticks con que se pre-registraron T1 y T2; medidos después (2026-12-17). La tanda congelada no cambia de celdas.
SPREAD_AL_REGISTRAR = {"CL": 1.0, "NG": 2.0, "HG": 2.0, "SI": 2.0, "ZN": 1.0, "ZB": 1.0}


def _costo_desvios(mercado: str, horizonte_sd: float) -> float:
    from edgelab import costos
    if mercado in SPOT_FRIC:
        return SPOT_FRIC[mercado] / (SPOT_SD[mercado] * horizonte_sd)
    precio, sd = MERCADO[mercado]
    if mercado in SPREAD_AL_REGISTRAR:
        return (costos.friccion_rt_ticks(mercado, incluye_spread=False) + SPREAD_AL_REGISTRAR[mercado]) * costos.tick_size(mercado) / precio / (sd * horizonte_sd)
    with costos.estimados_permitidos(MOTIVO_K33):
        return P.costo_evento_desvios(mercado, precio, sd * horizonte_sd)


def _lote_a() -> list[Idea]:
    I = []
    # A1 gotobi: regla F15 congelada (SQX tanda 4) en USDJPY; transferencia a los cruces del yen.
    g = ("Demanda de dólares de importadores japoneses antes del fixing de Tokio (09:55 JST) en días de liquidación 5/10/15/20/25",
         "Ito y Yamada (2017), Bessho et al.; F15 de la fábrica SQX (DESC t +2,73 con fricción corregida)")
    I.append(Idea("GOTOBI__USDJPY", "A", g[0], g[1], True, "USDJPY",
                  "días gotobi hábiles de Tokio (lun-jue): compra 03:00 JST, venta 09:55 JST; stop 0,5·ATR20 (F15__USDJPY__e0300)",
                  "Dukascopy USDJPY M1", "economico", "", 0.126, 1.0, 3.9, "FX/Tokio/flujo-fixing",
                  "F15__USDJPY__e0300 APROBADA_V4, SELECCION_V3 n.º 1, REP sin leer", desc_ya_mirado=True))
    for x in ("EURJPY", "GBPJPY", "AUDJPY", "CHFJPY"):
        I.append(Idea(f"GOTOBI__{x}", "A", g[0] + " (pata yen del cruce)", g[1], True, x,
                      "igual que GOTOBI__USDJPY, compra del cruce (yen vendido)", "cruces del yen HF (PR 214, sólo meses DESC/REP)",
                      "economico", "transferencia_misma_clase", 0.126, 1.0, 3.9, "FX/Tokio/flujo-fixing", "transferencia de F15"))
    # A2 temporada de resultados: prima de anuncio agregada.
    for s in ("ES", "RTY"):
        I.append(Idea(f"TEMPORADA_RESULTADOS__{s}", "A",
                      "Prima por cargar el riesgo de anuncios: los días con muchos anuncios de resultados pagan más (riesgo no diversificable)",
                      "Savor y Wilson (2016); Barber, De George, Lehavy y Trueman (2013)", True, s,
                      "semanas (lunes apertura CME → viernes 16:00 NY) cuyo lunes cae entre el día 10 y el 45 corridos después del "
                      "cierre de trimestre: compra; se mide el exceso sobre la deriva media semanal de las demás semanas", "NT8 M1",
                      "economico", "", 0.11, 5 ** 0.5, 2.7, "Equity_US/semana/prima-anuncio", "sin antecedente en el libro"))
    # A3 víspera de feriado (pista viva de GEN_SESION2: +0,045 neto, p 0,082).
    I.append(Idea("PRE_FERIADO__ES_RTY", "A", "Optimismo y cierre de cortos antes del feriado; menor oferta de liquidez",
                  "Ariel (1990), Lakonishok y Smidt (1988); F-GEN-SESION2 (DESC +0,045 neto)", True, "ES",
                  "sesión hábil previa a un feriado de NYSE: compra a la apertura CME, venta 16:00 NY; canasta ES+RTY",
                  "NT8 M1", "economico", "", 0.25, 1.0, 0.75, "Equity_US/sesion/calendario", "F-GEN-SESION2 (PISTA)",
                  desc_ya_mirado=True))
    # A4 rolo de índices de materias primas (GSCI/BCOM): venta del contrato cercano en la ventana de rolo.
    for s in ("CL", "NG", "HG", "GC", "SI"):
        I.append(Idea(f"ROLO_INDICES__{s}", "A",
                      "Los fondos índice de materias primas venden el contrato cercano en los días hábiles 5 a 9 del mes; los que dan "
                      "liquidez cobran (front-running del rolo)", "Mou (2011); Bessembinder, Carrion, Tuttle y Venkataraman (2016)",
                      True, s, "ventana de rolo (días hábiles 5 a 9 del mes; en GC/SI/HG sólo los meses de rolo del GSCI): venta del contrato "
                      "cercano a la apertura CME del día 5, recompra 16:00 NY del día 9; si la ventana tiene empalme (K68) no se opera; "
                      "exceso sobre la deriva de las demás ventanas de 5 sesiones", "NT8 M1", "economico", "", 0.08, 5 ** 0.5,
                      1.0 if s in ("CL", "NG") else 0.42,
                      f"{CLASE[s]}/5 sesiones/flujo-rolo", "sin antecedente en el libro"))
    # A5 IBS transferido dentro de índices (F-ATH-IBS-NQ-REPLICA vivo en NQ; F-CARRIL2 no transfiere fuera de acciones).
    for s in ("ES", "YM", "RTY", "EMD"):
        I.append(Idea(f"IBS__{s}", "A", "Provisión de liquidez al cierre tras una sesión vendedora (reversión corta en índices)",
                      "Connors; F-ATH-IBS-NQ-REPLICA (NQ)", True, s,
                      "compra 15:55 NY si IBS 09:30-15:55 < 0,10; venta 15:55 del primer día con IBS > 0,5 (regla de NQ congelada)",
                      "NT8 M1", "mixto", "transferencia_misma_clase", 0.10, 1.4, 3.0, "Equity_US/cierre/reversion",
                      "transferencia de F-ATH-IBS-NQ-REPLICA"))
    I.append(Idea("IBS__DAX", "A", "Provisión de liquidez al cierre tras una sesión vendedora (reversión corta en índices)",
                  "Connors; F-ATH-IBS-NQ-REPLICA (NQ)", True, "DAX",
                  "compra 5 min antes del cierre de Xetra (17:30 CET) si IBS 09:00-17:25 < 0,10; venta igual el primer día con IBS > 0,5",
                  "Dukascopy DEUIDXEUR M1", "mixto", "transferencia_misma_clase", 0.10, 1.4, 3.0, "Equity_EU/cierre/reversion",
                  "transferencia de F-ATH-IBS-NQ-REPLICA a otro índice"))
    # A6 canasta de rupturas semanales multi-activo (F-TURTLES-ORO-MESETA-B: sólo como canasta con >= 4 ops/mes).
    I.append(Idea("RUPTURA_SEMANAL__CANASTA9", "A", "Prima de tendencia en futuros (cobertura y flujos lentos)",
                  "Moskowitz, Ooi y Pedersen (2012); F-TURTLES-ORO-MESETA-B", True, "GC",
                  "Donchian 55/20 sobre cierres de viernes, igual peso por riesgo en GC SI HG CL NG 6E 6B ZN ZB; una sola hipótesis",
                  "NT8 M1", "economico", "", 0.06, 2.2, 4.0, "multiactivo/semanal/tendencia", "F-TURTLES-ORO-MESETA-B"))
    # A7 VIX alto: la provisión de liquidez cobra más en estrés.
    for s in ("ES", "RTY"):
        I.append(Idea(f"VIX_ALTO__{s}", "A", "Con VIX alto la liquidez escasea y quien la da cobra más (reversión con prima)",
                      "Nagel (2012)", True, s, "primer cierre con VIX sobre su percentil 80 de 252 días (el previo no lo estaba): compra a la "
                      "apertura CME siguiente, venta 16:00 NY 5 sesiones después; exceso sobre la deriva de 5 sesiones",
                      "NT8 M1 + CBOE diario", "economico", "", 0.06, 5 ** 0.5, 1.0,
                      "Equity_US/5 sesiones/prima-liquidez", "F-C2VZ (compresión, sentido opuesto) y F-FLUJOS-INST eVRP: distinto"))
    return I


# Lote B: una regla fija por condición del catálogo (PR 216), sólo fuera de índices (reversión intradía en índices: NO_REPETIR).
REGLAS_B = {   # (condición, mecanismo, fuente, regla, efecto de la fuente en desvíos del horizonte de 5 sesiones, eventos/mes)
    "ESTIRADO_REV": ("lejos_media", "Quien da liquidez a un precio estirado cobra la vuelta (reversión corta)", "Nagel (2012); Jegadeesh (1990)",
                     "vende si cierre d-1 > media10 + 1,5·ATR20 (compra si < media10 − 1,5·ATR20)", 0.04, 2.5),
    "RACHA_REV": ("racha_3", "Tres cierres en el mismo sentido agotan el flujo de un lado", "Lo y MacKinlay (1990)",
                  "en contra de la racha de 3 cierres", 0.03, 4.0),
    "EXTREMO10_TEND": ("max_10", "Tendencia de corto plazo por cobertura y flujos lentos", "Moskowitz, Ooi y Pedersen (2012)",
                       "compra si cierre d-1 en máximo de 10 sesiones, vende si en mínimo", 0.04, 3.2),
    "SHOCK_REV": ("expansion_rango", "Tras un día de shock la liquidación forzada sobrerreacciona", "Nagel (2012); Campbell, Grossman y Wang (1993)",
                  "si rango d-1 > 2·ATR20, en contra del sentido de d-1 (cierre − apertura)", 0.06, 0.35),
}
MERCADOS_B = NO_EQUITY + ("USDJPY", "EURJPY", "GBPJPY", "AUDJPY", "DAX")
SESIONES_B = 5   # tenencia fija de 5 sesiones (apertura de d → 16:00 NY de d+4), elegida por la puerta de costo antes de medir


def _lote_b() -> list[Idea]:
    I = []
    for k, (cond, mec, fu, regla, ef, ev) in REGLAS_B.items():
        for s in MERCADOS_B:
            datos = "NT8 M1" if s in MERCADO else ("Dukascopy DEUIDXEUR M1" if s == "DAX" else "Dukascopy USDJPY / cruces del yen (PR 214)")
            I.append(Idea(f"{k}__{s}", "B", mec, fu, True, s,
                          f"{regla}; entra a la apertura de la sesión d, sale 16:00 NY (17:30 CET en DAX) de d+4 [condición {cond} del "
                          f"catálogo v1; una posición por mercado y regla, sin superponer]", datos, "regla", "",
                          ef, SESIONES_B ** 0.5, ev, f"{CLASE[s]}/5 sesiones/{k.split('_')[-1].lower()}",
                          "F-PROCESO-GENERADOR-V3 y F-MULTIACTIVO-MECANISMOS (genéricas sin dirección): prior de regla"))
    return I


def ideas() -> list[Idea]:
    return _lote_a() + _lote_b()


def evaluar(I: list[Idea] | None = None) -> list[Idea]:
    """Bruto achicado (McLean-Pontiff), costo de `costos.py` en desvíos del horizonte, potencia de lápiz y decisión del asignador."""
    from edgelab.generador_prior.triage import rasgos, puntaje, banda
    I = ideas() if I is None else I
    for i in I:
        bruto = P.bruto_esperado(i.efecto_fuente, i.publicado)
        costo = _costo_desvios(i.mercado, i.horizonte_sd)
        n_desc, n_rep = int(i.eventos_mes * 146), int(i.eventos_mes * 42)   # 146 meses DESC y 42 REP en NT8 (PR 216)
        if i.desc_ya_mirado:
            n_desc = 0
        beta, det = P.potencia_lapiz(n_desc, max(n_rep, 1), bruto, 1.0, competidoras=1, publicado=None, mde_max=None)
        conf = det['mde80'] <= 0.1
        c = P.Candidata(i.id, i.tipo, beta, i.origen, bruto_evento=bruto, costo_evento=costo, nota=i.fuente)
        P.evaluar(c)
        r = rasgos(f"{i.mecanismo}. {i.regla}. {i.fuente}")
        i.calc = dict(bruto=round(bruto, 4), costo=round(costo, 4), beta=round(beta, 3), pi=c.calc["pi"], decision=c.calc["decision"],
                      fdr=c.calc["fdr"], confirmable=conf, triage=banda(puntaje(r)), n_desc=n_desc, n_rep=n_rep,
                      neto_mes=round((bruto - costo) * i.eventos_mes, 3))
    return I


def tabla(I: list[Idea]) -> str:
    cab = "| id | lote | mercado | ev/mes | bruto | costo | β | π | decisión | triage | familia de correlación |"
    filas = [cab, "|" + "---|" * 11]
    for i in I:
        c = i.calc
        filas.append(f"| {i.id} | {i.lote} | {i.mercado} | {i.eventos_mes:g} | {c['bruto']} | {c['costo']} | {c['beta']} | {c['pi']} | "
                     f"{c['decision']} | {c['triage']} | {i.familia_corr} |")
    return "\n".join(filas)
