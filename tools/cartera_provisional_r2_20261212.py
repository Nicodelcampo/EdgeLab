#!/usr/bin/env python3
"""Cartera débil provisional, segunda versión (2026-12-12): la regla final (RESULTADO_R6 y R7, tope con holgura 1,44) aplicada a
las 32 celdas DESC del lote 6 de la ronda 2, con IBS en ES/YM/RTY/EMD como UNA familia dependiente y la reversión de metales como
papel sin tamaño. Compara contra la cartera provisional de antes (`RESULTADO_LOTE6_DESC.md`, prior por tipo, celdas independientes).

Decisiones (siguiendo el North Star; ninguna agrega pruebas ni toca HOLDOUT/EMBARGO/TERMINAL, sólo DESC ya medido):
  Familia IBS     la misma regla fija en cuatro contratos de índices es UNA idea medida en cuatro mercados (lectura por clase del
                  banco de tenencia, PR 218). Entra a la tanda como una sola medida con la unión de sus operaciones: un solo P(real)
                  (error agrupado por día, así los días en que operan varios contratos no cuentan como datos independientes), un
                  solo peso y la misma escala en cada contrato. La tanda queda con 29 ideas: regla BAYES con π aprendido (k < 40).
  Metales         la reversión en GC/SI/HG (reglas *_REV) queda en papel: peso 0, con sus cotas congeladas para seguirla en el forward.
                  Sigue dentro de la tanda (cuenta para π y para el filtro de correlación) porque se midió igual que las demás.
  Riesgo          R por mes esperado con la media posterior (no la media de muestra, que trae el sesgo del ganador). Chance de perder
                  a 24 meses y caída a 742 sesiones (el horizonte con el que se calibró el tope) por bootstrap de bloques de 21
                  sesiones del P&L diario de la cartera ENTERA (factor común: los días se remuestrean juntos para todas las celdas),
                  con la media de cada celda llevada a su media posterior. Al lado, la misma cuenta remuestreando cada celda por su
                  lado (como si fueran independientes), para ver cuánto riesgo escondía tratarlas así.
  Confirmación    PR 225 (adoptado por Nico): una mirada a los 24 meses de forward congelado, con la réplica A5, BH q 0,08. Se da
                  la chance aproximada de que la familia IBS confirme (prueba z unilateral sobre la posterior), entre α = q/m y q.

Uso (en Kaggle, sobre la salida del notebook del lote 6; la sesión de Duet no puede bajarla):
    python tools/cartera_provisional_r2_20261212.py leer <lote6_resultado.json> <lote6_eventos.json> <carpeta_salida>
Escribe `cartera_provisional_r2.json` e imprime un resumen compacto. Sólo numpy.
Con REP (lote 7, leído una vez en el PR 211), lo nuevo sobre lo anterior:
    python tools/cartera_provisional_r2_20261212.py leer_rep <lote6_resultado> <lote6_eventos> <lote7_resultado> <lote7_eventos> <salida>
Escribe `cartera_provisional_r2_desc_rep.json`: celdas refutadas fuera (sin papel) y comparación contra las carteras del lote 6 y 7.
"""
from __future__ import annotations

import json
import sys
from math import erf, sqrt
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

FAMILIA_IBS = ("IBS__ES", "IBS__YM", "IBS__RTY", "IBS__EMD")
ID_FAMILIA = "IBS__INDICES"
METALES = ("GC", "SI", "HG")
# Cartera provisional de antes: docs/research/ideas_baratas_20261212/RESULTADO_LOTE6_DESC_cartera.json (rama del PR 211).
ANTES = {"IBS__ES": 0.250, "IBS__EMD": 0.163, "IBS__RTY": 0.103}
ANTES_MEDIA_POST = {"IBS__ES": 0.1356, "IBS__EMD": 0.0316, "IBS__RTY": 0.0210}
# Cartera débil con DESC+REP del lote 7 (prior por tipo, celdas independientes):
# docs/research/ideas_baratas_20261212/RESULTADO_LOTE7_REP_cartera.json (rama del PR 211, commit 6305f210).
ANTES_REP = {"IBS__ES": 0.2500, "IBS__RTY": 0.0936, "TEMPORADA_RESULTADOS__RTY": 0.0075}
ANTES_REP_MEDIA_POST = {"IBS__ES": 0.1189, "IBS__RTY": 0.0232, "TEMPORADA_RESULTADOS__RTY": 0.0039}
TIPO = {"ROLO_INDICES": "economico", "TEMPORADA_RESULTADOS": "economico", "IBS": "mixto"}
BLOQUE = 21                 # sesiones por bloque del bootstrap (un mes)
CAMINOS = 4000
MESES_CONF = 24             # PR 225: una mirada a los 24 meses
Q_CONF = 0.08
SEMILLA = 20261212


