"""Más muestra para la confirmación, sin tocar sellados: cuatro fuentes medidas en el banco de señales plantadas (2026-12-12).

Pre-registro: `docs/research/muestra_confirmacion_20261212/PREREGISTRO.md`. Depende del banco de PR 210
(`edgelab/discovery/banco_plantado.py`). Sólo filas DESC (el cargador estricto de `control_nullius`). Todas las variantes usan la
misma exploración que E0 (las K_MAX mejores elegibles por t en la parte de exploración) y las mismas puertas de la confirmación
(≥ 30 sesiones, ≥ 4/5 bloques, R neto > 0, BH q 0,10 sobre las congeladas). Lo único que cambia es de dónde sale la muestra con la
que se confirma.

Variantes (cada una contra su propia base, en los mismos mundos):
  P13, P12     otra partición de los meses DESC entre exploración y réplica: 1/3 y 1/2 de los meses a la réplica (E0 usa 2/9, la
               proporción 7:2 de A5). Base: E0.
  M_comb       mercados nuevos equivalentes (como los del PR 214): se apartan max(2, M // 3) mercados de la familia, sorteados en cada
               mundo, que no existen para la exploración. La celda congelada se confirma con su réplica de siempre MÁS toda la
               historia de la misma idea (definición, ejecución, filtro) en los mercados nuevos. Base: E0_exist (E0 sin esos mercados).
  M_solo       ídem, pero confirma sólo con los mercados nuevos (réplica fuera de mercado, la prueba de la transferencia).
  H_larga      historia más larga de las fuentes ya conectadas: la base (E0_corta) ve sólo los 2/3 más recientes de los meses DESC;
               H_larga ve todos (50 % más historia). Es E0 sobre el panel completo.
  F12, F24     forward con una sola mirada: se apartan los últimos 24 meses DESC como «forward» (no los ve nadie para explorar); la
               celda congelada se confirma con su réplica más 12 o 24 meses de forward, con el mismo p de E0, mirando UNA vez.
               Base: E0_sinfwd (E0 sobre los meses anteriores al forward).
  S6, S12, S24 confirmación secuencial con el e-proceso de `edgelab/funnel/secuencial.py` (el del PR 207): observación = suma diaria
               de R neto de la celda, H0 media ≤ 0, mezcla de fracciones FRACCIONES, cota declarada por celda antes de mirar
               (1,5 × máximo diario de |R| + fricción en todo el panel, más 0,25 R por operación del día); e-BH q 0,10 sobre las
               congeladas con el e-valor a 6, 12 o 24 meses de forward. Válido mirando en cualquier momento. Base: E0_sinfwd.

Mundos:
  W1  los del banco de PR 210 (efecto constante en una celda) y sus nulos: E0, P13, P12, E0_corta, H_larga, E0_sinfwd, F*, S*.
      En los nulos se evalúan además E0_exist, M_comb y M_solo (con el sorteo de mercados nuevos de cada mundo).
  W2  «reciente»: el efecto existe sólo en los 2/3 recientes de la historia (cambio de régimen): H_larga contra E0_corta. Verdadera
      = ≥ 50 % de los eventos RECIENTES de la celda plantados.
  W3  mercados nuevos con tres escenarios de transferencia de la idea plantada (celda de un mercado existente): «no_transfiere»
      (sólo esa celda), «parcial» (esa celda + la mitad de los mercados nuevos de la idea, hacia arriba), «transfiere» (+ todos).
      Verdadera = ≥ 50 % de los eventos de la celda EN MERCADOS EXISTENTES plantados.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from edgelab.funnel.secuencial import FRACCIONES

N_PERM = 2000
SES_MIN = 30
Q = 0.10
FRAC_P = {"P13": 1 / 3, "P12": 1 / 2}
FRAC_CORTA = 2 / 3
MESES_FWD = 24
HORIZ_F = (12, 24)
HORIZ_S = (6, 12, 24)
EFECTO_MAX = 0.25
ARMAS_W1 = ("E0", "P13", "P12", "E0_corta", "H_larga", "E0_sinfwd", "F12", "F24", "S6", "S12", "S24")
ARMAS_M = ("E0_exist", "M_comb", "M_solo")
ARMAS_W2 = ("E0_corta", "H_larga")
ESC_M = ("no_transfiere", "parcial", "transfiere")


# ------------------------------------------------------------------------------------------------------------------ estructura
class Contexto:
    """Lo fijo de un panel: máscaras de meses, mapa de ideas, mercado de cada evento y cotas del e-proceso."""

    def __init__(self, P, fuente_ev: np.ndarray):
        from edgelab.discovery import banco_plantado as BP
        self.P = P
        BP._incidencia(P)
        self.fu = np.asarray(fuente_ev).astype(str)
        self.mercados = sorted(set(self.fu))
        self.rep = BP.particion_meses(P.fechas)
        self.rep_p = {k: BP.particion_meses(P.fechas, f) for k, f in FRAC_P.items()}
        meses = P.fechas // 100
        um = np.unique(meses)
        self.reciente = meses >= um[int(math.floor(len(um) * (1 - FRAC_CORTA)))]
        self.fwd = meses >= um[-MESES_FWD]
        self.fwd_h = {h: self.fwd & (meses < um[-MESES_FWD + h]) if h < MESES_FWD else self.fwd.copy() for h in sorted(set(HORIZ_F + HORIZ_S))}
        C = P.celdas
        self.clave = (C.defn.astype(str) + "|" + C.ejec.astype(str) + "|" + C.filtro.astype(str)).to_numpy()
        self.corte = C.corte.to_numpy().astype(str)
        self.todos_de = {k: c for c, (k, ct) in enumerate(zip(self.clave, self.corte)) if ct == "todos"}
        self.por_idea: dict = {}
        for c, (k, ct) in enumerate(zip(self.clave, self.corte)):
            if ct != "todos":
                self.por_idea.setdefault(k, {})[ct] = c
        self.n_nuevos = max(2, len(self.mercados) // 3)
        filas, cols = P._inc
        js = C.j.to_numpy()
        a = np.nan_to_num(np.abs(P.r[cols, js[filas]])) + np.nan_to_num(P.fr[cols, js[filas]])
        absd = BP._agrupar(P, filas, cols, a, "dia")
        self.cota = 1.5 * absd.max(1) + EFECTO_MAX * P._N_dia.max(1)
        self.unos = np.ones(len(P.dia_ev))
        rec_ev = self.reciente[P.dia_ev]
        self.n_rec = BP._agrupar(P, filas, cols, rec_ev[cols].astype(float), "dia").sum(1)


def _contar(P, evm, por, celdas=None):
    from edgelab.discovery import banco_plantado as BP
    filas, cols = P._inc
    return BP._agrupar(P, filas, cols, evm[cols].astype(float), por, celdas=celdas)


def _sumar(P, Y, evm, por, celdas=None):
    from edgelab.discovery import banco_plantado as BP
    filas, cols = P._inc
    js = P.celdas.j.to_numpy()
    return BP._agrupar(P, filas, cols, np.nan_to_num(Y[cols, js[filas]]) * evm[cols], por, celdas=celdas)


def _bh(ps, q=None):
    from edgelab.discovery import banco_plantado as BP
    return BP._bh(ps, Q if q is None else q)


def _ebh(es, q=None):
    """e-BH (Wang y Ramdas 2022): rechaza las k mayores con e_(k) ≥ m / (k q)."""
    q = Q if q is None else q
    es = np.asarray(es, float); m = len(es); o = np.argsort(-es)
    ok = es[o] >= m / (q * np.arange(1, m + 1))
    k = (np.flatnonzero(ok).max() + 1) if ok.any() else 0
    nom = np.zeros(m, bool); nom[o[:k]] = True
    return nom


# ------------------------------------------------------------------------------------------------------------------ cadena
def explorar(X: Contexto, Sd, Nd, des) -> np.ndarray:
    from edgelab.discovery import banco_plantado as BP
    t = BP._t(Sd[:, des])
    eleg = (Nd[:, des].sum(1) >= BP.N_MIN) & (X.P.celdas.fric_r.to_numpy() <= BP.FRICCION_MAX_R)
    cand = np.flatnonzero(eleg)
    return cand[np.argsort(-t[cand])][:BP.K_MAX]


def p_confirmacion(X: Contexto, Y, hip, rep_dias, rng, evm=None, extra=None, solo_extra=False, n_perm=None):
    """El p por signo de cada unidad mercado|fecha de `cadena_tablas` y sus puertas, sobre la réplica `rep_dias` (y, si hay, las
    unidades «extra»: (celdas, máscara de eventos, máscara de días) que se suman a cada congelada). Devuelve (ps, puertas)."""
    n_perm = N_PERM if n_perm is None else n_perm
    P = X.P
    evm = X.unos if evm is None else evm
    U = P.unidad_fecha
    rep_u = np.isin(U, P.fechas[rep_dias])
    S1 = _sumar(P, Y, evm, "uni", hip)[:, rep_u]; N1 = _contar(P, evm, "uni", hip)[:, rep_u]; f1 = U[rep_u]
    F = rng.choice(np.array([-1.0, 1.0]), (n_perm, S1.shape[1]))
    if extra is not None:
        cel2, evm2, dias2 = extra
        u2 = np.isin(U, P.fechas[dias2])
        ok2 = np.array([c >= 0 for c in cel2])
        c2 = np.where(ok2, cel2, hip)
        S2 = _sumar(P, Y, evm2, "uni", c2)[:, u2]; N2 = _contar(P, evm2, "uni", c2)[:, u2]; f2 = U[u2]
        S2[~ok2] = 0; N2[~ok2] = 0
        F2 = rng.choice(np.array([-1.0, 1.0]), (n_perm, S2.shape[1]))
    ps, G = [], []
    for i in range(len(hip)):
        partes = [] if solo_extra else [(S1[i], N1[i], f1, F)]
        if extra is not None:
            partes.append((S2[i], N2[i], f2, F2))
        su, nu, fu, Fs = [], [], [], []
        for s, n, f, FF in partes:
            act = np.flatnonzero(n > 0)
            su.append(s[act]); nu.append(n[act]); fu.append(f[act]); Fs.append(FF[:, act])
        su = np.concatenate(su) if su else np.zeros(0); nu = np.concatenate(nu) if nu else np.zeros(0)
        fu = np.concatenate(fu) if fu else np.zeros(0, np.int64)
        ntot = nu.sum()
        if ntot < 10:
            ps.append(1.0); G.append(dict(ses=0, bloques=0, media=0.0)); continue
        Fc = np.hstack(Fs)
        m0 = su.sum() / ntot
        mm = (Fc @ su) / ntot
        ps.append((1 + (mm >= m0).sum()) / (n_perm + 1))
        o = np.argsort(fu, kind="stable")
        bpos = sum(su[b].sum() > 0 for b in np.array_split(o, min(5, len(su))) if len(b))
        G.append(dict(ses=len(su), bloques=int(bpos), media=float(m0)))
    return ps, G


def pasa_puertas(g) -> bool:
    return g["ses"] >= SES_MIN and g["bloques"] >= 4 and g["media"] > 0


def confirmar(X: Contexto, Y, hip, rep_dias, rng, evm=None, extra=None, solo_extra=False, n_perm=None):
    """`p_confirmacion` + BH q 0,10 + puertas. Devuelve (confirmadas, puertas)."""
    ps, G = p_confirmacion(X, Y, hip, rep_dias, rng, evm, extra, solo_extra, n_perm)
    nom = _bh(ps)
    conf = [int(h) for h, g, nb in zip(hip, G, nom) if nb and pasa_puertas(g)]
    return conf, G


def e_valores(X: Contexto, Sd_hip, hip, dias) -> np.ndarray:
    """E-valor al final de `dias` (en orden de fecha) del e-proceso mezcla de `secuencial.EProceso` (H0: media ≤ 0), por celda.
    Una observación fuera de la cota declarada detiene el proceso sin confirmar (LIMITE_VIOLADO → e = 0)."""
    out = []
    for i, c in enumerate(hip):
        x = Sd_hip[i, dias]
        L = X.cota[c]
        if np.any(np.abs(x) > L):
            out.append(0.0); continue
        lam = np.asarray(FRACCIONES) / L
        lk = np.log1p(np.outer(lam, x)).sum(1)
        mx = lk.max()
        out.append(float(math.exp(mx) * np.exp(lk - mx).mean()))
    return np.array(out)


def secuencial(X: Contexto, Y, hip, dias, G) -> list:
    if not len(hip):
        return []
    Sd = _sumar(X.P, Y, X.unos, "dia", hip)
    e = e_valores(X, Sd, hip, dias)
    nom = _ebh(e)
    return [int(h) for h, g, nb in zip(hip, G, nom) if nb and g["ses"] >= SES_MIN and g["bloques"] >= 4 and g["media"] > 0]


def e0_con(X: Contexto, Y, des, rep, perm_seed, evm=None, Sd=None, Nd=None):
    """E0 (cadena sin MDE) con exploración en los días `des` y réplica en `rep`, sobre los eventos de `evm`."""
    P = X.P
    evm = X.unos if evm is None else evm
    Sd = _sumar(P, Y, evm, "dia") if Sd is None else Sd
    Nd = _contar(P, evm, "dia") if Nd is None else Nd
    hip = explorar(X, Sd, Nd, des)
    if not len(hip):
        return [], hip
    conf, _ = confirmar(X, Y, hip, rep, np.random.default_rng(perm_seed), evm)
    return conf, hip


# ------------------------------------------------------------------------------------------------------------------ armas
def armas_w1(X: Contexto, Y, perm_seed, con_m=False, rng_m=None) -> dict:
    P = X.P
    Sd = _sumar(P, Y, X.unos, "dia"); Nd = P._N_dia
    rep = X.rep; des = ~rep
    out = {}
    out["E0"], _ = e0_con(X, Y, des, rep, perm_seed, Sd=Sd, Nd=Nd)
    out["H_larga"] = out["E0"]
    for k, rp in X.rep_p.items():
        out[k], _ = e0_con(X, Y, ~rp, rp, perm_seed, Sd=Sd, Nd=Nd)
    out["E0_corta"], _ = e0_con(X, Y, des & X.reciente, rep & X.reciente, perm_seed, Sd=Sd, Nd=Nd)
    d0, r0 = des & ~X.fwd, rep & ~X.fwd
    out["E0_sinfwd"], hip = e0_con(X, Y, d0, r0, perm_seed, Sd=Sd, Nd=Nd)
    for h in HORIZ_F:
        out[f"F{h}"] = confirmar(X, Y, hip, r0 | X.fwd_h[h], np.random.default_rng(perm_seed))[0] if len(hip) else []
    for h in HORIZ_S:
        dias = r0 | X.fwd_h[h]
        G = confirmar(X, Y, hip, dias, np.random.default_rng(perm_seed), n_perm=1)[1] if len(hip) else []
        out[f"S{h}"] = secuencial(X, Y, hip, dias, G)
    if con_m:
        out.update(armas_m(X, Y, perm_seed, nuevos_sorteo(X, rng_m)))
    return out


def nuevos_sorteo(X: Contexto, rng) -> list:
    return sorted(rng.choice(np.array(X.mercados), X.n_nuevos, replace=False).tolist())


def armas_m(X: Contexto, Y, perm_seed, nuevos) -> dict:
    P = X.P
    nue = np.isin(X.fu, nuevos)
    evm1, evm2 = (~nue).astype(float), nue.astype(float)
    Sd = _sumar(P, Y, evm1, "dia"); Nd = _contar(P, evm1, "dia")
    des, rep = ~X.rep, X.rep
    hip = explorar(X, Sd, Nd, des)
    out = {"_nuevos": nuevos, "_evm": evm1}
    if not len(hip):
        return {**out, "E0_exist": [], "M_comb": [], "M_solo": []}
    cel2 = np.array([X.todos_de.get(X.clave[c], -1) for c in hip])
    todos_dias = np.ones(len(P.fechas), bool)
    out["E0_exist"] = confirmar(X, Y, hip, rep, np.random.default_rng(perm_seed), evm1)[0]
    out["M_comb"] = confirmar(X, Y, hip, rep, np.random.default_rng(perm_seed), evm1, (cel2, evm2, todos_dias))[0]
    out["M_solo"] = confirmar(X, Y, hip, rep, np.random.default_rng(perm_seed), evm1, (cel2, evm2, todos_dias), solo_extra=True)[0]
    return out


# ------------------------------------------------------------------------------------------------------------------ mundos
def _ruido(P, rng, mundo):
    D = len(P.fechas)
    sg = rng.choice(np.array([-1.0, 1.0]), D)
    return P.r * sg[P.dia_ev][:, None] - P.fr if mundo == "realista" else (P.r - P.fr) * sg[P.dia_ev][:, None]


def _plantar(P, Y, idx, j, efecto, mundo):
    Y[idx, j] += efecto + (P.fr[idx, j] if mundo == "realista" else 0.0)


def verdad_mask(P, plantados: np.ndarray, j: int, evm: np.ndarray) -> np.ndarray:
    """Fracción de eventos plantados de cada celda (misma ejecución), contando sólo los eventos de `evm`."""
    f = np.zeros(len(P.A))
    js = P.celdas.j.to_numpy()
    for c, idx in enumerate(P.A):
        if js[c] != j:
            continue
        m = evm[idx] > 0
        if m.any():
            f[c] = plantados[idx][m].mean()
    return f


def mundo_w2(X: Contexto, efecto, rng, mundo):
    P = X.P
    Y = _ruido(P, rng, mundo)
    if efecto <= 0:
        return Y, None
    C = P.celdas
    cand = np.flatnonzero(C.plantable.to_numpy() & (X.n_rec >= 60))
    c0 = int(rng.choice(cand)); j = int(C.j.iat[c0])
    idx = P.A[c0]; idx = idx[X.reciente[P.dia_ev[idx]]]
    _plantar(P, Y, idx, j, efecto, mundo)
    pl = np.zeros(len(P.dia_ev), bool); pl[idx] = True
    return Y, verdad_mask(P, pl, j, X.reciente[P.dia_ev].astype(float))


def mundo_w3(X: Contexto, efecto, rng, mundo, escenario):
    P = X.P
    Y = _ruido(P, rng, mundo)
    nuevos = nuevos_sorteo(X, rng)
    evm1 = (~np.isin(X.fu, nuevos)).astype(float)
    if efecto <= 0:
        return Y, nuevos, None
    C = P.celdas
    cand = np.flatnonzero(C.plantable.to_numpy() & ~np.isin(X.corte, ["todos", *nuevos]))
    c0 = int(rng.choice(cand)); j = int(C.j.iat[c0])
    m = X.por_idea.get(X.clave[c0], {})
    nc = [m[f] for f in nuevos if f in m]
    if escenario == "no_transfiere":
        k = 0
    elif escenario == "parcial":
        k = int(math.ceil(len(nc) / 2))
    else:
        k = len(nc)
    celdas = [c0] + [nc[i] for i in rng.permutation(len(nc))[:k]]
    idx = np.unique(np.concatenate([P.A[c] for c in celdas]))
    _plantar(P, Y, idx, j, efecto, mundo)
    pl = np.zeros(len(P.dia_ev), bool); pl[idx] = True
    return Y, nuevos, verdad_mask(P, pl, j, evm1)


# ------------------------------------------------------------------------------------------------------------------ corridas
def _filas(fam, mundo, diseno, escenario, ef, r, res, fv, armas):
    from edgelab.discovery import banco_plantado as BP
    out = []
    for a in armas:
        d = res[a]; v = [c for c in d if fv is not None and fv[c] >= BP.FRAC_VERDAD]
        out.append(dict(familia=fam, mundo=mundo, diseno=diseno, escenario=escenario, protocolo=a, efecto=ef, rep=r,
                        descubiertas=len(d), verdaderas=len(v), falsas=len(d) - len(v), detecto=bool(v)))
    return out


def correr_w1(X: Contexto, efectos, reps, mundo="realista", seed=20261211) -> pd.DataFrame:
    """Mundos de `banco_plantado.correr` (mismas semillas): con efecto 0 son los nulos y se evalúan también las armas M."""
    from edgelab.discovery import banco_plantado as BP
    P = X.P; filas = []
    for ef in efectos:
        for r in range(reps):
            s = [seed, int(round(ef * 1e4)), r]
            rng = np.random.default_rng(s + [1 if mundo == "realista" else 2])
            Y, info = BP.replica(P, ef, rng, mundo)
            fv = BP.verdad(P, info)
            nulo = ef <= 0
            res = armas_w1(X, Y, s + [7], con_m=nulo, rng_m=np.random.default_rng(s + [1 if mundo == "realista" else 2, 31]))
            filas += _filas(P.familia, mundo, "W1", "constante", ef, r, res, fv, ARMAS_W1 + (ARMAS_M if nulo else ()))
    return pd.DataFrame(filas)


def correr_w2(X: Contexto, efectos, reps, mundo="realista", seed=20261211) -> pd.DataFrame:
    P = X.P; filas = []
    rep, des = X.rep, ~X.rep
    for ef in efectos:
        for r in range(reps):
            s = [seed, int(round(ef * 1e4)), r]
            rng = np.random.default_rng(s + [1 if mundo == "realista" else 2, 41])
            Y, fv = mundo_w2(X, ef, rng, mundo)
            Sd = _sumar(P, Y, X.unos, "dia")
            res = {"H_larga": e0_con(X, Y, des, rep, s + [7, 41], Sd=Sd, Nd=P._N_dia)[0],
                   "E0_corta": e0_con(X, Y, des & X.reciente, rep & X.reciente, s + [7, 41], Sd=Sd, Nd=P._N_dia)[0]}
            filas += _filas(P.familia, mundo, "W2", "reciente", ef, r, res, fv, ARMAS_W2)
    return pd.DataFrame(filas)


def correr_w3(X: Contexto, efectos, reps, escenario, mundo="realista", seed=20261211) -> pd.DataFrame:
    P = X.P; filas = []
    code = 51 + ESC_M.index(escenario)
    for ef in efectos:
        for r in range(reps):
            s = [seed, int(round(ef * 1e4)), r]
            rng = np.random.default_rng(s + [1 if mundo == "realista" else 2, code])
            Y, nuevos, fv = mundo_w3(X, ef, rng, mundo, escenario)
            res = armas_m(X, Y, s + [7, code], nuevos)
            filas += _filas(P.familia, mundo, "W3", escenario, ef, r, res, fv, ARMAS_M)
    return pd.DataFrame(filas)


# ------------------------------------------------------------------------------------------------------- nulos ampliados
ARMAS_NULOS = ("E0", "P12", "E0_sinfwd", "F12", "F24")


def armas_nulos(X: Contexto, Y, perm_seed) -> dict:
    """Sólo las armas de MUESTRA_NULOS_20261212 (E0 y P12; E0_sinfwd, F12 y F24), con el mismo código que `armas_w1`."""
    P = X.P
    Sd = _sumar(P, Y, X.unos, "dia"); Nd = P._N_dia
    rep = X.rep; des = ~rep
    out = {}
    out["E0"], _ = e0_con(X, Y, des, rep, perm_seed, Sd=Sd, Nd=Nd)
    rp = X.rep_p["P12"]
    out["P12"], _ = e0_con(X, Y, ~rp, rp, perm_seed, Sd=Sd, Nd=Nd)
    d0, r0 = des & ~X.fwd, rep & ~X.fwd
    out["E0_sinfwd"], hip = e0_con(X, Y, d0, r0, perm_seed, Sd=Sd, Nd=Nd)
    for h in HORIZ_F:
        out[f"F{h}"] = confirmar(X, Y, hip, r0 | X.fwd_h[h], np.random.default_rng(perm_seed))[0] if len(hip) else []
    return out


def correr_nulos(X: Contexto, r_ini: int, r_fin: int, mundo="realista", seed=20261212) -> pd.DataFrame:
    """Mundos nulos de `banco_plantado.replica` con efecto 0 y semillas nuevas (20261212, no las 20261211 ya usadas)."""
    from edgelab.discovery import banco_plantado as BP
    P = X.P; filas = []
    for r in range(r_ini, r_fin):
        s = [seed, 0, r]
        Y, info = BP.replica(P, 0.0, np.random.default_rng(s + [1 if mundo == "realista" else 2]), mundo)
        fv = BP.verdad(P, info)
        filas += _filas(P.familia, mundo, "W1", "constante", 0.0, r, armas_nulos(X, Y, s + [7]), fv, ARMAS_NULOS)
    return pd.DataFrame(filas)


# ------------------------------------------------------------------------------------------------- umbral junto con la muestra
def armas_umbral(X: Contexto, Y, perm_seed) -> dict:
    """Las armas de `armas_nulos`, pero devolviendo las candidatas congeladas con su p y sus puertas (sin aplicar BH), para fijar
    el q de BH después: {arma: [(celda, p, pasa_puertas), ...]}. Mismo código y mismas semillas de permutación que `armas_nulos`."""
    P = X.P
    Sd = _sumar(P, Y, X.unos, "dia"); Nd = P._N_dia
    rep = X.rep; des = ~rep

    def cands(d, r, hip=None):
        hip = explorar(X, Sd, Nd, d) if hip is None else hip
        if not len(hip):
            return [], hip
        ps, G = p_confirmacion(X, Y, hip, r, np.random.default_rng(perm_seed))
        return [(int(h), float(p), pasa_puertas(g)) for h, p, g in zip(hip, ps, G)], hip

    out = {}
    out["E0"], _ = cands(des, rep)
    rp = X.rep_p["P12"]
    out["P12"], _ = cands(~rp, rp)
    d0, r0 = des & ~X.fwd, rep & ~X.fwd
    out["E0_sinfwd"], hip = cands(d0, r0)
    for h in HORIZ_F:
        out[f"F{h}"] = cands(d0, r0 | X.fwd_h[h], hip)[0] if len(hip) else []
    return out


def confirmadas_con_q(cands, q) -> list:
    """Las candidatas de `armas_umbral` que BH con `q` rechaza y que pasan las puertas."""
    if not cands:
        return []
    nom = _bh([p for _, p, _ in cands], q)
    return [c for (c, _, ok), nb in zip(cands, nom) if nb and ok]


def correr_umbral(X: Contexto, efecto: float, r_ini: int, r_fin: int, mundo="realista", seed=20261213) -> pd.DataFrame:
    """Una fila por candidata congelada (familia, mundo, efecto, rep, arma, celda, p, puertas, verdadera)."""
    from edgelab.discovery import banco_plantado as BP
    P = X.P; filas = []
    for r in range(r_ini, r_fin):
        s = [seed, int(round(efecto * 1e4)), r]
        Y, info = BP.replica(P, efecto, np.random.default_rng(s + [1 if mundo == "realista" else 2]), mundo)
        fv = BP.verdad(P, info)
        for a, cs in armas_umbral(X, Y, s + [7]).items():
            if not cs:
                filas.append(dict(familia=P.familia, mundo=mundo, efecto=efecto, rep=r, arma=a, celda=-1, p=1.0, puertas=False,
                                  verdadera=False))
            for c, p, ok in cs:
                filas.append(dict(familia=P.familia, mundo=mundo, efecto=efecto, rep=r, arma=a, celda=c, p=p, puertas=ok,
                                  verdadera=bool(fv is not None and fv[c] >= BP.FRAC_VERDAD)))
    return pd.DataFrame(filas)
