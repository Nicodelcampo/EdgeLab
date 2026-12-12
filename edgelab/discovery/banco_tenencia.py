"""Banco de señales plantadas para reglas que mantienen la posición overnight o varios días (2026-12-12).

Mide qué detecta cada protocolo cuando la señal es conocida: la cadena vigente (búsqueda en DESC, puertas de costo y de potencia,
réplica con BH) y E0 (una sola hipótesis prespecificada contra placebo). Plan: `docs/research/banco_tenencia_20261212/PLAN.md`.

Ruido: cuatro tramos por sesión (cierre previo → 09:30 → 14:00 → 16:00 → cierre) de 9 futuros fuera de índices, sólo sesiones DESC de A5,
con el signo de cada sesión sorteado (el mismo para todos los tramos y mercados de la sesión). No se interpreta ningún rendimiento:
lo único que se mide es si un protocolo encuentra la señal plantada. Unidades: retorno de la tenencia en puntos sobre su vol
(desvíos del horizonte); el costo canónico de `edgelab/costos.py` en las mismas unidades.

Cada regla es una lista de operaciones (frontera de entrada, frontera de salida, signo, día clave). Una frontera b = 4·día + j es el
precio j de ese día: 0 = 09:30, 1 = 14:00, 2 = 16:00, 3 = cierre de la sesión. El tramo j del día d termina en la frontera 4d + j.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from edgelab.research.motor_regimen_2etapas import _t_sf_scalar

CLASES = {"Tasas": ("ZN", "ZB"), "FX": ("6E", "6B"), "Metales": ("GC", "SI", "HG"), "Energia": ("CL", "NG")}
MERCADOS = tuple(m for v in CLASES.values() for m in v)
CLASE_DE = {m: c for c, v in CLASES.items() for m in v}
MOMENTO_MIN = {"p_0930": (540, 570), "p_1400": (810, 840), "p_1600": (930, 960)}     # vela usada dentro de los 30 min previos
VOL_VENTANA = 60
FAMILIAS = ("F1_pre_evento", "F2_reversion", "F3_semanal", "F4_fin_de_mes")


# ----------------------------------------------------------------------------------------------------------------------- panel
@dataclass
class Panel:
    fechas: np.ndarray                 # int YYYYMMDD, eje común de sesiones DESC
    mes: np.ndarray                    # índice del mes de cada fecha (0..n_meses-1)
    meses: np.ndarray                  # YYYYMM de cada índice de mes
    mercados: tuple
    tramos: np.ndarray                 # [día, mercado, 4] en puntos (NaN donde no hay dato o hay corte de tramo DESC)
    var: np.ndarray                    # [día, mercado, 4] varianza causal de cada tramo en puntos²
    costo_pts: np.ndarray              # [mercado] fricción ida y vuelta en puntos
    semana: np.ndarray                 # índice de semana (lunes a viernes) de cada fecha
    ultimo_del_mes: np.ndarray         # bool: última sesión del mes en el eje
    _cum: dict = field(default_factory=dict)

    @property
    def n_dias(self) -> int:
        return len(self.fechas)

    @property
    def n_meses(self) -> int:
        return len(self.meses)


def _cortes_desc(fechas: np.ndarray) -> np.ndarray:
    """True en el día d si entre la sesión d−1 y la d hay un día hábil que no es DESC (empieza un tramo nuevo)."""
    from edgelab.holdout import a5_bloque
    out = np.zeros(len(fechas), bool)
    out[0] = True
    ts = pd.to_datetime(fechas.astype(str))
    for i in range(1, len(fechas)):
        d = ts[i - 1] + pd.Timedelta(days=1)
        while d < ts[i]:
            if d.weekday() < 5 and a5_bloque(int(d.strftime("%Y%m%d"))) != "DESC":
                out[i] = True
                break
            d += pd.Timedelta(days=1)
    return out


def armar_panel(T: pd.DataFrame, costos_pts: dict, mercados=None, vol_ventana: int | None = None) -> Panel:
    """Del CSV de momentos por sesión DESC (`momentos_desc.csv.gz`) al panel de tramos. Todo lo que sale del CSV ya es DESC; esto lo
    vuelve a verificar con `a5_bloque` y corta los tramos donde hay un mes no DESC en el medio. `mercados` y `vol_ventana` por defecto:
    MERCADOS y VOL_VENTANA del módulo, leídos en la llamada."""
    from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque
    mercados = MERCADOS if mercados is None else mercados
    vol_ventana = VOL_VENTANA if vol_ventana is None else vol_ventana
    T = T[T["mercado"].isin(mercados)].copy()
    fechas = np.array(sorted(T["f"].astype(int).unique()))
    malos = [f for f in fechas if f >= HOLDOUT_PRIMERA_SESION_INT or a5_bloque(int(f)) != "DESC"]
    if malos:
        raise ValueError(f"sesiones fuera de DESC en la entrada: {malos[:5]}")
    corte = _cortes_desc(fechas)
    D, M = len(fechas), len(mercados)
    pos = {f: i for i, f in enumerate(fechas)}
    precios = np.full((D, M, 4), np.nan)
    for k, m in enumerate(mercados):
        X = T[T["mercado"] == m]
        idx = X["f"].astype(int).map(pos).to_numpy()
        for j, (col, (lo, hi)) in enumerate(MOMENTO_MIN.items()):
            v = X[col].to_numpy(float)
            mn = X["min_" + col[2:]].to_numpy(float)
            v = np.where((mn >= lo) & (mn <= hi), v, np.nan)            # un hueco de más de 30 min no da precio
            precios[idx, k, j] = v
        precios[idx, k, 3] = X["p_fin"].to_numpy(float)
    tramos = np.full((D, M, 4), np.nan)
    tramos[1:, :, 0] = precios[1:, :, 0] - precios[:-1, :, 3]
    tramos[corte, :, 0] = np.nan
    tramos[:, :, 1:] = np.diff(precios, axis=2)
    # varianza causal por tipo de tramo: media de los cuadrados de los `vol_ventana` tramos anteriores con dato (media cero)
    var = np.full_like(tramos, np.nan)
    for k in range(M):
        for j in range(4):
            x = pd.Series(tramos[:, k, j] ** 2)
            var[:, k, j] = x.shift(1).rolling(vol_ventana, min_periods=vol_ventana // 2).mean().to_numpy()
    tramos[~np.isfinite(var)] = np.nan
    ym = fechas // 100
    meses, mes = np.unique(ym, return_inverse=True)
    ts = pd.to_datetime(fechas.astype(str))
    lunes = (ts - pd.to_timedelta(ts.day_of_week, unit="D")).normalize()
    _, semana = np.unique(lunes.to_numpy(), return_inverse=True)
    ultimo = np.r_[ym[1:] != ym[:-1], True]
    costo = np.array([costos_pts[m] for m in mercados], float)
    return Panel(fechas, mes, meses, tuple(mercados), tramos, var, costo, semana, ultimo)


# --------------------------------------------------------------------------------------------------------------------- operaciones
@dataclass
class Ops:
    """Operaciones de una celda: frontera de entrada y de salida, mercado, signo y día clave (el del evento)."""
    b0: np.ndarray
    b1: np.ndarray
    k: np.ndarray
    s: np.ndarray
    clave: np.ndarray

    def __len__(self):
        return len(self.b0)

    @staticmethod
    def vacias():
        z = np.zeros(0, int)
        return Ops(z, z, z, z.astype(float), z)

    def desplazar(self, dias: int, n_dias: int) -> "Ops":
        """Placebo: el mismo patrón de operaciones corrido `dias` sesiones (circular)."""
        b0 = (self.b0 + 4 * dias) % (4 * n_dias)
        b1 = b0 + (self.b1 - self.b0)
        ok = b1 < 4 * n_dias
        return Ops(b0[ok], b1[ok], self.k[ok], self.s[ok], ((self.clave + dias) % n_dias)[ok])


def _acum(P: Panel, signos: np.ndarray, deriva: np.ndarray | None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Sumas acumuladas por mercado sobre las fronteras: precio (con signo de sesión y deriva plantada), varianza y huecos."""
    x = P.tramos * signos[:, None, None]
    if deriva is not None:
        x = x + deriva
    hueco = ~np.isfinite(x)
    x = np.where(hueco, 0.0, x).transpose(1, 0, 2).reshape(len(P.mercados), -1)
    v = np.where(hueco, 0.0, P.var).transpose(1, 0, 2).reshape(len(P.mercados), -1)
    h = hueco.transpose(1, 0, 2).reshape(len(P.mercados), -1)
    z = np.zeros((len(P.mercados), 1))
    return (np.concatenate([z, np.cumsum(x, 1)], 1), np.concatenate([z, np.cumsum(v, 1)], 1),
            np.concatenate([z, np.cumsum(h, 1)], 1))