def _phi(z: float) -> float:
    return 0.5 * (1 + erf(z / sqrt(2)))


def _zq(p: float) -> float:
    lo, hi = -10.0, 10.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _phi(mid) < 1 - p else (lo, mid)
    return (lo + hi) / 2


def es_papel(cid: str) -> bool:
    regla, merc = cid.split("__")[0], cid.split("__")[-1]
    return regla.split("_K")[0].endswith("_REV") and merc in METALES


def medidas_lote(celdas: list[dict], ev: dict, familia: bool = True, n_ev_min: int = 10):
    from edgelab.generador_prior import cartera_debil_uso as U
    from edgelab.generador_prior import presupuesto as P

    def cand(cid):
        return P.Candidata(cid, TIPO.get(cid.split("__")[0], "regla"), 0.5)

    sueltas, fam = [], []
    for c in celdas:
        e = ev.get(c["id"])
        if not e or len(e["x"]) < n_ev_min:
            continue
        x, d = np.asarray(e["x"], float), np.asarray(e["dia"], np.int64)
        fric = float(np.mean(e["fric"])) if e["fric"] else 0.0
        (fam if familia and c["id"] in FAMILIA_IBS else sueltas).append(U.Medida(cand(c["id"]), x, d, fric))
    if fam:
        x = np.concatenate([m.x for m in fam]); d = np.concatenate([m.dia for m in fam])
        o = np.argsort(d, kind="stable")
        fric = float(sum(m.fric * len(m.x) for m in fam) / len(x))
        sueltas.append(U.Medida(cand(ID_FAMILIA), x[o], d[o], fric))
    return sueltas, [m.candidata.id for m in fam]


