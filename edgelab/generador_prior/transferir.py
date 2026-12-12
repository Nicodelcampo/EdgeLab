"""Generador por transferencia (acción 3 del plan del generador, 2026-12-11; handoff `docs/research/HANDOFF_PLAN_NICO_20261211.md` §3).

Qué hace: toma mecanismos del libro (`config/cartera/edges_probables.json`) con razón económica y regla ya congelada, y los aplica SIN
cambiar nada a los futuros donde nadie los miró. Cada par (mecanismo, mercado no mirado) es una hipótesis de transferencia: la regla no se
eligió en esos datos, así que su lectura es muestra limpia. El N efectivo se gana de dos maneras, sin datos nuevos:

1. **Canasta por fecha de evento**: el retorno de cada evento se promedia entre mercados y la inferencia se hace sobre la serie de fechas
   (el desvío ya incluye la correlación entre mercados). `ganancia_n` dice cuántos mercados independientes «vale» la canasta.
2. **Contracción jerárquica** (bayes empírico normal-normal, mercado → clase → mecanismo, τ² de DerSimonian-Laird): cada mercado toma
   prestada evidencia de su clase y del mecanismo; sirve para ordenar qué mercado mandar a forward, no para nominar por su máximo.

Todo es puro (numpy/pandas) para que el mismo código corra en el notebook de Kaggle (que embebe este archivo) y en los tests. Los datos que
recibe son paneles de sesiones de meses DESC de A5 (`a5_bloque` de A5): el filtro se aplica ANTES de leer precios.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from math import erf, sqrt

import numpy as np
import pandas as pd

UNIVERSO = ("ES", "NQ", "YM", "RTY", "EMD", "ZN", "ZB", "6E", "6B", "GC", "SI", "HG", "CL", "NG")
CLASE = {**{s: "Equity_US" for s in ("ES", "NQ", "YM", "RTY", "EMD")}, **{s: "Rates" for s in ("ZN", "ZB")},
         **{s: "FX" for s in ("6E", "6B")}, **{s: "Metals" for s in ("GC", "SI", "HG")}, **{s: "Energy" for s in ("CL", "NG")}}
VOL_OBJETIVO, W_MIN, W_MAX = 0.10, 0.25, 2.0          # tamaño 1/vol del origen (tools/pre_fomc_limpio_20261127.py)


@dataclass(frozen=True)
class Mecanismo:
    id: str
    regla: str
    justificacion_economica: str
    como_podria_refutarse: str
    origen: tuple
    mirados: tuple                                    # mercados donde la regla ya se midió (en cualquier ventana): no son transferencia
    fuente: str
    libro: str                                        # nivel en EDGES_PROBABLES al congelar
    clases_prior: tuple = field(default=())           # clases donde la literatura espera el efecto (informativo, no filtra)


MECANISMOS = (
    Mecanismo(
        id="TESOROS_FIN_MES_LARGO",
        regla="comprar al cierre del antepenúltimo día hábil del mes y vender al cierre del último (2 sesiones de tenencia)",
        justificacion_economica=("fin de mes: los índices de bonos alargan su duración y los fondos indexados y de pensión rebalancean y "
                                 "reinvierten cupones el último día; la demanda de flujo previsible empuja el precio en esos días"),
        como_podria_refutarse=("canasta de transferencia con media neta <= 0 en DESC; o media de evento no mayor que la del placebo de "
                               "2 sesiones en otros días del mes (sería deriva, no flujo de fin de mes)"),
        origen=("ZN", "ZB"), mirados=("ZN", "ZB"),
        fuente="docs/cartera/EDGES_PROBABLES.md (TESOROS_FIN_MES_LARGO); tools/mecanismos_v5.py::tesoros_fin_de_mes",
        libro="POSIBLE", clases_prior=("Rates", "Equity_US")),
    Mecanismo(
        id="PRE_FOMC",
        regla=("comprar a las 14:00 NY de la sesión previa a un comunicado FOMC programado y vender 5 min antes del comunicado "
               "(13:55; 12:25 los días con conferencia a las 12:30; 14:10 antes de 2013), calendario ex ante de tools/pre_fomc_limpio_20261127.py"),
        justificacion_economica=("prima por cargar riesgo antes de una resolución de incertidumbre macro (Lucca y Moench 2015): los "
                                 "inversores exigen compensación por la exposición al anuncio; afecta a todo activo cuyo precio depende "
                                 "de la tasa y de la demanda de riesgo"),
        como_podria_refutarse=("canasta de transferencia con media neta <= 0 en DESC; o media de evento no mayor que la del placebo "
                               "14:00→13:55 en días sin FOMC (sería deriva de mantener el activo)"),
        origen=("ES", "NQ", "YM"), mirados=("ES", "NQ", "YM", "EMD", "RTY", "GC"),
        fuente="docs/cartera/EDGES_PROBABLES.md (PRE_FOMC); docs/research/pre_fomc_limpio_20261127/RESULTADO.md",
        libro="PROBABLE", clases_prior=("Equity_US",)),
)
POR_ID = {m.id: m for m in MECANISMOS}


def misma_clase(m: Mecanismo, universo=None) -> tuple:
    """Mercados nunca mirados de la misma clase que el origen del mecanismo (`TASA_BASE_TRANSFERENCIA.md`: dentro de la clase la
    transferencia sobrevivió en 5 de 12 casos; entre clases en 0 de 6, más PRE_FOMC no concluyente)."""
    universo = UNIVERSO if universo is None else universo
    clases = {CLASE[s] for s in m.origen if s in CLASE}
    return tuple(s for s in universo if CLASE.get(s) in clases and s not in m.mirados)


def hipotesis(universo=None, mecanismos=None, solo_misma_clase: bool = False) -> list:
    """[(mecanismo, mercado)] con mercado nunca mirado para ese mecanismo: las hipótesis que genera la transferencia.
    Con `solo_misma_clase`, sólo los de la clase del origen: el multiplicador de N que se le adjunta a cada mecanismo nuevo."""
    universo = UNIVERSO if universo is None else universo
    mecanismos = MECANISMOS if mecanismos is None else mecanismos
    if solo_misma_clase:
        return [(m.id, s) for m in mecanismos for s in misma_clase(m, universo)]
    return [(m.id, s) for m in mecanismos for s in universo if s not in m.mirados]


def n_efectivo_corr(C) -> float:
    """N efectivo (participación de autovalores) de una matriz de correlación ya calculada."""
    C = np.asarray(C, float)
    if C.ndim != 2 or C.shape[0] < 2:
        return float(C.shape[0]) if C.ndim == 2 else 1.0
    lam = np.clip(np.linalg.eigvalsh((C + C.T) / 2), 0, None)
    return float(lam.sum() ** 2 / (lam ** 2).sum())


def canasta_que_suma(origen, candidatos, corr, minimo: float = 0.2) -> dict:
    """Arma la canasta de una hipótesis sumando un mercado sólo si agrega N efectivo (decisión de la ronda 2 del generador,
    `generador_ronda2_20261211/RONDA2.md`: «se suma un mercado sólo si agrega N efectivo»). `corr` es la correlación de los
    rendimientos diarios escalados medida ANTES y sólo en DESC (el mapa de potencia), nunca la de los eventos de la prueba: así la
    canasta se fija sin mirar el resultado. Agrega en orden voraz el candidato que más sube el N efectivo, mientras suba al menos
    `minimo`. Devuelve la canasta, su N efectivo y los descartados con lo que habrían sumado."""
    corr = {a: dict(b) for a, b in dict(corr).items()}
    dentro = [s for s in dict.fromkeys(origen) if s in corr]
    if not dentro:
        raise ValueError("ningún mercado de origen tiene correlación medida")
    resto = [s for s in dict.fromkeys(candidatos) if s in corr and s not in dentro]
    sin_dato = [s for s in candidatos if s not in corr]

    def neff(ms):
        return n_efectivo_corr([[corr[a].get(b, 0.0) if a != b else 1.0 for b in ms] for a in ms])
    actual, descartados = neff(dentro), {}
    while resto:
        suma = {s: neff(dentro + [s]) - actual for s in resto}
        mejor = max(suma, key=suma.get)
        if suma[mejor] < minimo:
            descartados.update({s: round(v, 3) for s, v in suma.items()})
            break
        dentro.append(mejor); resto.remove(mejor); actual += suma[mejor]
    return dict(canasta=dentro, n_efectivo=round(actual, 3), descartados=descartados, sin_dato=sin_dato)


# ------------------------------------------------------------------------------------------------------------ eventos (reglas congeladas)
def peso_vol(vol_anual):
    v = np.asarray(vol_anual, float)
    return np.clip(VOL_OBJETIVO / np.where(v > 0, v, np.nan), W_MIN, W_MAX)


def vol20(P: pd.DataFrame) -> pd.Series:
    """Volatilidad anual de 20 sesiones con retornos cierre a cierre SÓLO entre sesiones consecutivas del panel (`consec`) y sin empalme
    (`roll`): nunca une dos tramos separados por meses fuera del panel. Causal: la de la sesión t usa hasta t."""
    r = P["cierre"] / P["cierre"].shift(1) - 1.0
    r = r.where(P["consec"].astype(bool) & ~P["roll"].astype(bool))
    return (r.rolling(20, min_periods=12).std() * np.sqrt(252.0)).clip(lower=0.05)


def eventos_fin_mes(P: pd.DataFrame, fric_pts: float) -> pd.DataFrame:
    """P: panel de un mercado ordenado por `fecha`, columnas fecha, cierre, desde_fin (1 = último día hábil del mes en el calendario de
    sesiones del producto), bloque, consec, roll. Devuelve eventos (entrada en desde_fin 3, salida en desde_fin 1 del mismo mes) y placebo
    (la misma tenencia de 2 sesiones empezando en desde_fin >= 6, sin solaparse)."""
    P = P.reset_index(drop=True); v = vol20(P); f = P["fecha"].to_numpy(); mes = f // 100
    out = []
    for i in range(len(P) - 2):
        j = i + 2
        if mes[i] != mes[j] or not (P.at[i + 1, "consec"] and P.at[j, "consec"]): continue
        if P.loc[i:j, "bloque"].ne("DESC").any() or P.loc[i + 1:j, "roll"].any(): continue
        d = int(P.at[i, "desde_fin"])
        tipo = "evento" if (d == 3 and int(P.at[j, "desde_fin"]) == 1) else ("placebo" if d >= 6 and d % 2 == 0 else None)
        if tipo is None: continue
        p0, p1, vv = float(P.at[i, "cierre"]), float(P.at[j, "cierre"]), float(v.iat[i])
        if not (p0 > 0 and p1 > 0 and np.isfinite(vv)): continue
        w = float(peso_vol(vv)); r = p1 / p0 - 1.0
        out.append(dict(fecha=int(f[j]), tipo=tipo, r_bruto=w * r, r_neto=w * (r - fric_pts / p0)))
    return pd.DataFrame(out, columns=["fecha", "tipo", "r_bruto", "r_neto"])


def eventos_pre_fomc(P: pd.DataFrame, fomc: dict, fric_pts: float) -> pd.DataFrame:
    """P: panel con fecha, cierre, px_1225, px_1355, px_1400, px_1410, bloque, consec, roll. `fomc`: {fecha int: hhmm de salida}.
    Entrada px_1400 de la sesión previa, salida px_<hhmm> del día del comunicado. Placebo: 14:00 → 13:55 en días sin FOMC."""
    P = P.reset_index(drop=True); v = vol20(P); f = P["fecha"].to_numpy(); out = []
    for j in range(1, len(P)):
        i = j - 1
        if not P.at[j, "consec"] or P.at[i, "bloque"] != "DESC" or P.at[j, "bloque"] != "DESC" or P.at[j, "roll"]: continue
        d = int(f[j]); ev = d in fomc
        col = f"px_{fomc[d]}" if ev else "px_1355"
        p0, p1, vv = float(P.at[i, "px_1400"]), float(P.at[j, col]), float(v.iat[i])
        if not (np.isfinite(p0) and np.isfinite(p1) and p0 > 0 and p1 > 0 and np.isfinite(vv)): continue
        w = float(peso_vol(vv)); r = p1 / p0 - 1.0
        out.append(dict(fecha=d, tipo="evento" if ev else "placebo", r_bruto=w * r, r_neto=w * (r - fric_pts / p0)))
    return pd.DataFrame(out, columns=["fecha", "tipo", "r_bruto", "r_neto"])


# ------------------------------------------------------------------------------------------------------------ pooling y N efectivo
def phi(z: float) -> float:
    return 0.5 * (1.0 + erf(z / sqrt(2.0)))


def matriz_eventos(ev: dict, col: str = "r_neto", tipo: str = "evento") -> pd.DataFrame:
    """{mercado: eventos} → matriz fecha × mercado (NaN donde el mercado no tiene ese evento)."""
    cols = {s: e[e["tipo"] == tipo].set_index("fecha")[col] for s, e in ev.items() if len(e)}
    return pd.DataFrame(cols).sort_index()


def n_efectivo(X: pd.DataFrame, min_comun: int = 20) -> float:
    """Número efectivo de mercados por la razón de participación de los autovalores de la correlación ((Σλ)²/Σλ²). Correlación por pares
    con al menos `min_comun` fechas comunes (0 si faltan); se proyecta a semidefinida positiva recortando autovalores negativos."""
    X = X.dropna(axis=1, how="all"); k = X.shape[1]
    if k < 2: return float(k)
    C = X.corr(min_periods=min_comun).fillna(0.0).to_numpy().copy(); np.fill_diagonal(C, 1.0)
    lam = np.clip(np.linalg.eigvalsh((C + C.T) / 2), 0, None)
    return float(lam.sum() ** 2 / (lam ** 2).sum())


def canasta(X: pd.DataFrame, B: int = 20000, seed: int = 20261211) -> dict:
    """Serie de la canasta a pesos iguales por fecha (media de los mercados con ese evento). Inferencia sobre fechas: t y p unilateral
    por inversión de signo por fecha (conserva la correlación entre mercados de una misma fecha)."""
    c = X.mean(axis=1, skipna=True).dropna().to_numpy(); n = len(c)
    if n < 3: return dict(n_fechas=n, media=float(np.mean(c)) if n else None, t=None, p=None, se=None)
    sd = float(c.std(ddof=1)); se = sd / sqrt(n); t = float(c.mean() / se) if se > 0 else 0.0
    rng = np.random.default_rng(seed); Z = (rng.choice((-1.0, 1.0), size=(B, n)) * c).mean(1)
    p = float((1 + (Z >= c.mean()).sum()) / (B + 1))
    return dict(n_fechas=n, media=float(c.mean()), sd=sd, se=se, t=t, p=p, frac_pos=float((c > 0).mean()))


def ganancia_n(X: pd.DataFrame) -> dict:
    """Cuántos mercados independientes vale la canasta: (varianza media del estimador de un mercado solo, a igual número de fechas) /
    (varianza del estimador de la canasta). 1 = no ganó nada; k = como k mercados independientes."""
    X = X.dropna(axis=1, how="all"); c = X.mean(axis=1, skipna=True).dropna()
    if len(c) < 3 or X.shape[1] < 1: return dict(ganancia=None)
    var_sola = float(np.nanmean(X.var(ddof=1).to_numpy())); var_canasta = float(c.var(ddof=1))
    return dict(ganancia=var_sola / var_canasta if var_canasta > 0 else None, n_efectivo_autovalores=n_efectivo(X), mercados=int(X.shape[1]))


def tau2_dl(m: np.ndarray, se: np.ndarray) -> float:
    """τ² de DerSimonian-Laird (heterogeneidad entre unidades)."""
    m, se = np.asarray(m, float), np.asarray(se, float); ok = np.isfinite(m) & np.isfinite(se) & (se > 0); m, se = m[ok], se[ok]
    if len(m) < 2: return 0.0
    w = 1 / se ** 2; mu = (w * m).sum() / w.sum(); Q = (w * (m - mu) ** 2).sum()
    den = w.sum() - (w ** 2).sum() / w.sum()
    return float(max(0.0, (Q - (len(m) - 1)) / den)) if den > 0 else 0.0


def _pool(m, se):
    t2 = tau2_dl(m, se); w = 1 / (np.asarray(se) ** 2 + t2); mu = float((w * m).sum() / w.sum()); return mu, float(sqrt(1 / w.sum())), t2


def contraer(est: pd.DataFrame) -> pd.DataFrame:
    """est: índice mercado, columnas media, se, clase. Bayes empírico en dos niveles: cada clase se agrupa (τ² DL dentro de la clase) y las
    clases hacia el mecanismo (τ² DL entre clases). Devuelve por mercado la media contraída, su desvío posterior y P(θ > 0) aproximada."""
    e = est[np.isfinite(est["media"]) & np.isfinite(est["se"]) & (est["se"] > 0)].copy()
    if e.empty: return e
    cl = {}
    for c, g in e.groupby("clase"):
        mu_c, se_c, t2_c = _pool(g["media"].to_numpy(), g["se"].to_numpy()); cl[c] = (mu_c, se_c, t2_c)
    mus = np.array([v[0] for v in cl.values()]); ses = np.array([v[1] for v in cl.values()])
    mu, se_mu, t2_cl = _pool(mus, ses)
    filas = []
    for s, r in e.iterrows():
        mu_c, se_c, t2_c = cl[r["clase"]]
        # media de la clase contraída hacia el mecanismo
        bc = t2_cl / (t2_cl + se_c ** 2) if (t2_cl + se_c ** 2) > 0 else 0.0
        prior_m = bc * mu_c + (1 - bc) * mu; prior_v = bc * se_c ** 2 if t2_cl > 0 else se_mu ** 2
        prior_v = prior_v + t2_c
        b = prior_v / (prior_v + r["se"] ** 2)
        post = b * r["media"] + (1 - b) * prior_m; post_sd = sqrt(b * r["se"] ** 2)
        filas.append(dict(mercado=s, clase=r["clase"], media=r["media"], se=r["se"], contraida=post, sd_post=post_sd,
                          p_pos=phi(post / post_sd) if post_sd > 0 else float(post > 0), peso_propio=b))
    out = pd.DataFrame(filas).set_index("mercado")
    out.attrs.update(mu_mecanismo=mu, se_mecanismo=se_mu, tau2_entre_clases=t2_cl, clases={k: dict(media=v[0], se=v[1], tau2=v[2]) for k, v in cl.items()})
    return out


def bh(p: list, q: float = 0.10) -> list:
    """Benjamini-Hochberg: True donde se rechaza."""
    p = np.asarray(p, float); n = len(p); o = np.argsort(p); ok = np.zeros(n, bool)
    lim = q * np.arange(1, n + 1) / n; pas = np.flatnonzero(p[o] <= lim)
    if len(pas): ok[o[: pas.max() + 1]] = True
    return ok.tolist()


def medir_mecanismo(ev: dict, mercados) -> dict:
    """Lectura completa de un mecanismo sobre `mercados` (los de transferencia). Pregunta 1: canasta neta. Pregunta 2: evento − placebo."""
    ev = {s: ev[s] for s in mercados if s in ev and len(ev[s])}
    X = matriz_eventos(ev, "r_neto"); Xb = matriz_eventos(ev, "r_bruto"); Pl = matriz_eventos(ev, "r_neto", "placebo")
    por = {}
    for s in X.columns:
        x = X[s].dropna(); pl = Pl[s].dropna() if s in Pl else pd.Series(dtype=float)
        se = float(x.std(ddof=1) / sqrt(len(x))) if len(x) > 2 else np.nan
        por[s] = dict(clase=CLASE.get(s, "?"), n=int(len(x)), media=float(x.mean()) if len(x) else np.nan, se=se,
                      t=float(x.mean() / se) if se and se > 0 else np.nan, media_bruta=float(Xb[s].dropna().mean()),
                      placebo_media=float(pl.mean()) if len(pl) else np.nan, placebo_n=int(len(pl)))
    est = pd.DataFrame(por).T
    for c in ("media", "se", "t", "placebo_media"): est[c] = est[c].astype(float)
    k = contraer(est[["media", "se", "clase"]]) if len(est) else pd.DataFrame()
    can = canasta(X); can_b = canasta(Xb)
    # Pregunta 2: exceso sobre el placebo con la misma exposición (mismo lado, misma tenencia), en la canasta por mes calendario
    pl_c = Pl.mean(axis=1).dropna() if len(Pl.columns) else pd.Series(dtype=float)
    exceso = (can["media"] - float(pl_c.mean())) if (can.get("media") is not None and len(pl_c)) else None
    se_ex = sqrt(can["se"] ** 2 + float(pl_c.var(ddof=1)) / len(pl_c)) if (exceso is not None and can.get("se") and len(pl_c) > 2) else None
    return dict(mercados=list(X.columns), canasta_neta=can, canasta_bruta=can_b, ganancia_n=ganancia_n(X),
                placebo=dict(n_fechas=int(len(pl_c)), media=float(pl_c.mean()) if len(pl_c) else None),
                exceso_sobre_placebo=dict(media=exceso, se=se_ex, t=(exceso / se_ex) if (exceso is not None and se_ex) else None),
                por_mercado=est.reset_index().rename(columns={"index": "mercado"}).to_dict("records"),
                contraccion=dict(por_mercado=k.reset_index().to_dict("records") if len(k) else [],
                                 **{a: k.attrs.get(a) for a in ("mu_mecanismo", "se_mecanismo", "tau2_entre_clases", "clases")}))


# ------------------------------------------------------------------------------------------------------------ paneles desde el M1 de NT8
def fecha_operativa(idx: pd.DatetimeIndex) -> np.ndarray:
    """Sesión (YYYYMMDD int) de cada vela con índice NY sin zona: la sesión de CME empieza a las 18:00 NY del día previo (NY + 6 h), como
    `sqx_catalogo.barras_desde_m1`."""
    t = idx + pd.Timedelta(hours=6)
    return (t.year * 10000 + t.month * 100 + t.day).to_numpy()


def filtrar_desc(M: pd.DataFrame, sesiones_desc: set) -> pd.DataFrame:
    """Primer paso después de leer: deja SÓLO las velas cuya sesión está en `sesiones_desc` (A5 DESC sin embargo). Nada fuera de ese
    conjunto entra a ningún cálculo (vol, rolls, eventos)."""
    return M[np.isin(fecha_operativa(M.index), np.fromiter(sesiones_desc, int))]


def _consecutivas(f: np.ndarray, sesiones_desc: set) -> np.ndarray:
    """True si entre la sesión previa del panel y ésta no hay ningún día hábil fuera de DESC (sólo feriados del mercado)."""
    import datetime as dt
    out = np.zeros(len(f), bool)
    for k in range(1, len(f)):
        d = dt.date(f[k - 1] // 10000, f[k - 1] // 100 % 100, f[k - 1] % 100) + dt.timedelta(days=1)
        fin = dt.date(f[k] // 10000, f[k] // 100 % 100, f[k] % 100); ok = (fin - d).days < 10
        while ok and d < fin:
            if d.weekday() < 5 and int(d.strftime("%Y%m%d")) not in sesiones_desc: ok = False
            d += dt.timedelta(days=1)
        out[k] = ok
    return out


def sesiones_con_roll(M: pd.DataFrame, simbolo: str, k: float | None = None) -> set:
    """Sesiones cuya reapertura PUEDE ser un empalme de contrato (conservador: toda reapertura en la ventana de calendario del producto
    con pausa anómala, o de fin de semana con salto ≥ k × mediana; `roll_nt8.detectar_rolls` toma sólo la mayor por mes). Se ignoran las
    reaperturas tras ≥ 4 días (huecos del filtro DESC: esas tenencias ya caen por `consec`)."""
    from edgelab.metasimu.roll_nt8 import CALENDARIO, K_MEDIANA, reaperturas
    k = K_MEDIANA if k is None else k
    meses, (d0, d1) = CALENDARIO[simbolo]
    r = reaperturas(M); r = r[r["horas"] < 96]
    med = float(np.median(np.abs(r.loc[r["tipo"] == "larga", "salto"]))) if (r["tipo"] == "larga").any() else 0.0
    v = r[r.index.month.isin(meses) & (r.index.day >= d0) & (r.index.day <= d1)]
    sosp = v[(v["tipo"] == "anomala") | ((v["tipo"] == "larga") & (v["salto"].abs() >= k * (med or 1e-12)))]
    return set(fecha_operativa(pd.DatetimeIndex(sosp.index)).tolist())


def panel_diario(M: pd.DataFrame, simbolo: str, sesiones_desc: set) -> pd.DataFrame:
    """Panel por sesión (cierre = última vela) para fin de mes. `desde_fin` cuenta las sesiones del producto hasta el fin del mes
    (1 = último); un mes cuyo último día hábil no es DESC (embargo) queda sin `desde_fin` porque falta su final."""
    import calendar
    M = filtrar_desc(M, sesiones_desc); f = fecha_operativa(M.index)
    P = pd.DataFrame({"fecha": f, "c": M["c"].to_numpy()}).groupby("fecha", sort=True)["c"].last().rename("cierre").reset_index()
    fe = P["fecha"].to_numpy(); P["bloque"] = "DESC"
    P["consec"] = _consecutivas(fe, sesiones_desc); rolls = sesiones_con_roll(M, simbolo); P["roll"] = P["fecha"].isin(rolls)
    mes = fe // 100; P["desde_fin"] = 0
    for m in np.unique(mes):
        y, mm = int(m // 100), int(m % 100); u = calendar.monthrange(y, mm)[1]
        ult = max(d for d in range(u - 6, u + 1) if calendar.weekday(y, mm, d) < 5)
        if y * 10000 + mm * 100 + ult not in sesiones_desc: continue
        idx = np.flatnonzero(mes == m); P.loc[idx, "desde_fin"] = np.arange(len(idx), 0, -1)
    return P


def panel_horario(M: pd.DataFrame, simbolo: str, sesiones_desc: set) -> pd.DataFrame:
    """Panel por día NY con las fotos del origen (`tools/pre_fomc_limpio_20261127.py::_extract_cme_snaps`): último cierre M1 entre 9:30 y
    HH:MM. `cierre` = px_1600 (para el vol20)."""
    M = filtrar_desc(M, sesiones_desc); hh = M.index.hour * 100 + M.index.minute; f = fecha_operativa(M.index)
    cols = {}
    for nom, corte in (("px_1225", 1225), ("px_1355", 1355), ("px_1400", 1400), ("px_1410", 1410), ("cierre", 1600)):
        m = (hh >= 930) & (hh <= corte); cols[nom] = pd.Series(M["c"].to_numpy()[m]).groupby(f[m]).last()
    P = pd.DataFrame(cols).dropna(subset=["cierre"]).rename_axis("fecha").reset_index()
    fe = P["fecha"].to_numpy(); P["bloque"] = "DESC"; P["consec"] = _consecutivas(fe, sesiones_desc)
    P["roll"] = P["fecha"].isin(sesiones_con_roll(M, simbolo))
    return P


# calendario FOMC limpio del origen (copiado de tools/pre_fomc_limpio_20261127.py; tests/generador_prior verifica que coincida)
EXCLUIR_NO_PROGRAMADOS = {
    "2007-06-18", "2007-08-10", "2007-08-17", "2008-01-22", "2008-03-11", "2008-10-08", "2012-07-31", "2013-10-16", "2014-03-04",
    "2019-10-04", "2019-10-11", "2020-03-02", "2020-03-03", "2020-03-19", "2020-03-23", "2020-03-31", "2020-08-27", "2025-08-22"}
CONFERENCIA_1230 = {"2011-04-27", "2011-06-22", "2011-11-02", "2012-01-25", "2012-04-25", "2012-06-20", "2012-09-13", "2012-12-12"}


def calendario_fomc(cal: pd.DataFrame, sesiones_desc: set, desde: str = "2008-01-01") -> dict:
    """{fecha int: hhmm de salida} de comunicados programados con la sesión del comunicado en DESC (la entrada se exige DESC al armar el
    evento). `cal`: us_market_events_calendar_2006_2026 (índice fecha, columna is_fomc_statement_day)."""
    idx = pd.to_datetime(cal.index).normalize(); st = idx[cal["is_fomc_statement_day"].to_numpy(bool) & (idx >= desde)]
    out = {}
    for d in st:
        s = d.strftime("%Y-%m-%d"); f = int(d.strftime("%Y%m%d"))
        if s in EXCLUIR_NO_PROGRAMADOS or f not in sesiones_desc: continue
        out[f] = 1225 if s in CONFERENCIA_1230 else (1410 if d < pd.Timestamp("2013-01-01") else 1355)
    return out