def rendimiento(P: Panel, o: Ops, cum) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Rendimiento bruto en desvíos del horizonte, costo en desvíos y máscara de operaciones válidas (sin huecos en la tenencia).
    El tramo i (0-based en el aplanado) termina en la frontera i; la tenencia (b0, b1] suma los tramos b0+1..b1, que en las sumas
    acumuladas con un cero al frente son cum[b1+1] − cum[b0+1]."""
    C, V, H = cum
    a, b = o.b0 + 1, o.b1 + 1
    ok = (H[o.k, b] - H[o.k, a] == 0) & (o.b1 > o.b0)
    var = V[o.k, b] - V[o.k, a]
    ok &= var > 0
    sd = np.sqrt(np.where(ok, var, 1.0))
    r = (C[o.k, b] - C[o.k, a]) * o.s / sd
    c = P.costo_pts[o.k] / sd
    return r, c, ok


# ---------------------------------------------------------------------------------------------------------------------- familias
def fechas_evento(P: Panel, por_anio: int = 8, semilla: int = 20261212) -> np.ndarray:
    """F1: `por_anio` sesiones por año sorteadas una vez (como un calendario de anuncios), con la sesión previa en el mismo tramo."""
    rng = np.random.default_rng(semilla)
    anio = P.fechas // 10000
    ok = np.r_[False, np.isfinite(P.tramos[1:, :, 0]).any(1)]
    out = []
    for a in np.unique(anio):
        c = np.flatnonzero((anio == a) & ok)
        # escala por la fracción del año que es DESC (7/12): mantiene ~8 eventos por año calendario completo
        n = min(len(c), max(1, round(por_anio * len(c) / 252)))
        out.append(np.sort(rng.choice(c, n, replace=False)))
    return np.concatenate(out)


def grilla(familia: str) -> list[dict]:
    g = []
    if familia == "F1_pre_evento":
        for k in range(len(MERCADOS)):
            for e in (1, 2, 3):
                for x in (0, 1, 3):
                    for d in (1, -1):
                        g.append(dict(k=k, entrada=e, salida=x, dir=d))
    elif familia == "F2_reversion":
        for k in range(len(MERCADOS)):
            for L in (1, 2, 3):
                for u in (1.0, 1.5, 2.0):
                    for H in (1, 2, 3, 5):
                        for d in (1, -1):              # 1 = revierte (contra el movimiento), −1 = sigue
                            g.append(dict(k=k, L=L, u=u, H=H, dir=d))
    elif familia == "F3_semanal":
        for k in range(len(MERCADOS)):
            for q in (0.1, 0.2, 0.3):
                for H in (5, 10):
                    for lado in ("alto", "bajo", "ambos"):
                        for e in ("viernes", "lunes"):
                            g.append(dict(k=k, q=q, H=H, lado=lado, entrada=e))
    elif familia == "F4_fin_de_mes":
        for k in range(len(MERCADOS)):
            for e in (1, 2, 3, 5):
                for x in (0, 1, 2, 3):
                    for d in (1, -1):
                        g.append(dict(k=k, entrada=e, salida=x, dir=d))
    else:
        raise ValueError(familia)
    return g


EJES = {"F1_pre_evento": {"entrada": (1, 2, 3), "salida": (0, 1, 3)},
        "F2_reversion": {"L": (1, 2, 3), "u": (1.0, 1.5, 2.0), "H": (1, 2, 3, 5)},
        "F3_semanal": {"q": (0.1, 0.2, 0.3), "H": (5, 10), "entrada": ("viernes", "lunes")},
        "F4_fin_de_mes": {"entrada": (1, 2, 3, 5), "salida": (0, 1, 2, 3)}}


def corrida(familia: str, cel: dict, rng: np.random.Generator) -> dict:
    """E0 mal especificado: el mismo mecanismo con un parámetro corrido un paso (sorteado entre los que tienen vecino)."""
    opciones = []
    for eje, vals in EJES[familia].items():
        i = vals.index(cel[eje])
        for j in (i - 1, i + 1):
            if 0 <= j < len(vals):
                opciones.append((eje, vals[j]))
    eje, v = opciones[rng.integers(len(opciones))]
    return {**cel, eje: v}


@dataclass
class Contexto:
    """Lo que una familia necesita en cada réplica además del panel: rendimientos con signo (F2) y la serie semanal (F3)."""
    cum: tuple
    eventos: np.ndarray
    x_semanal: np.ndarray | None = None        # [semana, mercado]


def ops_celda(P: Panel, familia: str, cel: dict, ctx: Contexto) -> Ops:
    k = cel["k"]
    n = P.n_dias
    if familia == "F1_pre_evento":
        d = ctx.eventos
        b0 = 4 * (d - 1) + cel["entrada"]
        # entrada 1 = 14:00, 2 = 16:00, 3 = cierre de la sesión previa; salida 0 = 09:30, 1 = 14:00, 3 = cierre del día del evento
        b1 = 4 * d + cel["salida"]
        return Ops(b0, b1, np.full(len(d), k), np.full(len(d), float(cel["dir"])), d)
    if familia == "F4_fin_de_mes":
        ult = np.flatnonzero(P.ultimo_del_mes)
        d0 = ult - cel["entrada"]
        d1 = ult + cel["salida"]
        ok = (d0 >= 0) & (d1 < n)
        d0, d1, u = d0[ok], d1[ok], ult[ok]
        return Ops(4 * d0 + 3, 4 * d1 + 3, np.full(len(u), k), np.full(len(u), float(cel["dir"])), u)
    if familia == "F2_reversion":
        C, V, H = ctx.cum
        L, H_ = cel["L"], cel["H"]
        d = np.arange(L, n - H_)
        b = 4 * d + 3 + 1
        a = 4 * (d - L) + 3 + 1
        var = V[k, b] - V[k, a]
        ok = (H[k, b] - H[k, a] == 0) & (var > 0)
        z = np.where(ok, (C[k, b] - C[k, a]) / np.sqrt(np.where(ok, var, 1.0)), 0.0)
        dispara = ok & (np.abs(z) >= cel["u"])
        d = d[dispara]
        s = -np.sign(z[dispara]) * cel["dir"]
        return Ops(4 * d + 3, 4 * (d + H_) + 3, np.full(len(d), k), s.astype(float), d)
    if familia == "F3_semanal":
        x = ctx.x_semanal[:, k]
        sd = 1.0                                                                # serie AR(1) estandarizada
        z_hi = _norm_ppf(1 - cel["q"]) * sd
        lado = cel["lado"]
        sem = np.arange(len(x))
        pos = np.zeros(len(x))
        if lado in ("alto", "ambos"):
            pos[x >= z_hi] = 1.0
        if lado in ("bajo", "ambos"):
            pos[x <= -z_hi] = -1.0
        sem, s = sem[pos != 0], pos[pos != 0]
        # última sesión de cada semana (viernes o el último día hábil con dato) y primera de la siguiente
        fin = np.full(len(x), -1)
        np.maximum.at(fin, P.semana, np.arange(n))
        fin = fin[sem]
        ok = fin >= 0
        sem, s, fin = sem[ok], s[ok], fin[ok]
        if cel["entrada"] == "viernes":
            b0 = 4 * fin + 3
            d1 = fin + cel["H"]
        else:
            b0 = 4 * (fin + 1) + 0
            d1 = fin + cel["H"]
        ok = d1 < n
        return Ops(b0[ok], 4 * d1[ok] + 3, np.full(ok.sum(), k), s[ok], fin[ok])
    raise ValueError(familia)


def _norm_ppf(p: float) -> float:
    return math.sqrt(2) * _erfinv(2 * p - 1)


def _erfinv(y: float) -> float:
    lo, hi = -6.0, 6.0
    for _ in range(80):
        m = 0.5 * (lo + hi)
        if math.erf(m) < y:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


def serie_semanal(n_semanas: int, n_merc: int, rng: np.random.Generator, phi: float = 0.9) -> np.ndarray:
    e = rng.standard_normal((n_semanas, n_merc)) * math.sqrt(1 - phi * phi)
    x = np.empty_like(e)
    x[0] = rng.standard_normal(n_merc)
    for t in range(1, n_semanas):
        x[t] = phi * x[t - 1] + e[t]
    return x


# ------------------------------------------------------------------------------------------------------------------------ plantar
def deriva_plantada(P: Panel, o: Ops, efecto_bruto: np.ndarray) -> np.ndarray:
    """Deriva en puntos que suma `efecto_bruto` desvíos del horizonte a cada operación, repartida entre sus tramos en proporción a
    su varianza. Donde se pisan dos operaciones manda la de mayor deriva absoluta (no se suman, para que el efecto por operación
    quede cerca del plantado)."""
    D, M = P.n_dias, len(P.mercados)
    out = np.zeros(M * 4 * D)
    var = np.nan_to_num(P.var.transpose(1, 0, 2).reshape(M, -1))
    for b0, b1, k, s, e in zip(o.b0, o.b1, o.k, o.s, efecto_bruto):
        tr = np.arange(b0 + 1, b1 + 1)
        v = var[k, tr]
        tot = v.sum()
        if tot <= 0:
            continue
        x = s * e * v / math.sqrt(tot)
        idx = k * 4 * D + tr
        cur = out[idx]
        out[idx] = np.where(np.abs(x) > np.abs(cur), x, cur)
    return out.reshape(M, D, 4).transpose(1, 0, 2)


# ------------------------------------------------------------------------------------------------------------------- estadísticos
def tabla_mensual(P: Panel, ops: list[Ops], cum, mundo: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Por celda y mes: suma de rendimientos netos, cantidad de operaciones, y por celda el costo medio y el desvío por operación."""
    nc, nm = len(ops), P.n_meses
    S = np.zeros((nc, nm))
    N = np.zeros((nc, nm))
    cm = np.zeros(nc)
    for i, o in enumerate(ops):
        if not len(o):
            continue
        r, c, ok = rendimiento(P, o, cum)
        if not ok.any():
            continue
        neto = r[ok] - (c[ok] if mundo == "realista" else 0.0)
        m = P.mes[o.clave[ok]]
        S[i] = np.bincount(m, neto, nm)
        N[i] = np.bincount(m, None, nm)
        cm[i] = c[ok].mean()
    return S, N, cm


