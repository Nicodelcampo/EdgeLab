"""Tanda 2 de ideas baratas para la cartera débil: tenencias de 3, 5 y 10 sesiones (2026-12-12).

Estado: experimental. Declara ANTES de medir una tanda de celdas (regla × mercado × tenencia) sobre las condiciones de cierre previo y
de apertura del catálogo v1 (PR 216), en los mercados donde la tanda 1 mostró que una tenencia larga paga el costo (oro, plata, crudo,
yen y sus cruces, DAX) más el CAC 40 del PR 214. Las pasa por la misma puerta de costo y el mismo asignador que la tanda 1
(`ideas_baratas_t1.evaluar` con otra competencia). No usa retornos.
Pre-registro: docs/research/ideas_baratas_20261212/PREREGISTRO_T2.md.

Supuesto declarado (no medido): el efecto por evento en desvíos del horizonte es el mismo con 3, 5 o 10 sesiones (la media acumulada
crece como √k, igual que el desvío). Con ese supuesto el bruto no cambia con k y el costo en desvíos del horizonte baja como 1/√k: la
tenencia larga pasa la puerta más fácil, pero el número de eventos por mes baja (una posición por mercado, regla y tenencia, sin
superponer). Las tres tenencias de una misma regla y mercado compiten entre sí (competidoras = 3) y están muy correlacionadas: la
cartera débil (filtro |ρ| ≤ 0,5) va a quedarse con una por par regla × mercado.
"""
from __future__ import annotations

from edgelab.generador_prior import ideas_baratas_t1 as T1
from edgelab.generador_prior import presupuesto as P

VERSION = "ideas_baratas_t2_20261212"
TENENCIAS = (3, 5, 10)

# CAC 40 (FRAIDXEUR, Dukascopy, PR 214): sin costo canónico; 1,5 puntos ida y vuelta declarados, desvío diario 1,1 %.
SPOT_FRIC = {**T1.SPOT_FRIC, "CAC": 1.5 / 8000}
SPOT_SD = {**T1.SPOT_SD, "CAC": 0.011}
CLASE = {**T1.CLASE, "CAC": "Equity_EU"}
MERCADOS = ("GC", "SI", "CL", "USDJPY", "EURJPY", "AUDJPY", "GBPJPY", "DAX", "CAC")
INDICES = ("DAX", "CAC")
# Meses (DESC, REP) con datos por mercado: NT8 146/42; USDJPY Dukascopy desde 2003; DAX igual que NT8 (declarado);
# CAC 2016-01 a 2026-08 (PR 214); cruces del yen de la copia de Hugging Face, 39 meses enteros 2020-05 a 2026-02 (PR 214).
MESES = {**{s: (146, 42) for s in ("GC", "SI", "CL", "DAX")}, "USDJPY": (161, 46), "CAC": (74, 21),
         **{s: (30, 9) for s in ("EURJPY", "AUDJPY", "GBPJPY")}}
DATOS = {**{s: "NT8 M1" for s in ("GC", "SI", "CL")}, "USDJPY": "Dukascopy USDJPY M1", "DAX": "Dukascopy DEUIDXEUR M1",
         "CAC": "Dukascopy FRAIDXEUR M1 (PR 214, pendiente de dataset)", **{s: "cruces del yen HF (PR 214)" for s in ("EURJPY", "AUDJPY", "GBPJPY")}}

