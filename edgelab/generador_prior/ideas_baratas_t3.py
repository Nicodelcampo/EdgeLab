"""Tanda 3 de ideas baratas para la cartera débil: cripto (2026-12-12).

Estado: experimental. Declara ANTES de medir una tanda de celdas (regla × canasta × tenencia) en perpetuos USDT-M de Binance y las pasa
por la misma puerta de costo y el mismo asignador que las tandas 1 y 2. No usa retornos.
Pre-registro: docs/research/ideas_baratas_20261212/PREREGISTRO_T3.md. Lista razonada: SHORTLIST_T3.md.

Por qué cripto: el ranking de monetización pone primero la vía de cuenta propia en cripto y lo que ya hay en cripto (combo CM4 + XSMOM,
OFI) correlaciona ≈ 0 con futuros. Lo que ya existe en cripto es TRANSVERSAL (rankea monedas entre sí); esta tanda busca lo que falta:
calendario, eventos y reglas de serie de tiempo sobre canastas, que no rankean monedas y deberían correlacionar poco con el combo.

Diseño por canasta (lección del PR 218: fuera de índices sólo confirma la regla medida en toda la clase): cada celda es una regla sobre
una canasta fija, no sobre una moneda elegida.
- MAYORES: BTC y ETH a igual riesgo (perpetuos desde 2019-11; meses 2020-01 a 2026-09: 46 DESC y 14 REP de A5).
- ALTS10: las 10 de mayor volumen del mes anterior del universo punto en el tiempo, sin BTC, ETH ni estables (2021-01 a 2026-09:
  39 DESC y 12 REP).
- PAR_ETHBTC: ETH contra BTC a igual riesgo (spread; mismos meses que MAYORES).
- NUEVOS: perpetuos recién listados (31 días o menos) que entran al top-25 PIT, cubiertos con BTC; sólo cuentan meses enteros
  dentro de la fase (19 en DESC y 8 en REP), porque el universo es mensual.

Frontera: sólo meses DESC y REP de A5 anteriores a 2026-10-01. El dataset de desarrollo trae también meses que no son DESC ni REP:
el cuaderno de Kaggle (`tools/kaggle_ideas_t3_cripto.py`) los descarta al leer, por tramos fijados acá, antes de calcular nada.

Costo declarado (no hay costo canónico de cripto en `costos.py`): el de las campañas cripto previas, 20 pb ida y vuelta por pata en
MAYORES (comisión taker + deslizamiento), 30 pb en ALTS10 (diferencial más ancho), 40 pb en PAR_ETHBTC (dos patas) y 50 pb en NUEVOS
(moneda nueva + cobertura). Las celdas sólo compradoras suman 3 pb por día de tenencia de funding (1 pb cada 8 h, declarado); el resto
mide el funding real en la medición, no en la puerta.
"""
from __future__ import annotations

from edgelab.generador_prior import ideas_baratas_t1 as T1
from edgelab.generador_prior import presupuesto as P

VERSION = "ideas_baratas_t3_20261212"
TENENCIAS_B = (3, 5, 10)
DIAS_MES = 30.0     # cripto opera todos los días

# canasta: (desvío diario declarado, fricción ida y vuelta en fracción, meses (DESC, REP), datos)
CANASTA = {
    "MAYORES": (0.030, 20e-4, (46, 14), "edgelab-cripto-pit-desarrollo: 1D con funding y 4H de BTCUSDT y ETHUSDT"),
    "ALTS10": (0.045, 30e-4, (39, 12), "edgelab-cripto-pit-desarrollo: 1D con funding, 4H y UNIVERSO_PIT.csv"),
    "PAR_ETHBTC": (0.018, 40e-4, (46, 14), "edgelab-cripto-pit-desarrollo: 1D de BTCUSDT y ETHUSDT"),
    "NUEVOS": (0.060, 50e-4, (19, 8), "edgelab-cripto-pit-desarrollo: 1D con funding y UNIVERSO_PIT.csv (fecha de listado)"),
}
FUNDING_DIA = 3e-4  # sólo celdas compradoras


