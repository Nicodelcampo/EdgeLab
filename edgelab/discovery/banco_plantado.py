"""Banco de señales plantadas (handoff 2026-12-11, punto 2): qué detecta cada generador cuando la señal es conocida.

Reaprovecha `calibrate.py` (nulo por signo de sesión sorteado + efecto plantado) y lo lleva a las cadenas que el repo usa hoy:

  base     una tabla de eventos REAL (`docs/research/tablas/<FAMILIA>`), sólo sesiones DESC de A5 (`edgelab.holdout.a5_bloque`):
           ni REP, ni HOLDOUT, ni EMBARGO, ni TERMINAL. Las tablas se usan como RUIDO, nunca como resultado: el signo bruto de cada
           día (todas las fuentes y celdas a la vez) se sortea ±1, así que el mundo base no tiene ventaja bruta y el neto de cada
           celda es −fricción. La dependencia entre celdas, fuentes y eventos de un mismo día queda intacta.
  plantado se elige una celda (corte × definición × ejecución × filtro) elegible y a sus eventos se les suma `efecto` + su fricción
           en R: esa celda rinde `efecto` R NETO por operación; las celdas que comparten eventos heredan parte del efecto.
  verdad   una celda descubierta es VERDADERA si ≥ 50 % de sus eventos son plantados en la misma ejecución.

Protocolos (cada uno devuelve los índices de celda que declara descubiertos):
  cadena_tablas        la cadena estándar (`tools/tablas.py` + `analizar_tabla`): explorar en pseudo-DESC, congelar las K_MAX mejores
                       elegibles por t (n ≥ 30, fricción ≤ 0,08 R), confirmar UNA vez en pseudo-REP (p por signo de sesión, BH q 0,10,
                       ≥ 4/5 bloques, R neto > 0, MDE80 ≤ 0,1 R, ≥ 30 sesiones) → CONFIRMADA.
  nulo_busqueda_p95    la marca «sobre_nulo_p95» de `analizar_tabla.explorar`: la mejor t supera el p95 del máximo nulo.
  discovery_max        `scan.scan` (nulo de máximo |z| de toda la rejilla, dos colas) con p_max ≤ 0,05: la celda del máximo.
  discovery_replica    `scan.replicate`: top-10 por |z| en pseudo-DESC, signo fijo en pseudo-REP, Holm ≤ 0,05.
  metasimu_v3          `validador_proceso._simular_core`: selección anual causal top-K por t con topes y correlación, cartera fuera de
                       muestra; descubre si la cartera da p unilateral ≤ 0,05 (las celdas «descubiertas» son las elegidas al final).

pseudo-DESC / pseudo-REP: los meses DESC se reparten por mes (semilla fija) en la proporción 7:2 de A5 (DESC:REP). La muestra de
cada etapa es 7/9 y 2/9 de la DESC real: las potencias que da el banco son CONSERVADORAS respecto de la cadena real (factor ≈ √(9/7)
en t para la exploración, igual para la confirmación).
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque

ROOT = Path(__file__).resolve().parents[2]
TABLAS = ROOT / "docs/research/tablas"
FRICCION_MAX_R = 0.08
K_MAX = 10
Q_BH = 0.10
N_MIN = 30
N_MIN_PLANTAR = 60
FRAC_VERDAD = 0.5


# ------------------------------------------------------------------------------------------------------------------ datos
def cargar_tabla_desc(modulo: str) -> pd.DataFrame:
    """Lee las tablas vigentes o no de `modulo` y se queda SOLO con las filas de sesiones DESC (A5). Ninguna otra fila se usa."""
    partes = []
    for js in sorted(TABLAS.glob("*/tablas/*.json")):
        if "NO_VIGENTE" in js.name or "SIN_CALENDARIO" in js.name:
            continue
        d = json.loads(js.read_text(encoding="utf-8"))
        if d.get("modulo") != modulo or d.get("sellado"):
            continue
        T = pd.read_csv(js.with_name(js.name.replace(".json", ".csv.gz")))
        blq = {s: a5_bloque(s) for s in pd.unique(T.ses)}
        T = T[T.ses.map(blq).eq("DESC")].copy()
        f = d["fuente"]
        T["fuente"] = f[3:] if f.startswith("DK:") else f
        partes.append(T)
    if not partes:
        raise FileNotFoundError(f"sin tablas de {modulo}")
    T = pd.concat(partes, ignore_index=True)
    assert set(a5_bloque(s) for s in pd.unique(T.ses)) == {"DESC"}
    return T


@dataclass
class Panel:
    familia: str
    fechas: np.ndarray            # fecha (YYYYMMDD) de cada día del panel, ordenadas
    dia_ev: np.ndarray            # índice de día de cada evento
    unidad_ev: np.ndarray         # índice de unidad fuente|fecha de cada evento (la unidad de `banco_eventos.estabilidad`)
    unidad_fecha: np.ndarray      # fecha de cada unidad
    r: np.ndarray                 # (E, J) R bruto por ejecución
    fr: np.ndarray                # (E, J) fricción en R por ejecución
    ejecuciones: list
    celdas: pd.DataFrame          # corte, defn, ejec, filtro, j, n, fric_r, elegible, plantable
    A: list                       # por celda: índices de eventos (np.ndarray)


def panel_desde_tabla(modulo: str, T: pd.DataFrame | None = None) -> Panel:
    """Celdas como las recorre `analizar_tabla.explorar`: corte «todos» + un corte por fuente; definición × ejecución × filtro."""
    from edgelab.research import analizar_tabla as AT, tablas as TB
    from edgelab.research.ejecucion import nombre
    mod = TB.cargar(modulo)
    T = cargar_tabla_desc(modulo) if T is None else T
    T = T.reset_index(drop=True)
    fr_pts = AT.friccion_filas(mod, T)
    ejs = [nombre(s) for s in mod.EJECUCIONES]
    R = np.column_stack([T[f"r_{e}"].to_numpy(float) for e in ejs])
    K = np.column_stack([T[f"k_{e}"].to_numpy(float) for e in ejs])
    with np.errstate(invalid="ignore", divide="ignore"):
        FR = fr_pts[:, None] / K
    ok = np.isfinite(R) & np.isfinite(FR)
    R = np.where(ok, R, np.nan); FR = np.where(ok, FR, np.nan)
    fechas, dia = np.unique(T.ses.to_numpy(np.int64), return_inverse=True)
    uni_key = T.fuente.astype(str) + "|" + T.ses.astype(str)
    uni, unidad = np.unique(uni_key.to_numpy(), return_inverse=True)
    uni_fecha = np.array([int(u.split("|")[1]) for u in uni], np.int64)
    defs = list(getattr(mod, "DEFINICIONES", []) or []) or [None]
    fil = {"todos": None, **TB.filtros(mod, T)}
    mf = {fn: (TB.filtro(T, f) if f else np.ones(len(T), bool)) for fn, f in fil.items()}
    cortes = [("todos", np.ones(len(T), bool))] + [(f, (T.fuente == f).to_numpy()) for f in sorted(T.fuente.unique())]
    filas, A = [], []
    for cn, cm in cortes:
        for dfn in defs:
            m0 = cm & (T[dfn].astype(bool).to_numpy() if dfn else True)
            for j, e in enumerate(ejs):
                for fn in fil:
                    m = m0 & mf[fn] & ok[:, j]
                    idx = np.flatnonzero(m)
                    if len(idx) < 20:
                        continue
                    fric = float(np.nanmedian(FR[idx, j]))
                    filas.append(dict(corte=cn, defn=dfn, ejec=e, filtro=fn, j=j, n=len(idx), fric_r=fric))
                    A.append(idx)
    C = pd.DataFrame(filas)
    C["elegible"] = (C.n >= N_MIN) & (C.fric_r <= FRICCION_MAX_R)
    C["plantable"] = (C.n >= N_MIN_PLANTAR) & (C.fric_r <= FRICCION_MAX_R)
    return Panel(modulo, fechas, dia, unidad, uni_fecha, R, FR, ejs, C, A)


def particion_meses(fechas: np.ndarray, frac_rep: float = 2 / 9, seed: int = 20261211) -> np.ndarray:
    """True = pseudo-REP. Por mes calendario, sorteo fijo con la proporción DESC:REP de A5 (7:2)."""
    meses = fechas // 100
    um = np.unique(meses)
    rng = np.random.default_rng(seed)
    rep = set(um[rng.random(len(um)) < frac_rep])
    return np.array([m in rep for m in meses])


# ------------------------------------------------------------------------------------------------------------------ réplica
def _incidencia(P: Panel):
    """Pares (celda, evento) de todas las celdas, en el orden de P.celdas, y conteo de eventos por celda y día (P._N_dia).
    Sólo numpy (scipy no está en el entorno declarado: tests/test_dependencias_lock.py)."""
    if getattr(P, "_inc", None) is None:
        filas = np.concatenate([np.full(len(idx), c, np.int64) for c, idx in enumerate(P.A)])
        cols = np.concatenate([np.asarray(idx, np.int64) for idx in P.A])
        P._inc = (filas, cols)
        P._N_dia = _agrupar(P, filas, cols, None, "dia")
    return P._inc


def _agrupar(P: Panel, filas, cols, pesos, por: str, celdas=None):
    """Suma de `pesos` (o conteo si es None) por (celda, día) o (celda, unidad fuente|fecha). `celdas` elige y ordena filas."""
    clave = P.dia_ev if por == "dia" else P.unidad_ev
    K = len(P.fechas) if por == "dia" else len(P.unidad_fecha)
    if celdas is None:
        n_c, pos = len(P.A), filas
    else:
        mapa = np.full(len(P.A), -1, np.int64); mapa[np.asarray(celdas)] = np.arange(len(celdas))
        pos = mapa[filas]; m = pos >= 0
        filas, cols, pos = filas[m], cols[m], pos[m]
        pesos = None if pesos is None else pesos[m]
        n_c = len(celdas)
    return np.bincount(pos * K + clave[cols], weights=pesos, minlength=n_c * K).reshape(n_c, K).astype(float)


def replica(P: Panel, efecto: float, rng: np.random.Generator, mundo: str = "realista"):
    """Mundo sin ventaja (signo de cada día sorteado) + efecto plantado en una celda. Devuelve (Y neto (E,J), info).
    mundo «realista»: se sortea el signo del R BRUTO y se resta la fricción (cada celda rinde −fricción, como el mercado sin edge).
    mundo «neto_cero»: se sortea el signo del R NETO (cada celda rinde 0 neto: el nulo exacto de las pruebas; peor caso de falsos)."""
    D = len(P.fechas)
    sg = rng.choice(np.array([-1.0, 1.0]), D)
    Y = P.r * sg[P.dia_ev][:, None] - P.fr if mundo == "realista" else (P.r - P.fr) * sg[P.dia_ev][:, None]
    info = dict(plantada=None, efecto=efecto)
    if efecto > 0:
        cand = np.flatnonzero(P.celdas.plantable.to_numpy())
        c = int(rng.choice(cand)); j = int(P.celdas.j.iat[c]); idx = P.A[c]
        Y[idx, j] += efecto + (P.fr[idx, j] if mundo == "realista" else 0.0)
        info.update(plantada=c, j=j, eventos=idx)
    return Y, info


def sumas(P: Panel, Y: np.ndarray, por: str = "dia"):
    """(celdas × días) o (celdas × unidades): suma de R neto de cada celda."""
    filas, cols = _incidencia(P)
    js = P.celdas.j.to_numpy()
    return _agrupar(P, filas, cols, np.nan_to_num(Y[cols, js[filas]]), por)


def verdad(P: Panel, info: dict) -> np.ndarray:
    """Fracción de eventos plantados de cada celda (misma ejecución)."""
    f = np.zeros(len(P.A))
    if info.get("plantada") is None: return f
    pl = np.zeros(len(P.dia_ev), bool); pl[info["eventos"]] = True
    js = P.celdas.j.to_numpy()
    for c, idx in enumerate(P.A):
        if js[c] == info["j"]: f[c] = pl[idx].mean()
    return f


# ------------------------------------------------------------------------------------------------------------------ protocolos
def _t(S):
    d = np.sqrt((S ** 2).sum(1)); return np.where(d > 0, S.sum(1) / np.where(d > 0, d, 1), 0.0)


def _bh(ps, q):
    ps = np.asarray(ps, float); m = len(ps); o = np.argsort(ps)
    ok = ps[o] <= q * np.arange(1, m + 1) / max(m, 1)
    k = (np.flatnonzero(ok).max() + 1) if ok.any() else 0
    nom = np.zeros(m, bool); nom[o[:k]] = True; return nom


def cadena_tablas(P, Y, rep_mask, rng, n_perm=2000, mde_max=0.1):
    Sd = sumas(P, Y, "dia")
    N = P._N_dia
    des = ~rep_mask
    n_des = N[:, des].sum(1)
    t = _t(Sd[:, des])
    fric = P.celdas.fric_r.to_numpy()
    eleg = (n_des >= N_MIN) & (fric <= FRICCION_MAX_R)
    cand = np.flatnonzero(eleg)
    hip = cand[np.argsort(-t[cand])][:K_MAX]
    if not len(hip): return [], {}
    # confirmación UNA vez en pseudo-REP, unidad fuente|fecha como banco_eventos.estabilidad
    Su = sumas(P, Y, "uni")[hip]
    rep_u = np.isin(P.unidad_fecha, P.fechas[rep_mask])
    filas, cols = _incidencia(P)
    Nu = _agrupar(P, filas, cols, None, "uni", celdas=hip)[:, rep_u]
    Su = Su[:, rep_u]
    fu = P.unidad_fecha[rep_u]
    F = rng.choice(np.array([-1.0, 1.0]), (n_perm, Su.shape[1]))
    ps, ver = [], []
    for i in range(len(hip)):
        act = np.flatnonzero(Nu[i] > 0)
        su = Su[i, act]; nu = Nu[i, act]; ntot = nu.sum()
        if ntot < 10:
            ps.append(1.0); ver.append(dict(n=int(ntot), ses=0, media=0.0, bloques=0, mde80=np.inf)); continue
        m0 = su.sum() / ntot
        mm = (F[:, act] @ su) / ntot
        p = (1 + (mm >= m0).sum()) / (n_perm + 1)
        o = np.argsort(fu[act], kind="stable")
        bpos = sum(su[b].sum() > 0 for b in np.array_split(o, min(5, len(act))) if len(b))
        ses = len(act)
        se = float(su.std(ddof=1) * np.sqrt(ses) / ntot) if ses > 1 else np.inf
        ps.append(p); ver.append(dict(n=int(ntot), ses=int(ses), media=m0, bloques=int(bpos), mde80=2.49 * se))
    nom = _bh(ps, Q_BH)
    conf = [int(h) for h, v, nb in zip(hip, ver, nom)
            if nb and v.get("ses", 0) >= 30 and v["mde80"] <= mde_max and v["bloques"] >= 4 and v["media"] > 0]
    return conf, dict(congeladas=[int(h) for h in hip])


def nulo_busqueda_p95(P, Y, rep_mask, rng, n_perm=300):
    """`analizar_tabla.nulo_busqueda` sobre pseudo-DESC (celdas con n ≥ 30): la mejor t elegible contra el p95 del máximo nulo."""
    Sd = sumas(P, Y, "dia")[:, ~rep_mask]; N = P._N_dia[:, ~rep_mask].sum(1)
    t = _t(Sd); fric = P.celdas.fric_r.to_numpy()
    usa = N >= N_MIN
    M = Sd[usa]; den = np.sqrt((M ** 2).sum(1)); den[den == 0] = np.inf
    F = rng.choice(np.array([-1.0, 1.0]), (n_perm, M.shape[1]))
    mx = ((F @ M.T) / den).max(1)
    eleg = np.flatnonzero(usa & (fric <= FRICCION_MAX_R))
    if not len(eleg): return [], {}
    best = int(eleg[np.argmax(t[eleg])])
    return ([best] if t[best] > np.percentile(mx, 95) else []), dict(t=float(t[best]), p95=float(np.percentile(mx, 95)))


def discovery_max(P, Y, rep_mask, rng, n_sims=1000, alpha=0.05):
    from edgelab.discovery.scan import scan
    M = sumas(P, Y, "dia").T; N = P._N_dia.T
    r = scan(M, N, N_MIN, n_sims, int(rng.integers(1 << 30)))
    if r["n_cells"] == 0 or r["p_max"] > alpha: return [], dict(p_max=r.get("p_max"))
    c = int(r["cells"][int(np.argmax(np.abs(r["z"])))])
    return ([c] if r["z"][int(np.argmax(np.abs(r["z"])))] > 0 else []), dict(p_max=r["p_max"])


def discovery_replica(P, Y, rep_mask, rng, n_sims=2000, alpha=0.05):
    from edgelab.discovery.scan import replicate
    M = sumas(P, Y, "dia").T; N = P._N_dia.T
    res = replicate(M, N, ~rep_mask, rep_mask, N_MIN, 10, n_sims, int(rng.integers(1 << 30)))
    return [r["cell"] for r in res if r["p_holm"] <= alpha and r["sign"] > 0], {}


def metasimu_v3(P, Y, rep_mask, rng, k=5, alpha=0.05):
    """Proceso de selección de MetaSimu/V3 (`validador_proceso._simular_core`) sobre las celdas como «estrategias» diarias."""
    from edgelab.metasimu.validador_proceso import _simular_core
    Sd = sumas(P, Y, "dia"); N = P._N_dia
    eleg = np.flatnonzero((N.sum(1) >= N_MIN) & (P.celdas.fric_r.to_numpy() <= FRICCION_MAX_R))
    X = np.where(N[eleg] > 0, Sd[eleg], np.nan).T
    idx = pd.to_datetime(P.fechas.astype(str), format="%Y%m%d")
    cols = [str(c) for c in eleg]
    ret = pd.DataFrame(X, index=idx, columns=cols)
    meta = pd.DataFrame(dict(activo=P.celdas.corte.to_numpy()[eleg], arq=P.celdas.defn.astype(str).to_numpy()[eleg]), index=cols)
    anios = sorted(set(idx.year))[3:]
    r = _simular_core(ret, meta, tuple(anios), k=k, tope_activo=2, tope_arq=4, corr_max=0.5, edge_req_max=None, min_dias_is=20,
                      ret_timing_neto=None, ret_seleccion=None, col_activo="activo", col_arq="arq", elegibles_por_origen=None,
                      equal_weight=False)
    p = r["exceso"]["p_1c"]
    return ([int(c) for c in r.get("seleccion_ultima", [])] if p <= alpha else []), dict(p=p, sh=r["exceso"]["sh"])


def cadena_tablas_sin_mde(P, Y, rep_mask, rng, n_perm=2000):
    """Variante de diagnóstico: la misma cadena sin la puerta MDE80 ≤ 0,1 R (mide cuánto cuesta esa puerta; NO es la regla vigente)."""
    return cadena_tablas(P, Y, rep_mask, rng, n_perm, mde_max=np.inf)


PROTOCOLOS = dict(cadena_tablas=cadena_tablas, cadena_tablas_sin_mde=cadena_tablas_sin_mde, nulo_busqueda_p95=nulo_busqueda_p95, discovery_max=discovery_max,
                  discovery_replica=discovery_replica, metasimu_v3=metasimu_v3)


# ------------------------------------------------------------------------------------------------------------------ banco
def correr(P: Panel, efectos, reps: int, protocolos=None, seed: int = 20261211, rep_mask=None, mundo: str = "realista") -> pd.DataFrame:
    """Una fila por (protocolo, efecto, repetición): descubiertas, verdaderas, falsas, detectó la plantada."""
    protocolos = protocolos or list(PROTOCOLOS)
    rep_mask = particion_meses(P.fechas) if rep_mask is None else rep_mask
    _incidencia(P)
    filas = []
    for ef in efectos:
        for r in range(reps):
            rng = np.random.default_rng([seed, int(round(ef * 1e4)), r, 1 if mundo == "realista" else 2])
            Y, info = replica(P, ef, rng, mundo)
            fv = verdad(P, info)
            for pn in protocolos:
                desc, extra = PROTOCOLOS[pn](P, Y, rep_mask, np.random.default_rng([seed, int(round(ef * 1e4)), r, 7]))
                v = [c for c in desc if fv[c] >= FRAC_VERDAD]
                filas.append(dict(familia=P.familia, mundo=mundo, protocolo=pn, efecto=ef, rep=r, plantada=info["plantada"],
                                  n_plantada=int(P.celdas.n.iat[info["plantada"]]) if info["plantada"] is not None else 0,
                                  descubiertas=len(desc), verdaderas=len(v), falsas=len(desc) - len(v), detecto=bool(v)))
    return pd.DataFrame(filas)


def resumir(D: pd.DataFrame) -> pd.DataFrame:
    """Por protocolo y efecto: potencia (detectó la plantada), P(algún falso), descubrimientos medios y FDR agrupada."""
    g = D.groupby(["familia", "mundo", "protocolo", "efecto"])
    out = g.agg(reps=("rep", "size"), potencia=("detecto", "mean"), p_algun_falso=("falsas", lambda x: float((x > 0).mean())),
                desc_medias=("descubiertas", "mean"), falsas=("falsas", "sum"), total=("descubiertas", "sum")).reset_index()
    out["fdr"] = np.where(out.total > 0, out.falsas / out.total.where(out.total > 0, 1), np.nan)
    return out.drop(columns=["falsas", "total"])


def error_estandar(p: float, n: int) -> float:
    return math.sqrt(max(p * (1 - p), 1e-12) / max(n, 1))


# ------------------------------------------------------------------------------------------------------------------ metamodelo
RASGOS = ("t_desc", "rango", "n_eleg", "brecha_t", "n_desc", "ses_desc", "fric_r", "media_desc", "frac_anios_pos", "t_mitad_min",
          "es_corte_todos")


def candidatas(P: Panel, reps: int, efectos=(0.0, 0.0, 0.03, 0.05, 0.07, 0.10, 0.15), seed: int = 20261212,
               rep_mask=None, mundo: str = "realista") -> pd.DataFrame:
    """Para el metamodelo de replicabilidad: en cada mundo (efecto sorteado de `efectos`, mitad sin señal) se congelan las K_MAX
    mejores elegibles de pseudo-DESC como en `cadena_tablas` y se guarda, por candidata, rasgos medidos SOLO en pseudo-DESC, si es la
    plantada (verdadera) y si replicó en pseudo-REP (t > 1,645 con el mismo signo). Nada de pseudo-REP entra en los rasgos."""
    rep_mask = particion_meses(P.fechas) if rep_mask is None else rep_mask
    _incidencia(P)
    des = ~rep_mask
    anio = P.fechas // 10000
    fric = P.celdas.fric_r.to_numpy()
    filas = []
    for r in range(reps):
        rng = np.random.default_rng([seed, r, 1 if mundo == "realista" else 2])
        ef = float(rng.choice(np.asarray(efectos, float)))
        Y, info = replica(P, ef, rng, mundo)
        fv = verdad(P, info)
        Sd = sumas(P, Y, "dia"); N = P._N_dia
        n_des = N[:, des].sum(1)
        t = _t(Sd[:, des])
        eleg = (n_des >= N_MIN) & (fric <= FRICCION_MAX_R)
        cand = np.flatnonzero(eleg)
        hip = cand[np.argsort(-t[cand])][:K_MAX]
        dd = np.flatnonzero(des)
        mitad = np.array_split(dd, 2)
        t_rep = _t(Sd[:, rep_mask])
        for k, c in enumerate(hip):
            sd_c = Sd[c, des]
            por_anio = pd.Series(sd_c).groupby(anio[des]).sum()
            activos = por_anio[pd.Series(N[c, des]).groupby(anio[des]).sum() > 0]
            filas.append(dict(familia=P.familia, rep=r, efecto=ef, celda=int(c), t_desc=float(t[c]), rango=k + 1, n_eleg=int(len(cand)),
                              brecha_t=float(t[c] - t[hip[k + 1]]) if k + 1 < len(hip) else 0.0, n_desc=int(n_des[c]),
                              ses_desc=int((N[c, des] > 0).sum()), fric_r=float(fric[c]),
                              media_desc=float(sd_c.sum() / max(n_des[c], 1)),
                              frac_anios_pos=float((activos > 0).mean()) if len(activos) else 0.0,
                              t_mitad_min=float(min(_t(Sd[[c]][:, m])[0] for m in mitad)),
                              es_corte_todos=int(P.celdas.corte.iat[c] == "todos"),
                              verdadera=int(fv[c] >= FRAC_VERDAD), replico=int(t_rep[c] > 1.645)))
    return pd.DataFrame(filas)
