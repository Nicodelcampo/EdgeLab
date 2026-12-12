"""Ideas baratas, tanda T4 (2026-12-12): reglas que ya pasaron la puerta de costo × condiciones del catálogo v1 (PR 216).

Estado: experimental, pre-registro (docs/research/ideas_baratas_20261212/PREREGISTRO_T4.md). Nada medido.

Por qué: las tandas 1 a 3 dejan ≈ 52 pruebas efectivas y la cartera débil busca ≈ 84. Las reglas que pagan el costo ya están; lo que
falta son celdas con información propia. Cada celda de esta tanda es una regla madre que ya pasó la puerta (las 16 canastas regla ×
clase de la enmienda de T2, el gotobi del yen de T1 y el hueco de CME de T3) operada SÓLO cuando se da una condición del catálogo v1:
las de cierre previo y apertura como evento (filtro el día de la señal) y las de volatilidad o VIX como régimen.

Madre de cada par regla × clase: la tenencia más corta que pasa la puerta en la enmienda de T2, porque es la que tiene más eventos
para partir; las otras tenencias del mismo par no se cruzan (serían casi la misma prueba).

Correlación con la madre, antes de mirar datos: la media de un subconjunto que guarda la fracción p de los eventos de la madre
correlaciona √p con la media de la madre (eventos independientes). p es la tasa base de la condición en el catálogo (RESULTADO.md
del PR 216), salvo los pares ligados por construcción, que llevan una tasa condicional declarada en `LIGADAS`. Dos condiciones sobre
la misma madre correlacionan p_ab/√(p_a·p_b), con p_ab = p_a·p_b si son independientes y 0 si son excluyentes (vol_alta y vol_baja).

Puertas, fijas antes de medir:
- casi la misma prueba: ρ con la madre > 0,7 (p > 0,49) → fuera; la condición que define a la madre (y su par redundante del
  catálogo, |phi| ≥ 0,4) → fuera;
- potencia: eventos por mes de la canasta filtrada ≥ 1 (escala del catálogo: < 1 es «raro»);
- costo: la de siempre, 2 × costo por evento; el costo por evento es el de la madre y el bruto también, salvo los cruces con
  mecanismo publicado o de terceros, que se declaran en `AMPLIFICA`;
- frontera: sólo DESC (y REP después de reportar DESC), filtrado dentro de Kaggle.
Las condiciones de calendario y macro del catálogo no entran: el coordinador pidió apertura y posición como evento y volatilidad o VIX
como régimen, y las macro sueltas son raras (< 1 episodio por mes, RESULTADO.md del PR 216).
"""
from __future__ import annotations

import numpy as np

from edgelab.generador_prior import ideas_baratas_t1 as T1
from edgelab.generador_prior import ideas_baratas_t2 as T2
from edgelab.generador_prior import presupuesto as P

VERSION = "ideas_baratas_t4_20261212"
RHO_MAX = 0.7
EV_MIN = 1.0

CLASES = {"METALES": ("GC", "SI", "HG"), "ENERGIA": ("CL", "NG"), "YEN": ("USDJPY", "EURJPY", "AUDJPY", "GBPJPY"),
          "EUROPA": ("DAX", "CAC")}
MESES = {**T2.MESES, "HG": T2.MESES["GC"], "NG": T2.MESES["CL"]}