def _idea(id_, lote, mec, fuente, pub, canasta, regla, tipo, origen, ef, hor, ev, fam, ante="", compradora=False):
    i = T1.Idea(id_, lote, mec, fuente, pub, canasta, regla, CANASTA[canasta][3], tipo, origen, ef, hor, ev, fam, ante)
    i.calc = {"compradora": compradora}
    return i


def _lote_a() -> list[T1.Idea]:
    I = []
    for c in ("MAYORES", "ALTS10"):
        I.append(_idea(f"LUNES_LARGO__{c}", "A3", "Flujo de entrada del lunes tras el fin de semana de baja liquidez",
                       "Caporale y Plastun (2019), The day of the week effect in the cryptocurrency market", True, c,
                       "compra la canasta a las 00:00 UTC del lunes y vende a las 00:00 UTC del martes", "mixto", "", 0.10, 1.0, 4.3,
                       f"cripto/{c}/calendario/semana", compradora=True))
        for k in (1, 3):
            I.append(_idea(f"FINDE_REV_K{k}__{c}", "A3", "Provisión de liquidez: el fin de semana con poca profundidad exagera el movimiento "
                           "y el lunes lo corrige", "Nagel (2012), Evaporating liquidity; Aharon y Qadan (2019), Bitcoin and the "
                           "day-of-the-week effect", True, c,
                           f"si el retorno de vie 00:00 a lun 00:00 UTC supera 1 desvío de 3 días, toma el lado contrario de lun 00:00 a "
                           f"{'mar' if k == 1 else 'jue'} 00:00 UTC", "mixto", "", 0.12, k ** 0.5, 1.4, f"cripto/{c}/calendario/semana"))
        I.append(_idea(f"CAMBIO_MES__{c}", "A3", "Compras periódicas y entradas de fondos al cambio de mes",
                       "Lakonishok y Smidt (1988), Are seasonal anomalies real?", True, c,
                       "compra a las 00:00 UTC del último día del mes y vende a las 00:00 UTC del día 4", "economico",
                       "transferencia_otra_clase", 0.15, 2.0, 1.0, f"cripto/{c}/calendario/mes", compradora=True))
        I.append(_idea(f"PRE_FOMC__{c}", "A3", "Prima de riesgo previa al anuncio de la Fed (riesgo que se resuelve en el anuncio)",
                       "Lucca y Moench (2015), The pre-FOMC announcement drift", True, c,
                       "compra 24 h antes del comunicado (18:00 UTC del día del anuncio, 19:00 en invierno) y vende en el comunicado",
                       "economico", "transferencia_otra_clase", 0.30, 1.0, 0.67, f"cripto/{c}/macro/fomc",
                       "Pre-FOMC en futuros: POSIBLE en el libro de evidencia (correlación esperada con esa pata)", compradora=True))
        for k in ((1, 3) if c == "ALTS10" else ()):
            I.append(_idea(f"BTC_LIDERA_K{k}__{c}", "A3", "BTC incorpora la información primero y las alts la siguen con retraso",
                           "propia (hipótesis de rezago entre monedas; sin fuente publicada verificada)", False, c,
                           f"si el retorno diario de BTC supera 1,5 desvíos y la canasta se movió menos de la mitad que BTC en desvíos, "
                           f"toma el sentido de BTC en la canasta de 00:00 a 00:00 UTC por {k} día(s)", "mixto", "", 0.10, k ** 0.5, 2.5,
                           f"cripto/{c}/rezago"))
    for k in (1, 3):
        I.append(_idea(f"CME_HUECO_K{k}__MAYORES", "A3", "Cobertura de quienes operan el futuro de CME al reabrir el domingo: el precio vuelve "
                       "hacia el cierre del viernes", "práctica de mesa (huecos de CME en BTC); sin fuente publicada verificada", False, "MAYORES",
                       f"si a las 20:00 UTC del domingo el perpetuo está a más de 1,5 % del cierre de las 20:00 UTC del viernes, toma el lado "
                       f"que lo acerca, desde las 20:00 UTC del domingo por {k} día(s)", "regla", "plantilla_terceros", 0.15, k ** 0.5, 1.5,
                       "cripto/MAYORES/cme"))
    I.append(_idea("VENC_OPC_REV__MAYORES", "A3", "Al vencer las opciones mensuales se libera la cobertura que fijaba el precio y el "
                   "movimiento de la semana se corrige", "Ni, Pearson y Poteshman (2005), Stock price clustering on option expiration dates",
                   True, "MAYORES", "último viernes del mes a las 08:00 UTC (vencimiento de Deribit), toma el lado contrario del retorno de "
                   "lun 00:00 a vie 08:00 UTC y sale el lunes 08:00 UTC", "mixto", "transferencia_otra_clase", 0.12, 3 ** 0.5, 1.0,
                   "cripto/MAYORES/vencimiento"))
    for k in (10, 20):
        I.append(_idea(f"LISTADO_CORTO_K{k}__NUEVOS", "A3", "Tras el listado entran desbloqueos y ventas de quienes recibieron la moneda "
                       "gratis o en preventa; la demanda del anuncio se agota", "Benedetti y Kostovetsky (2021), Digital tulips? Returns "
                       "to investors in initial coin offerings", True, "NUEVOS",
                       f"el primer mes en que un perpetuo entra al top-25 del universo punto en el tiempo (rango del volumen de los 30 días "
                       f"previos) habiéndose listado en los 31 días anteriores, lo vende a las 00:00 UTC del día 2 de ese mes y compra BTC "
                       f"por el mismo monto; sale a los {k} días", "economico", "", 0.20, k ** 0.5, 0.7, "cripto/NUEVOS/listado"))
    I.append(_idea("SESION_ASIA__MAYORES", "A3", "Flujo comprador de Asia y vendedor de la sesión de EE. UU.",
                   "Eross, McGroarty, Urquhart y Wolfe (2019), The intraday dynamics of bitcoin", True, "MAYORES",
                   "compra a las 00:00 UTC y vende a las 08:00 UTC todos los días (barras de 4 h)", "regla", "", 0.06, (1 / 3) ** 0.5, 30.0,
                   "cripto/MAYORES/horario", compradora=True))
    I.append(_idea("FUNDING_PRE_LIQ__MAYORES", "A3", "Con funding extremo, los comprados cierran antes de pagar la liquidación de 8 h",
                   "propia (sin fuente publicada verificada)", False, "MAYORES",
                   "si el funding de la liquidación anterior está en el 10 % superior de sus últimos 90 días, vende de 04:00 a 08:00 UTC, "
                   "de 12:00 a 16:00 y de 20:00 a 00:00 (las 4 h previas a cada liquidación); en el 10 % inferior, compra", "mixto", "",
                   0.05, (1 / 6) ** 0.5, 9.0, "cripto/MAYORES/funding",
                   "F-CRIPTO-FUNDING-CARRY-PIT (NO_REPETIR): carry puro y reversión por shock en 226 monedas, transversal"))
    return I