# regla: (condición del catálogo v1, mecanismo, fuente, regla, efecto en desvíos del horizonte, eventos por mes con k = 5, ¿apertura?)
REGLAS = {
    "ESTIRADO_REV": ("lejos_media", T1.REGLAS_B["ESTIRADO_REV"][1], T1.REGLAS_B["ESTIRADO_REV"][2], T1.REGLAS_B["ESTIRADO_REV"][3],
                     0.04, 2.5, False),
    "RACHA_REV": ("racha_3", T1.REGLAS_B["RACHA_REV"][1], T1.REGLAS_B["RACHA_REV"][2], T1.REGLAS_B["RACHA_REV"][3], 0.03, 4.0, False),
    "EXTREMO10_TEND": ("max_10", T1.REGLAS_B["EXTREMO10_TEND"][1], T1.REGLAS_B["EXTREMO10_TEND"][2], T1.REGLAS_B["EXTREMO10_TEND"][3],
                       0.04, 3.2, False),
    "SHOCK_REV": ("expansion_rango", T1.REGLAS_B["SHOCK_REV"][1], T1.REGLAS_B["SHOCK_REV"][2], T1.REGLAS_B["SHOCK_REV"][3],
                  0.06, 0.35, False),
    "CIERRE_EXTREMO_CONT": ("cierre_extremo", "Presión de un lado al cierre que sigue en los días siguientes (flujo que no terminó)",
                            "Lo y MacKinlay (1990); Gao, Han, Li y Zhou (2018)",
                            "si el cierre de d-1 está en el 10 % superior de su rango compra, en el 10 % inferior vende", 0.03, 4.0, False),
    "GAP_CONT": ("gap_grande", "La noche trajo información que el mercado termina de incorporar en los días siguientes",
                 "Moskowitz, Ooi y Pedersen (2012); Lou, Polk y Skouras (2019)",
                 "si |precio 09:30 NY − cierre 16:00 NY previo| > 0,5 × ATR20, en el sentido del hueco desde las 09:30", 0.03, 4.0, True),
    "FUERA_RANGO_CONT": ("abre_fuera_rango", "Aceptación de precios fuera del área de valor previa: el flujo nuevo sigue",
                         "Dalton (Market Profile); Moskowitz, Ooi y Pedersen (2012)",
                         "si el precio de las 09:30 NY está fuera del rango completo de d-1, en ese sentido desde las 09:30", 0.03, 4.0, True),
}
EN_TANDA_1 = ("ESTIRADO_REV", "RACHA_REV", "EXTREMO10_TEND", "SHOCK_REV")   # con k = 5 ya están en la tanda 1 (no se repiten)


def _costo(mercado: str, horizonte_sd: float) -> float:
    if mercado in SPOT_FRIC:
        return SPOT_FRIC[mercado] / (SPOT_SD[mercado] * horizonte_sd)
    return T1._costo_desvios(mercado, horizonte_sd)


def ideas() -> list[T1.Idea]:
    I = []
    for nombre, (cond, mec, fu, regla, ef, ev5, apertura) in REGLAS.items():
        for s in MERCADOS:
            if apertura and s in INDICES:
                continue    # huecos y aperturas de índices: F-GEN-SESION2 / GAP_RTH y GAP_CONTINUACION ya medidos (NO_REPETIR)
            for k in TENENCIAS:
                if nombre in EN_TANDA_1 and k == 5 and s != "CAC":
                    continue
                ev = round(min(ev5, 21.0 / k), 2)
                salida = "17:30 CET" if s == "DAX" else ("17:30 CET" if s == "CAC" else "16:00 NY")
                entrada = "las 09:30 NY de d" if apertura else ("la apertura local de d" if s in INDICES else "la apertura CME de d")
                I.append(T1.Idea(f"{nombre}_K{k}__{s}", "B2", mec, fu, True, s,
                                 f"{regla}; entra a {entrada}, sale {salida} de d+{k - 1} [condición {cond} del catálogo v1; una posición "
                                 f"por mercado, regla y tenencia, sin superponer]", DATOS[s], "regla", "", ef, k ** 0.5, ev,
                                 f"{CLASE[s]}/{nombre.split('_')[-1].lower()}/k{k}",
                                 "F-PROCESO-GENERADOR-V3 y F-MULTIACTIVO-MECANISMOS (genéricas de una sesión, sin dirección): prior de regla"))
    return I


def evaluar(I: list[T1.Idea] | None = None) -> list[T1.Idea]:
    """Igual que la tanda 1, con el costo del CAC, los meses con datos de cada mercado y 3 tenencias que compiten."""
    from edgelab.generador_prior.triage import rasgos, puntaje, banda
    I = ideas() if I is None else I
    for i in I:
        bruto = P.bruto_esperado(i.efecto_fuente, i.publicado)
        costo = _costo(i.mercado, i.horizonte_sd)
        md, mr = MESES[i.mercado]
        n_desc, n_rep = int(i.eventos_mes * md), int(i.eventos_mes * mr)
        beta, det = P.potencia_lapiz(n_desc, max(n_rep, 1), bruto, 1.0, competidoras=len(TENENCIAS), publicado=None, mde_max=None)
        c = P.Candidata(i.id, i.tipo, beta, i.origen, bruto_evento=bruto, costo_evento=costo, nota=i.fuente)
        P.evaluar(c)
        r = rasgos(f"{i.mecanismo}. {i.regla}. {i.fuente}")
        i.calc = dict(bruto=round(bruto, 4), costo=round(costo, 4), beta=round(beta, 3), pi=c.calc["pi"], decision=c.calc["decision"],
                      fdr=c.calc["fdr"], confirmable=det["mde80"] <= 0.1, triage=banda(puntaje(r)), n_desc=n_desc, n_rep=n_rep,
                      neto_mes=round((bruto - costo) * i.eventos_mes, 3))
    return I