# canastas que pasan la puerta en ENMIENDA_T2_CLASES.md: (regla, clase) -> {tenencia: (bruto achicado, costo medio)}
CANASTAS_T2 = {
    ("ESTIRADO_REV", "METALES"): {10: (0.017, 0.0072)},
    ("ESTIRADO_REV", "YEN"): {5: (0.017, 0.0075), 10: (0.017, 0.0053)},
    ("ESTIRADO_REV", "EUROPA"): {3: (0.017, 0.0065), 5: (0.017, 0.0050), 10: (0.017, 0.0036)},
    ("RACHA_REV", "YEN"): {10: (0.013, 0.0053)},
    ("RACHA_REV", "EUROPA"): {5: (0.013, 0.0050), 10: (0.013, 0.0036)},
    ("EXTREMO10_TEND", "METALES"): {10: (0.017, 0.0072)},
    ("EXTREMO10_TEND", "YEN"): {5: (0.017, 0.0075), 10: (0.017, 0.0053)},
    ("EXTREMO10_TEND", "EUROPA"): {3: (0.017, 0.0065), 5: (0.017, 0.0050), 10: (0.017, 0.0036)},
    ("SHOCK_REV", "METALES"): {5: (0.025, 0.0101), 10: (0.025, 0.0072)},
    ("SHOCK_REV", "ENERGIA"): {10: (0.025, 0.0094)},
    ("SHOCK_REV", "YEN"): {3: (0.025, 0.0097), 5: (0.025, 0.0075), 10: (0.025, 0.0053)},
    ("SHOCK_REV", "EUROPA"): {3: (0.025, 0.0065), 5: (0.025, 0.0050), 10: (0.025, 0.0036)},
    ("CIERRE_EXTREMO_CONT", "YEN"): {10: (0.013, 0.0053)},
    ("CIERRE_EXTREMO_CONT", "EUROPA"): {5: (0.013, 0.0050), 10: (0.013, 0.0036)},
    ("GAP_CONT", "YEN"): {10: (0.013, 0.0053)},
    ("FUERA_RANGO_CONT", "YEN"): {10: (0.013, 0.0053)},
}
REVERSION = ("ESTIRADO_REV", "RACHA_REV", "SHOCK_REV")
CONTINUACION = ("EXTREMO10_TEND", "CIERRE_EXTREMO_CONT", "GAP_CONT", "FUERA_RANGO_CONT")

# condición -> (tasa base en el catálogo, clase de uso, momento). extremo_10 = max_10 o min_10 (0,19 + 0,17).
CONDICIONES = {
    "cierre_extremo": (0.23, "evento", "cierre_previo"),
    "racha_3": (0.23, "evento", "cierre_previo"),
    "extremo_10": (0.36, "evento", "cierre_previo"),
    "lejos_media": (0.15, "evento", "cierre_previo"),
    "compresion_nr7": (0.16, "regimen", "cierre_previo"),
    "expansion_rango": (0.04, "regimen", "cierre_previo"),
    "gap_grande": (0.24, "evento", "apertura_ny"),
    "noche_estrecha": (0.20, "evento", "apertura_ny"),
    "vol_alta": (0.23, "regimen", "cierre_previo"),
    "vol_baja": (0.27, "regimen", "cierre_previo"),
    "vol_sube": (0.08, "regimen", "cierre_previo"),
}
# fuera del catálogo usado: abre_fuera_rango (redundante con gap_grande, phi 0,44: el catálogo pide elegir una), vix_alto (raro y
# del mismo lado que vol_alta), las 13 de calendario y macro, y vix_invertido: el libro ya refutó la estructura de VIX como filtro de
# la reversión corta (F-CRASH-VIX-INVERTIDA-REFUTADO, NO_REPETIR) y como filtro de contexto (F-FILTROS-CONTEXTO-SIN-FILTRO,
# NO_REPETIR), y ATR y VIX cuentan como una sola mejora (F-FRANKLIN-DIAS-VOLATILES): el régimen de volatilidad va sólo por vol_*.
DISPARA = {"ESTIRADO_REV": ("lejos_media",), "RACHA_REV": ("racha_3",), "EXTREMO10_TEND": ("extremo_10",),
           "SHOCK_REV": ("expansion_rango", "vol_sube"), "CIERRE_EXTREMO_CONT": ("cierre_extremo",), "GAP_CONT": ("gap_grande",),
           "FUERA_RANGO_CONT": ("gap_grande",), "GOTOBI": (), "CME_HUECO": ()}
# tasa con que la condición se da DADO el evento de la madre, para pares ligados por construcción (declarado, no medido)
LIGADAS = {("ESTIRADO_REV", "extremo_10"): 0.60, ("EXTREMO10_TEND", "lejos_media"): 0.40, ("RACHA_REV", "extremo_10"): 0.45,
           ("RACHA_REV", "cierre_extremo"): 0.35, ("CIERRE_EXTREMO_CONT", "racha_3"): 0.35, ("SHOCK_REV", "vol_alta"): 0.45,
           ("SHOCK_REV", "cierre_extremo"): 0.40, ("SHOCK_REV", "compresion_nr7"): 0.0, ("EXTREMO10_TEND", "racha_3"): 0.40,
           ("ESTIRADO_REV", "racha_3"): 0.40, ("EXTREMO10_TEND", "cierre_extremo"): 0.35}