def t_meses(S: np.ndarray, meses: np.ndarray) -> np.ndarray:
    x = S[:, meses]
    n = x.shape[1]
    sd = x.std(1, ddof=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(sd > 0, x.mean(1) / (sd / math.sqrt(n)), 0.0)


def bh(p: np.ndarray, q: float) -> np.ndarray:
    n = len(p)
    if n == 0:
        return np.zeros(0, bool)
    o = np.argsort(p)
    lim = q * np.arange(1, n + 1) / n
    pasa = p[o] <= lim
    k = np.flatnonzero(pasa).max() + 1 if pasa.any() else 0
    out = np.zeros(n, bool)
    out[o[:k]] = True
    return out


def _phi(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def cadena(S, N, cm, desc_m, rep_m, mundo, con_puertas=True, K=5, q=0.10, n_min=20, efecto_min=0.10):
    """Cadena de tablas sobre la grilla de una familia. Devuelve índices de celdas que GANAN, las congeladas y por qué se cayeron."""
    nd = N[:, desc_m].sum(1)
    sd_m = S[:, desc_m]
    media_op = np.where(nd > 0, sd_m.sum(1) / np.maximum(nd, 1), 0.0)
    t = t_meses(S, desc_m)
    elegible = (nd >= n_min) & (t > 0)
    if con_puertas:
        cargado = cm if mundo == "realista" else 0.0
        bruto = media_op + cargado
        elegible &= bruto >= 2 * cm
    cand = np.flatnonzero(elegible)
    cong = cand[np.argsort(-t[cand])][:K]
    if not len(cong):
        return np.zeros(0, int), cong, 0
    alfa = q / K
    z_a = _z(1 - alfa)
    probar = []
    for c in cong:
        if con_puertas:
            n_rep = nd[c] * len(rep_m) / len(desc_m)
            # desvío por operación: de la serie mensual (cubre el solapamiento), llevado a operación
            sd_op = sd_m[c].std(ddof=1) * math.sqrt(len(desc_m) / max(nd[c], 1))
            ef = max(0.5 * media_op[c], efecto_min)
            if ef * math.sqrt(n_rep) / max(sd_op, 1e-12) < z_a:            # potencia < 0,5 al α del primer puesto
                continue
        probar.append(c)
    cortadas = len(cong) - len(probar)
    if not probar:
        return np.zeros(0, int), cong, cortadas
    probar = np.array(probar)
    x = S[probar][:, rep_m]
    n = x.shape[1]
    sdv = x.std(1, ddof=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        tr = np.where(sdv > 0, x.mean(1) / (sdv / math.sqrt(n)), 0.0)
    p = np.array([_t_sf_scalar(float(v), n - 1) for v in tr])
    gana = probar[bh(p, q)]
    return gana, cong, cortadas


def _z(p: float) -> float:
    return _norm_ppf(p)


def e0(P: Panel, o_list: list[Ops], cum, mundo: str, desc_m: np.ndarray, rng: np.random.Generator, n_placebo: int = 200,
       alfa: float = 0.05) -> dict:
    """E0: una hipótesis prespecificada (una celda o una canasta de celdas), todos los meses DESC. Información: media mensual contra
    placebo (el mismo patrón corrido en el tiempo). Económico: t de la suma mensual neta > 0. GANA = las dos con α 0,05."""
    def estad(ops):
        S = np.zeros(P.n_meses)
        for o in ops:
            if not len(o):
                continue
            r, c, ok = rendimiento(P, o, cum)
            neto = r[ok] - (c[ok] if mundo == "realista" else 0.0)
            S += np.bincount(P.mes[o.clave[ok]], neto, P.n_meses)
        return S
    S = estad(o_list)
    obs = S[desc_m].mean()
    sd = S[desc_m].std(ddof=1)
    n = len(desc_m)
    t = obs / (sd / math.sqrt(n)) if sd > 0 else 0.0
    p_neto = _t_sf_scalar(float(t), n - 1)
    plac = np.empty(n_placebo)
    for i in range(n_placebo):
        sh = int(rng.integers(20, P.n_dias - 20))
        plac[i] = estad([o.desplazar(sh, P.n_dias) for o in o_list])[desc_m].mean()
    p_info = (1 + (plac >= obs).sum()) / (1 + n_placebo)
    return dict(p_info=p_info, p_neto=p_neto, info=p_info <= alfa, gana=(p_info <= alfa) and (p_neto <= alfa))


def mascara(o: Ops, P: Panel) -> set:
    """Tramos tenidos (mercado, tramo) con su signo, para medir cuánto se pisa una celda con la plantada."""
    out = {}
    for b0, b1, k, s in zip(o.b0, o.b1, o.k, o.s):
        for tr in range(b0 + 1, b1 + 1):
            out[(int(k), int(tr))] = s
    return out


def solape(a: dict, b: dict) -> float:
    if not a or not b:
        return 0.0
    comun = sum(1 for key, s in a.items() if b.get(key) == s)
    return comun / max(len(a), len(b))


# --------------------------------------------------------------------------------------------------------------------------- réplica
def _contexto(P: Panel, familia: str, signos, deriva, eventos, x_sem) -> Contexto:
    return Contexto(_acum(P, signos, deriva), eventos, x_sem)


def replica(P: Panel, familia: str, mundo: str, efecto: float, alcance: str, semilla: int, n_placebo: int = 200,
            fr_desc: float = 7 / 9, n_min_plantar: int = 40) -> dict:
    """Una réplica de una familia: sortea signos, planta (si efecto > 0) y corre los protocolos.
    `alcance`: «mercado» (la señal vive en una celda) o «clase» (la misma regla en todos los mercados de una clase)."""
    rng = np.random.default_rng(semilla)
    signos = rng.choice((-1.0, 1.0), P.n_dias)
    eventos = fechas_evento(P)
    n_sem = int(P.semana.max()) + 1
    x_sem = serie_semanal(n_sem, len(P.mercados), rng) if familia == "F3_semanal" else None
    G = grilla(familia)
    ctx0 = _contexto(P, familia, signos, None, eventos, x_sem)
    ops0 = [ops_celda(P, familia, c, ctx0) for c in G]
    n_ok = np.array([rendimiento(P, o, ctx0.cum)[2].sum() if len(o) else 0 for o in ops0])
    elegibles = np.flatnonzero(n_ok >= n_min_plantar)
    elegida = int(rng.choice(elegibles))
    clave = {k: v for k, v in G[elegida].items() if k != "k"}
    if alcance == "clase":
        mercs = [P.mercados.index(m) for m in CLASES[CLASE_DE[P.mercados[G[elegida]["k"]]]]]
        plant = [i for i, c in enumerate(G) if c["k"] in mercs and {k: v for k, v in c.items() if k != "k"} == clave]
    else:
        plant = [elegida]
    plant = [i for i in plant if n_ok[i] > 0]
    deriva = None
    if efecto > 0:
        deriva = np.zeros_like(P.tramos)
        for i in plant:
            r, c, ok = rendimiento(P, ops0[i], ctx0.cum)
            o = ops0[i]
            sel = Ops(o.b0[ok], o.b1[ok], o.k[ok], o.s[ok], o.clave[ok])
            eb = efecto + (c[ok] if mundo == "realista" else 0.0)
            deriva = deriva + deriva_plantada(P, sel, eb)
    ctx = _contexto(P, familia, signos, deriva, eventos, x_sem) if deriva is not None else ctx0
    ops = [ops_celda(P, familia, c, ctx) for c in G] if familia == "F2_reversion" and deriva is not None else ops0
    S, N, cm = tabla_mensual(P, ops, ctx.cum, mundo)
    perm = rng.permutation(P.n_meses)
    corte = int(round(fr_desc * P.n_meses))
    desc_m, rep_m = np.sort(perm[:corte]), np.sort(perm[corte:])
    masc_p = {}
    for i in plant:
        masc_p.update(mascara(ops0[i], P))
    np_ = N[plant].sum()
    efecto_medido = float(S[plant].sum() / np_) if np_ > 0 else float("nan")
    out = dict(familia=familia, mundo=mundo, efecto=efecto, alcance=alcance, semilla=semilla, efecto_medido=efecto_medido,
               plantada=elegida, n_plantadas=len(plant), n_ops_plantada=int(n_ok[elegida]),
               costo_plantada=float(cm[elegida]), celdas=len(G))
    for nombre, puertas in (("cadena_r2", True), ("cadena_sin_puertas", False)):
        gana, cong, cortadas = cadena(S, N, cm, desc_m, rep_m, mundo, con_puertas=puertas)
        acierto = [g for g in gana if g in plant or (efecto > 0 and solape(mascara(ops[g], P), masc_p) >= 0.5)]
        out[nombre + "_detecta"] = int(efecto > 0 and len(acierto) > 0)
        out[nombre + "_falsos"] = int(len(gana) - len(acierto))
        out[nombre + "_algun_falso"] = int(len(gana) > len(acierto))
        out[nombre + "_congela_plantada"] = int(any(c in plant for c in cong))
        out[nombre + "_cortadas_potencia"] = int(cortadas)
    todos = np.arange(P.n_meses)
    r_ex = e0(P, [ops[i] for i in plant], ctx.cum, mundo, todos, rng, n_placebo)
    out.update(e0_exacto=int(r_ex["gana"]), e0_exacto_info=int(r_ex["info"]), e0_exacto_p_info=r_ex["p_info"])
    G_corr = []
    corr = corrida(familia, G[elegida], rng)
    for i in plant:
        G_corr.append({**corr, "k": G[i]["k"]})
    r_co = e0(P, [ops_celda(P, familia, c, ctx) for c in G_corr], ctx.cum, mundo, todos, rng, n_placebo)
    out.update(e0_corrido=int(r_co["gana"]), e0_corrido_info=int(r_co["info"]))
    return out