def _lote_b() -> list[T1.Idea]:
    """Reglas genéricas del catálogo v1 (como la tanda 2), con eventos por mes escalados a 30 días."""
    from edgelab.generador_prior import ideas_baratas_t2 as T2
    I = []
    for nombre in ("ESTIRADO_REV", "RACHA_REV", "EXTREMO10_TEND", "SHOCK_REV", "CIERRE_EXTREMO_CONT"):
        cond, mec, fu, regla, ef, ev5, _ = T2.REGLAS[nombre]
        for c in ("MAYORES", "ALTS10", "PAR_ETHBTC"):
            for k in TENENCIAS_B:
                ev = round(min(ev5 * DIAS_MES / 21.0, DIAS_MES / k), 2)
                ante = ("F-CRIPTO-TENDENCIA-DECORRELACIONADA y F-DONCH-CRIPTO-M1 (Donchian en BTC/ETH, EN_SEGUIMIENTO)"
                        if nombre == "EXTREMO10_TEND" else "F-PROCESO-GENERADOR-V3 (genéricas sin dirección en futuros): prior de regla")
                I.append(_idea(f"{nombre}_K{k}__{c}", "B3", mec, fu, True, c,
                               f"{regla}, con días UTC de 00:00 a 00:00 [condición {cond} del catálogo v1 sobre la serie de la canasta]; "
                               f"entra a las 00:00 UTC de d, sale a las 00:00 UTC de d+{k}; una posición por canasta, regla y tenencia, sin "
                               f"superponer", "regla", "", ef, k ** 0.5, ev, f"cripto/{c}/{nombre.split('_')[-1].lower()}/k{k}", ante))
    return I