EXCLUYENTES = {frozenset(("vol_alta", "vol_baja")), frozenset(("compresion_nr7", "expansion_rango"))}
# cruces con mecanismo declarado: (familia de reglas, condiciones) -> (multiplicador del bruto, tipo, origen, fuente)
AMPLIFICA = [
    (REVERSION, ("vol_alta",), 1.5, "mixto", "transferencia_otra_clase",
     "Nagel (2012), Evaporating liquidity: la reversión de corto plazo paga más cuando sube la volatilidad"),
    (CONTINUACION, ("compresion_nr7", "noche_estrecha", "vol_baja"), 1.3, "regla", "plantilla_terceros",
     "Crabel (1990), Day trading with short term price patterns and opening range breakout: la ruptura tras compresión sigue"),
]


def _madres() -> list[dict]:
    M = []
    for (regla, clase), tens in CANASTAS_T2.items():
        k = min(tens)
        bruto, costo = tens[k]
        ev5 = T2.REGLAS[regla][5]
        ev_m = min(ev5, 21.0 / k)
        miembros = CLASES[clase]
        M.append(dict(id=f"{regla}_K{k}__{clase}", regla=regla, clase=clase, k=k, bruto=bruto, costo=costo, miembros=miembros,
                      ev=ev_m * len(miembros), meses=[MESES[s] for s in miembros], ev_m=ev_m, horizonte_sd=k ** 0.5,
                      apertura=T2.REGLAS[regla][6]))
    g = T1.evaluar()
    got = next(i for i in g if i.id == "GOTOBI__USDJPY")
    M.append(dict(id="GOTOBI__USDJPY", regla="GOTOBI", clase="YEN_USDJPY", k=0, bruto=got.calc["bruto"], costo=got.calc["costo"],
                  miembros=("USDJPY",), ev=got.eventos_mes, meses=[MESES["USDJPY"]], ev_m=got.eventos_mes,
                  horizonte_sd=got.horizonte_sd, apertura=False))
    M.append(dict(id="CME_HUECO_K3__MAYORES", regla="CME_HUECO", clase="CRIPTO", k=3, bruto=0.111, costo=0.0385,
                  miembros=("BTCUSDT", "ETHUSDT"), ev=1.5, meses=[(46, 14)], ev_m=1.5, horizonte_sd=3 ** 0.5, apertura=False))
    return M


def _p(regla: str, cond: str) -> float:
    return LIGADAS.get((regla, cond), CONDICIONES[cond][0])


def _amplifica(regla: str, cond: str):
    for reglas, conds, mult, tipo, origen, fuente in AMPLIFICA:
        if regla in reglas and cond in conds:
            return mult, tipo, origen, fuente
    return 1.0, "regla", "", ""


def _motivo_fuera(m: dict, cond: str) -> str:
    """Por qué un par no se declara (vacío si se declara)."""
    uso, momento = CONDICIONES[cond][1], CONDICIONES[cond][2]
    if cond in DISPARA[m["regla"]]:
        return "es la condición que define a la madre (o su par redundante)"
    if m["regla"] == "CME_HUECO" and cond not in ("vol_alta", "vol_baja", "vol_sube"):
        return "cripto: sólo regímenes de volatilidad calculados sobre BTC y ETH (no hay VIX ni apertura de NY en ese dataset)"
    if momento == "apertura_ny" and (m["clase"] == "EUROPA" or m["regla"] == "GOTOBI"):
        return "apertura de NY: en Europa el libro ya la descartó y el gotobi entra antes de las 09:30 NY"
    return ""