def calendario(dias: np.ndarray) -> np.ndarray:
    """Sesiones hábiles de los meses en que la tanda tiene operaciones (DESC alterna bloques con REP, que no se leen: esos meses no
    son sesiones de la muestra), más los días con operaciones."""
    f = lambda v: np.datetime64(f"{v // 10000:04d}-{v // 100 % 100:02d}-{v % 100:02d}", "D")
    try:
        hab = np.arange(f(int(dias.min())), f(int(dias.max())) + np.timedelta64(1, "D"), dtype="datetime64[D]")
        hab = hab[np.is_busday(hab)]
        hab = np.array([int(str(h).replace("-", "")) for h in hab], np.int64)
    except ValueError:
        hab = np.zeros(0, np.int64)
    hab = hab[np.isin(hab // 100, np.unique(np.asarray(dias, np.int64) // 100))]
    return np.union1d(hab, dias)


def armar(medidas, papel: bool = True, dd_max: float | None = None, fuera=None, marca: str = "papel") -> dict:
    """La regla final sobre una tanda, con peso 0 en las celdas que `fuera(id)` marca (por defecto la reversión de metales, en
    papel; con REP, las celdas refutadas). Siguen en la tanda: cuentan para π y para el filtro de correlación. Devuelve filas, pesos
    y la matriz diaria."""
    fuera = es_papel if fuera is None else fuera
    from edgelab.generador_prior import cartera_debil as C
    from edgelab.generador_prior import cartera_debil_uso as U
    filas = U.armar_cartera(medidas, dd_max=dd_max)
    S, N = U._matrices(medidas)
    w0 = np.array([f["peso_sin_tope"] for f in filas])
    if papel:
        for i, f in enumerate(filas):
            if fuera(f["id"]):
                f[marca] = True
                w0[i] = 0.0
    w, esc = C.tope_riesgo(w0, S, sesiones=U._sesiones(medidas), dd_max=U.dd_max_config() if dd_max is None else dd_max,
                           tanda=len(medidas))
    for i, f in enumerate(filas):
        f["peso_sin_tope"], f["escala_tope"], f["peso"], f["opera"] = float(w0[i]), esc, float(w[i]), bool(w[i] > 0)
    dias = np.unique(np.concatenate([m.dia for m in medidas]))
    return dict(filas=filas, w=w, S=S, N=N, dias=dias, escala=esc)


def _caminos(D: np.ndarray, H: int, rng, idx=None) -> np.ndarray:
    """Bootstrap de bloques circular: D (sesiones × columnas) → (CAMINOS, H, columnas). idx fija los inicios (factor común)."""
    T = D.shape[0]
    nb = -(-H // BLOQUE)
    if idx is None:
        idx = rng.integers(0, T, (CAMINOS, nb))
    pos = (idx[:, :, None] + np.arange(BLOQUE)[None, None, :]).reshape(CAMINOS, -1)[:, :H] % T
    return D[pos]


def riesgo(w: np.ndarray, S: np.ndarray, N: np.ndarray, dias: np.ndarray, media_post: np.ndarray, ops_mes: np.ndarray,
           dd_max: float = 8.0,
           semilla: int = SEMILLA, meses_min: int = 36) -> dict:
    """R por mes esperado (posterior) y en muestra, chance de pérdida a 24 meses, caída a 742 sesiones: conjunta e independiente.

    Cada celda rinde con su frecuencia medida en el lote (`ops_mes`, operaciones por mes de muestra). El bootstrap usa la
    ventana en que operan TODAS las celdas con peso (así el factor común se mide con todas presentes); si esa ventana tiene menos de
    `meses_min` meses, usa toda la muestra."""
    from edgelab.generador_prior import cartera_debil as C
    sel = np.flatnonzero(w > 0)
    if not len(sel):
        return dict(celdas=0, r_mes_post=0.0, r_mes_muestra=0.0)
    activos = [dias[N[i] > 0] for i in sel]
    frec = np.asarray(ops_mes, float)[sel]
    lo, hi = max(int(d.min()) for d in activos), min(int(d.max()) for d in activos)
    cal_todo = calendario(dias)
    cal = cal_todo[(cal_todo >= lo) & (cal_todo <= hi)] if hi > lo else cal_todo
    if len(np.unique(cal // 100)) < meses_min:
        cal, lo, hi = cal_todo, int(cal_todo.min()), int(cal_todo.max())
    T = len(cal)
    meses = len(np.unique(cal // 100))
    ses_mes = T / meses
    en = (dias >= lo) & (dias <= hi)
    Dc = np.zeros((T, len(sel)))
    Dc[np.searchsorted(cal, dias[en])] = (S[sel][:, en] * w[sel, None]).T
    mu_mes = w[sel] * media_post[sel] * frec                    # R por mes esperado de cada celda con la media posterior
    Da = Dc - Dc.mean(0) + mu_mes / ses_mes                     # cada celda con su media posterior, su forma y su correlación
    pt = Dc.sum(1)
    eq = np.cumsum(pt)
    out = dict(celdas=int(len(sel)), ventana=[lo, hi], sesiones=T, meses=meses, r_mes_post=float(mu_mes.sum()),
               r_mes_muestra=float(pt.mean() * ses_mes), dd_muestra=float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()),
               sd_diaria=float(pt.std()), dd_previsto_95=float(C.k_dd_tanda(len(S)) * pt.std() * np.sqrt(C.HORIZONTE_SESIONES)),
               ops_mes=float(frec.sum()))
    H24 = int(round(MESES_CONF * ses_mes))
    for modo in ("comun", "independiente"):
        rng = np.random.default_rng(semilla)
        for H, etiqueta in ((H24, "24m"), (C.HORIZONTE_SESIONES, "742")):
            if modo == "comun":
                cam = _caminos(Da, H, rng).sum(2)
            else:
                cam = sum(_caminos(Da[:, [j]], H, rng)[:, :, 0] for j in range(Da.shape[1]))
            eqc = np.cumsum(cam, 1)
            dd = (np.maximum.accumulate(np.maximum(eqc, 0), 1) - eqc).max(1)
            out[f"{modo}_{etiqueta}"] = dict(p_perdida=float((eqc[:, -1] < 0).mean()), r_total_mediana=float(np.median(eqc[:, -1])),
                                            dd_p50=float(np.median(dd)), dd_p95=float(np.quantile(dd, 0.95)),
                                            p_dd_mayor=float((dd > dd_max).mean()))
    return out


def chance_confirmar(m: float, se: float, n: int, ops_mes: float, fric: float, pi: float, m_celdas: int) -> dict:
    """Chance aproximada de confirmar a los 24 meses de forward con BH q 0,08 (PR 225): prueba z unilateral sobre la media de R neto
    por operación, con el error de la muestra llevado a las operaciones de 24 meses, sobre la posterior de la mezcla."""
    from edgelab.generador_prior import cartera_debil as C
    post = C.posterior_mezcla(np.array([m]), np.array([se]), np.array([fric]), pi)
    p1, m1, v1 = float(post["p_real"][0]), float(post["media_real"][0]), float(post["var_real"][0])
    n24 = ops_mes * MESES_CONF
    se24 = se * sqrt(n / n24)
    res = {}
    for nombre, alfa in (("alfa_q", Q_CONF), ("alfa_q_sobre_m", Q_CONF / max(m_celdas, 1))):
        z = _zq(alfa)
        # μ | real ~ N(m1, v1): z_obs ~ N(μ/se24, 1) → P(z_obs > z) = Φ((m1/se24 − z)/sqrt(1 + v1/se24²))
        pr = _phi((m1 / se24 - z) / sqrt(1 + v1 / se24 ** 2))
        pn = _phi(-fric / se24 - z)
        res[nombre] = dict(alfa=alfa, p_confirma=p1 * pr + (1 - p1) * pn, si_es_real=pr)
    return dict(p_real=p1, ops_24m=n24, **res)


def evaluar(celdas: list[dict], ev: dict, dd_max: float | None = None, fuera=None, marca: str = "papel",
            antes: dict | None = None) -> dict:
    """Las tres carteras sobre la misma matriz diaria por contrato y con la MISMA creencia (la de la cartera nueva: π aprendido de la
    tanda y P(real) de la familia IBS para sus cuatro contratos), así la comparación de R por mes, pérdida y caída es justa."""
    from edgelab.generador_prior import cartera_debil as C
    from edgelab.generador_prior import cartera_debil_uso as U
    dd = U.dd_max_config() if dd_max is None else dd_max
    med_sep, _ = medidas_lote(celdas, ev, familia=False)
    ids = [m.candidata.id for m in med_sep]
    ops_mes = {c["id"]: float(c.get("eventos_mes") or 0.0) for c in celdas}       # frecuencia medida en el lote (meses de DESC)
    om = np.array([ops_mes[i] for i in ids])
    S, N = U._matrices(med_sep)
    m_s, se_s, n_s = C.media_y_error(S, N)
    dias = np.unique(np.concatenate([m.dia for m in med_sep]))
    # Cartera nueva: familia IBS dependiente + metales en papel + tope calibrado.
    med_f, miembros = medidas_lote(celdas, ev, familia=True)
    rf = armar(med_f, dd_max=dd, fuera=fuera, marca=marca)
    por_id = {f["id"]: f for f in rf["filas"]}
    fam = por_id[ID_FAMILIA]
    Sf, Nf = U._matrices(med_f)
    m_f, se_f, _ = C.media_y_error(Sf, Nf)
    i_f = [m.candidata.id for m in med_f].index(ID_FAMILIA)
    # Creencia actual por contrato: fuera de la familia, la posterior de la cartera nueva; en la familia, P(real) común y la media
    # achicada de cada contrato.
    fric_s = np.array([abs(m.fric) for m in med_sep])
    post_s = C.posterior_mezcla(m_s, se_s, fric_s, fam["pi"])
    creencia = np.array([fam["p_real"] * post_s["media_real"][j] + (1 - fam["p_real"]) * (-fric_s[j]) if i in FAMILIA_IBS
                         else por_id[i]["media_post"] for j, i in enumerate(ids)])
    w_desp = np.array([fam["peso"] if i in FAMILIA_IBS else por_id[i]["peso"] for i in ids])
    # Σ pesos ≤ 1 contado por contrato (la familia pone su peso en cada uno de sus cuatro contratos): si se pasa, se achica todo.
    escala_contratos = min(1.0, 1.0 / w_desp.sum()) if w_desp.sum() > 0 else 1.0
    w_desp = w_desp * escala_contratos
    # Regla final con las celdas IBS sueltas (lo nuevo sin la familia), para separar el efecto de tratarla como una idea.
    rs = armar(med_sep, dd_max=dd, fuera=fuera, marca=marca)
    antes = antes or {"lote6_desc": (ANTES, ANTES_MEDIA_POST)}

    def _antes(pesos, mp):
        w_a = np.array([pesos.get(i, 0.0) for i in ids])
        return dict(pesos=dict(pesos), suma=float(w_a.sum()), riesgo=riesgo(w_a, S, N, dias, creencia, om, dd),
                    r_mes_que_prometia=riesgo(w_a, S, N, dias, np.array([mp.get(i, 0.0) for i in ids]), om, dd)["r_mes_post"])
    i_sep = {i: j for j, i in enumerate(ids)}
    salida = dict(
        creencia_ibs={i: dict(media_muestra=round(float(m_s[j]), 4), t=round(float(m_s[j] / se_s[j]), 2) if se_s[j] > 0 else 0.0,
                              media_post=round(float(creencia[j]), 4)) for j, i in enumerate(ids) if i in FAMILIA_IBS},
        antes={k: _antes(*v) for k, v in antes.items()},
        regla_final_sueltas=dict(k=len(med_sep), regla=rs["filas"][0]["regla"], pi=rs["filas"][0]["pi"], escala=rs["escala"],
                                 pesos={f["id"]: round(f["peso"], 4) for f in rs["filas"] if f["opera"]},
                                 p_real_ibs={f["id"]: round(f["p_real"], 3) for f in rs["filas"] if f["id"] in FAMILIA_IBS},
                                 suma=float(rs["w"].sum()), riesgo=riesgo(rs["w"], S, N, dias, creencia, om, dd)),
        despues=dict(
            k=len(med_f), regla=fam["regla"], pi=fam["pi"], escala=rf["escala"],
            escala_contratos=escala_contratos, suma_por_contrato=float(w_desp.sum()), suma_ideas=float(rf["w"].sum() * escala_contratos),
            familia=dict(miembros=miembros, n=fam["n"], media=fam["media_muestra"], se=float(se_f[i_f]),
                         t=float(m_f[i_f] / se_f[i_f]) if se_f[i_f] > 0 else 0.0, p_real=fam["p_real"], media_post=fam["media_post"],
                         peso_sin_tope=fam["peso_sin_tope"], peso_por_contrato=fam["peso"] * escala_contratos, piso=fam["piso"], techo=fam["techo"]),
            opera=[dict(id=f["id"], peso=round(f["peso"] * escala_contratos, 4), p_real=round(f["p_real"], 3), media_post=round(f["media_post"], 4),
                        n=f["n"], piso=f["piso"], techo=f["techo"]) for f in rf["filas"] if f["opera"]],
            **{marca: [dict(id=f["id"], n=f["n"], media=round(f["media_muestra"], 4), p_real=round(f["p_real"], 3), piso=f["piso"],
                            techo=f["techo"]) for f in rf["filas"] if f.get(marca)]},
            riesgo=riesgo(w_desp, S, N, dias, creencia, om, dd),
            confirmacion_ibs=chance_confirmar(float(m_f[i_f]), float(se_f[i_f]), fam["n"], float(sum(ops_mes[i] for i in FAMILIA_IBS if i in ops_mes)),
                                              med_f[i_f].fric, fam["pi"], max(sum(f["opera"] for f in rf["filas"]), 1)),
            confirmacion_contratos={i: chance_confirmar(float(m_s[j]), float(se_s[j]), int(n_s[j]), float(ops_mes[i]),
                                                        med_sep[j].fric, fam["pi"], max(int((w_desp > 0).sum()), 1))
                                    for j, i in enumerate(ids) if i in FAMILIA_IBS},
            confirmacion_sueltas={f["id"]: chance_confirmar(float(m_s[i_sep[f["id"]]]), float(se_s[i_sep[f["id"]]]), int(n_s[i_sep[f["id"]]]),
                                                            float(ops_mes[f["id"]]), med_sep[i_sep[f["id"]]].fric, fam["pi"],
                                                            max(sum(g["opera"] for g in rf["filas"]), 1))
                                  for f in rf["filas"] if f["opera"] and f["id"] != ID_FAMILIA}))
    return salida


def leer(res_json: str, eventos_json: str, carpeta: str) -> dict:
    res = json.loads(Path(res_json).read_text(encoding="utf-8"))
    ev = json.loads(Path(eventos_json).read_text(encoding="utf-8"))["eventos"]
    out = evaluar(res["celdas"], ev)
    Path(carpeta).mkdir(parents=True, exist_ok=True)
    (Path(carpeta) / "cartera_provisional_r2.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return out


def juntar(res6: dict, ev6: dict, res7: dict, ev7: dict):
    """DESC (lote 6) + REP (lote 7) por celda, como `leer_rep` del PR 211: operaciones unidas; frecuencia = operaciones totales sobre
    los meses de muestra de los dos bloques (cada bloque da operaciones/eventos_mes meses). Refutadas: las celdas con placebo de
    momento (reversiones y continuaciones en metales y energía), cuya refutación del pre-registro se cumplió en DESC+REP (−0,038 R/op)."""
    c6 = {c["id"]: c for c in res6["celdas"]}; c7 = {c["id"]: c for c in res7["celdas"]}
    celdas, ev, refutadas = [], {}, set()
    for k in c6:
        if k not in c7 or k not in ev6 or k not in ev7:
            continue
        ev[k] = {f: list(ev6[k][f]) + list(ev7[k][f]) for f in ("x", "dia", "fric")}
        meses = sum(len(e[k]["x"]) / c[k]["eventos_mes"] for e, c in ((ev6, c6), (ev7, c7)) if c[k].get("eventos_mes"))
        celdas.append(dict(id=k, eventos_mes=len(ev[k]["x"]) / meses if meses else 0.0))
        if c6[k].get("placebo_momento") or c7[k].get("placebo_momento"):
            refutadas.add(k)
    return celdas, ev, refutadas


def leer_rep(res6: str, ev6: str, res7: str, ev7: str, carpeta: str) -> dict:
    """Lo nuevo sobre lo anterior: la misma cartera (familia IBS, tope calibrado, confirmación del PR 225) con DESC+REP y las
    refutaciones del lote 7: las celdas refutadas quedan fuera (peso 0, sin papel) y se compara contra las dos carteras de antes."""
    carga = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
    celdas, ev, refutadas = juntar(carga(res6), carga(ev6)["eventos"], carga(res7), carga(ev7)["eventos"])
    out = evaluar(celdas, ev, fuera=lambda i: i in refutadas, marca="refutada",
                  antes={"lote6_desc": (ANTES, ANTES_MEDIA_POST), "lote7_desc_rep": (ANTES_REP, ANTES_REP_MEDIA_POST)})
    out["refutadas"] = sorted(refutadas)
    Path(carpeta).mkdir(parents=True, exist_ok=True)
    (Path(carpeta) / "cartera_provisional_r2_desc_rep.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return out


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "leer":
        leer(*sys.argv[2:])
    elif len(sys.argv) == 7 and sys.argv[1] == "leer_rep":
        leer_rep(*sys.argv[2:])
    else:
        sys.exit(__doc__)