def ideas() -> list[T1.Idea]:
    return _lote_a() + _lote_b()


def _costo(i: T1.Idea) -> float:
    sd, fric, _, _ = CANASTA[i.mercado]
    dias = i.horizonte_sd ** 2
    f = fric + (FUNDING_DIA * dias if i.calc.get("compradora") else 0.0)
    return f / (sd * i.horizonte_sd)


def evaluar(I: list[T1.Idea] | None = None) -> list[T1.Idea]:
    """Bruto achicado (McLean-Pontiff), costo declarado de cripto en desvíos del horizonte, potencia de lápiz y decisión del asignador."""
    from edgelab.generador_prior.triage import banda, puntaje, rasgos
    I = ideas() if I is None else I
    grupos: dict[str, int] = {}
    for i in I:
        g = i.id.split("_K")[0].split("__")[0] + "__" + i.mercado
        grupos[g] = grupos.get(g, 0) + 1
    for i in I:
        compradora = i.calc.get("compradora", False)
        bruto = P.bruto_esperado(i.efecto_fuente, i.publicado)
        costo = _costo(i)
        md, mr = CANASTA[i.mercado][2]
        n_desc, n_rep = int(i.eventos_mes * md), int(i.eventos_mes * mr)
        comp = grupos[i.id.split("_K")[0].split("__")[0] + "__" + i.mercado]
        beta, det = P.potencia_lapiz(n_desc, max(n_rep, 1), bruto, 1.0, competidoras=comp, publicado=None, mde_max=None)
        c = P.Candidata(i.id, i.tipo, beta, i.origen, bruto_evento=bruto, costo_evento=costo, nota=i.fuente)
        P.evaluar(c)
        r = rasgos(f"{i.mecanismo}. {i.regla}. {i.fuente}")
        i.calc = dict(compradora=compradora, bruto=round(bruto, 4), costo=round(costo, 4), beta=round(beta, 3), pi=c.calc["pi"],
                      decision=c.calc["decision"], fdr=c.calc["fdr"], confirmable=det["mde80"] <= 0.1, triage=banda(puntaje(r)),
                      n_desc=n_desc, n_rep=n_rep, competidoras=comp, neto_mes=round((bruto - costo) * i.eventos_mes, 3))
    return I


def resumen(I: list[T1.Idea]) -> dict:
    ok = [i for i in I if i.calc["decision"] != "COSTO_ALTO"]
    return dict(declaradas=len(I), pasan_costo=len(ok), lote_a=sum(i.lote == "A3" for i in ok), lote_b=sum(i.lote == "B3" for i in ok),
                suma_pi=round(sum(i.calc["pi"] for i in ok), 3), confirmables=sum(i.calc["confirmable"] for i in ok),
                por_canasta={c: sum(i.mercado == c for i in ok) for c in CANASTA})