def pares() -> list[dict]:
    """Todos los cruces madre × condición declarados, con su decisión."""
    out = []
    for m in _madres():
        for cond in CONDICIONES:
            motivo = _motivo_fuera(m, cond)
            if motivo:
                out.append(dict(id=f"{m['id']}|{cond}", madre=m["id"], cond=cond, decision="NO_SE_DECLARA", motivo=motivo))
                continue
            p = _p(m["regla"], cond)
            rho = float(np.sqrt(p))
            ev = m["ev"] * p
            mult, tipo, origen, fuente = _amplifica(m["regla"], cond)
            bruto = round(m["bruto"] * mult, 4)
            d = dict(id=f"{m['id']}|{cond}", madre=m["id"], regla=m["regla"], clase=m["clase"], cond=cond, uso=CONDICIONES[cond][1],
                     momento=CONDICIONES[cond][2], p=round(p, 3), rho_madre=round(rho, 3), ev_mes=round(ev, 2), bruto=bruto,
                     costo=m["costo"], tipo=tipo, origen=origen, fuente=fuente,
                     entrada_0930=CONDICIONES[cond][2] == "apertura_ny" and not m["apertura"])
            if p <= 0:
                d.update(decision="NO_SE_DECLARA", motivo="excluyente con la madre por construcción")
            elif rho > RHO_MAX:
                d.update(decision="CASI_LA_MADRE", motivo=f"ρ con la madre {rho:.2f} > {RHO_MAX}")
            elif ev < EV_MIN:
                d.update(decision="RARO", motivo=f"{ev:.2f} eventos por mes < {EV_MIN}")
            elif bruto < P.MULT_COSTO * m["costo"]:
                d.update(decision="COSTO_ALTO", motivo="bruto < 2 × costo")
            else:
                d.update(decision="SE_MIDE", motivo="")
                n_desc = int(sum(m["ev_m"] * p * md for md, _ in m["meses"]))
                n_rep = int(sum(m["ev_m"] * p * mr for _, mr in m["meses"]))
                d.update(n_desc=n_desc, n_rep=n_rep, _m=m)
            out.append(d)
    medidos = [d for d in out if d["decision"] == "SE_MIDE"]
    for d in medidos:
        comp = sum(1 for x in medidos if x["madre"] == d["madre"])
        m = d.pop("_m")
        beta, det = P.potencia_lapiz(d["n_desc"], max(d["n_rep"], 1), d["bruto"], 1.0, competidoras=comp, publicado=None,
                                     mde_max=None)
        c = P.Candidata(d["id"], d["tipo"], beta, d["origen"], bruto_evento=d["bruto"], costo_evento=d["costo"], nota=d["fuente"])
        P.evaluar(c)
        d.update(competidoras=comp, beta=round(beta, 3), pi=c.calc["pi"], confirmable=det["mde80"] <= 0.1,
                 neto_mes=round((d["bruto"] - d["costo"]) * d["ev_mes"], 4), decision_presupuesto=c.calc["decision"])
    return out


def _corr(pp: list[dict], madres: list[str]) -> np.ndarray:
    """Matriz de correlación declarada entre madres y pares medidos (madres distintas: 0)."""
    nodos = [("M", m, None, 1.0) for m in madres] + [("P", d["madre"], d["cond"], d["p"]) for d in pp]
    n = len(nodos)
    C = np.eye(n)
    for a in range(n):
        for b in range(a + 1, n):
            ta, ma, ca, pa = nodos[a]
            tb, mb, cb, pb = nodos[b]
            if ma != mb:
                continue
            if ta == "M" or tb == "M":
                r = np.sqrt(pa * pb)
            elif frozenset((ca, cb)) in EXCLUYENTES:
                r = 0.0
            else:
                r = np.sqrt(pa * pb)
            C[a, b] = C[b, a] = r
    return C


def n_efectivo(C: np.ndarray) -> float:
    """Número efectivo de pruebas por razón de participación de los autovalores: (Σλ)² / Σλ²."""
    lam = np.clip(np.linalg.eigvalsh(C), 0, None)
    return float(lam.sum() ** 2 / (lam ** 2).sum())


def resumen(out: list[dict] | None = None) -> dict:
    out = pares() if out is None else out
    madres = sorted({d["madre"] for d in out})
    med = [d for d in out if d["decision"] == "SE_MIDE"]
    dec = {}
    for d in out:
        dec[d["decision"]] = dec.get(d["decision"], 0) + 1
    ne_m = n_efectivo(_corr([], madres))
    ne_t = n_efectivo(_corr(med, madres))
    return dict(madres=len(madres), cruces=len(out), por_decision=dec, se_miden=len(med),
                n_ef_madres=round(ne_m, 1), n_ef_con_pares=round(ne_t, 1), n_ef_agregado=round(ne_t - ne_m, 1),
                suma_pi=round(sum(d["pi"] for d in med), 2), confirmables=sum(d["confirmable"] for d in med),
                con_mecanismo=sum(d["tipo"] != "regla" or d["origen"] != "" for d in med))
