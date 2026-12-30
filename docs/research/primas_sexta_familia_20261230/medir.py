"""Las cinco familias de primas por dentro, tres arreglos de construcción y cuatro candidatas a sexta (plan en IDEAS.md).

K68: los futuros vienen de `fabrica_primas_prop.cargar_cme_d1_limpio`, con el empalme ajustado por razón. Sólo se miden días DESC; los demás bloques entran como pasado de los indicadores."""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; AQUI = Path(__file__).parent; sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import primas_holdout_a6 as P  # noqa: E402
from edgelab import fabrica_frecuente_prop_v4 as F4  # noqa: E402
from edgelab import fabrica_primas_prop as F1  # noqa: E402
from edgelab import fabrica_primas_prop_v2 as F2  # noqa: E402
from edgelab.sdk import cot  # noqa: E402
from edgelab.sdk.aporte import sharpe, suma_a_canasta  # noqa: E402
from edgelab.sdk.flujos_publicos import indice_put, tasas_cortas  # noqa: E402
from edgelab.sdk.tanda import exigir_subido  # noqa: E402

FAM = dict(CALENDARIO="FAM_CALENDARIO_FLUJOS", ESTACION="FAM_ESTAC_METALES_ENERGIA", CREDITO="FAM_CREDITO_FTQ_ROTACION", DUAL="FAM_GLOBAL_DUAL_MOM", BONOS_METALES="FAM_BONOS_METALES_MOM_ACTIVO")
FONDOS = ("SLV", "USO", "TIP", "FXA", "FXB", "FXE", "FXY", "UUP"); METALES_ENERGIA = ("GC", "SI", "HG", "CL", "NG"); SORTEOS = 400


@lru_cache(maxsize=None)
def es_desc(dia: pd.Timestamp) -> bool: return P.bloques(pd.DatetimeIndex([dia]))[0] == "DESC"


def solo_desc(x: pd.Series) -> pd.Series:
    x = x[x.index >= "2006-07-01"]; return x[[es_desc(d) for d in x.index]]


def por_mes(x: pd.Series) -> pd.Series:
    """Meses DESC; vacío hasta que la serie arranca."""
    x = solo_desc(x); m = x.groupby(x.index.to_period("M")).sum(min_count=1); v = m.fillna(0).ne(0).to_numpy(); return m.where(np.arange(len(m)) >= v.argmax()) if v.any() else m * np.nan


def diaria(R: pd.DataFrame, W: pd.DataFrame, costo: float | pd.DataFrame, mult: float = 1.) -> pd.Series: return F1.aplicar_posiciones_y_costos_d1(R, W, costo, mult)


def calendario_por_partes(cme: dict, y: dict, cboe: pd.DataFrame) -> pd.DataFrame:
    """Los tres flujos de la familia calendario por separado, con la misma cuenta que `generar_familia_calendario`."""
    guardadas: list[pd.Series] = []; original = F1.aplicar_posiciones_y_costos_d1
    def anota(*a, **k): r = original(*a, **k); guardadas.append(r); return r
    F1.aplicar_posiciones_y_costos_d1 = anota
    try: total = F1.generar_familia_calendario(cme, y, cboe)["net_1x"]
    finally: F1.aplicar_posiciones_y_costos_d1 = original
    T = pd.DataFrame(dict(fin_de_mes=guardadas[0], feriado=guardadas[2], fin_de_trimestre=guardadas[4])); assert np.allclose(ensamble(T), total, atol=1e-12); return T


def ensamble(T: pd.DataFrame) -> pd.Series:
    v = T.rolling(126, min_periods=30).std().shift(1).clip(lower=1e-5); w = (1 / v).div((1 / v).sum(axis=1).replace(0, np.nan), axis=0).fillna(1 / T.shape[1]); return (T * w).sum(axis=1)


def escalonada(fn, bars: dict, cboe: pd.DataFrame, cada: int) -> pd.DataFrame:
    """La misma familia arrancando en cada día posible del ciclo de rebalanceo."""
    return pd.DataFrame({k: fn({s: d.iloc[k:] for s, d in bars.items()}, cboe)["net_1x"] for k in range(cada)})


def sin_dbc(y: dict, cboe: pd.DataFrame) -> pd.Series:
    """La familia de bonos y metales como quedó del 7 al 30 de diciembre, sin DBC (K77). Sólo para medir cuánto movió."""
    completa = F4.BONOS_METALES_ETFS; F4.BONOS_METALES_ETFS = tuple(k for k in completa if k != "DBC")
    try: return F4.generar_bonos_metales_mom_activo(y, cboe)["net_1x"]
    finally: F4.BONOS_METALES_ETFS = completa


# --- candidatas: cada una devuelve pesos decididos al cierre del día (se aplican al día siguiente)
def fin_de_mes(idx: pd.DatetimeIndex) -> np.ndarray:
    """Última rueda de cada mes; el último mes de la tabla no cuenta porque todavía puede no haber terminado."""
    m = idx.year * 12 + idx.month; return np.r_[m[1:] != m[:-1], False]


def pesos_carry(idx: pd.DatetimeIndex, tasas: pd.DataFrame, rng: np.random.Generator | None = None) -> pd.DataFrame:
    T = tasas.reindex(idx, method="ffill"); W = np.full((len(idx), T.shape[1]), np.nan); T = T.to_numpy(); n = T.shape[1]
    for i in np.flatnonzero(fin_de_mes(idx)):
        o = np.argsort(T[i], kind="stable") if rng is None else rng.permutation(n); w = np.zeros(n); w[o[-3:]], w[o[:3]] = 1 / 3, -1 / 3; W[i] = w
    return pd.DataFrame(W, idx, tasas.columns).ffill().fillna(0.)


def pesos_retroceso(C: pd.DataFrame, caja: pd.Series, rf: pd.Series, sin_retroceso: bool = False, corrido: int = 0) -> pd.DataFrame:
    R = C.pct_change(fill_method=None).clip(-.2, .2).sub(rf, axis=0); v = R.rolling(20, min_periods=10).std().clip(lower=1e-4); tendencia = (C / C.shift(126) - 1).sub(caja / caja.shift(126) - 1, axis=0) > 0
    cae = R.rolling(5, min_periods=5).sum() / (v.shift(5) * 5 ** .5) < -1
    if corrido: cae = pd.DataFrame(np.roll(cae.to_numpy(), corrido, 0), C.index, C.columns)
    activa = tendencia if sin_retroceso else (cae & tendencia).astype(float).rolling(10, min_periods=1).max() > 0
    return ((.0025 / v.clip(lower=.001)).clip(upper=1) / C.shape[1]).where(activa, 0.).fillna(0.)


def pesos_productores(idx: pd.DatetimeIndex, N: pd.DataFrame, V: pd.DataFrame, rng: np.random.Generator | None = None) -> pd.DataFrame:
    """`N`: posición neta de productores ya pública. Compra las 2 más vendidas y vende las 2 menos vendidas."""
    H = N.rolling(52, min_periods=40).mean().reindex(idx, method="ffill"); semana = np.r_[np.diff(idx.isocalendar().week.to_numpy()) != 0, False]; W = np.full(H.shape, np.nan); h_, v_ = H.to_numpy(), V.to_numpy()
    for i in np.flatnonzero(semana):
        h, v = h_[i], v_[i]
        if not (np.isfinite(h).all() and np.isfinite(v).all()): continue
        o = np.argsort(h) if rng is None else rng.permutation(len(h)); w = np.zeros(len(h)); w[o[:2]] = 1 / v[o[:2]]; w[o[-2:]] = -1 / v[o[-2:]]; W[i] = w / np.abs(w).sum()
    return pd.DataFrame(W, idx, H.columns).ffill().fillna(0.)


def mira_el_futuro(hacer, *tablas: pd.DataFrame | pd.Series) -> bool:
    """Corta las tablas en varios días y vuelve a decidir: el último peso tiene que ser el mismo que con toda la historia."""
    entero = hacer(*tablas); idx = entero.index
    for f in (.35, .6, .85):
        d = idx[int(len(idx) * f)]; corto = hacer(*[t[t.index <= d] for t in tablas]); a, b = entero.loc[:d].iloc[:-1], corto.iloc[:-1]
        if not np.allclose(a, b, atol=1e-12): return True
    return False


def main() -> None:
    exigir_subido(AQUI); cboe = pd.read_parquet(ROOT / "data/m1nt8/cboe_volatility_daily.parquet"); cboe = cboe[pd.to_datetime(cboe.index).tz_localize(None) < "2026-10-01"]
    cme = F1.cargar_cme_d1_limpio(("GC", "SI", "HG", "CL", "NG", "ZB", "ZN", "6E", "6B", *F1.CME_EQ)); y1, y2, y4 = F1.cargar_primas_yahoo_limpio(), F2._cargar_yahoo_v2(), F4._cargar_yahoo_v4(fecha_fin=20260930); cme2 = {k: cme[k] for k in ("GC", "SI", "CL")}
    hacer = dict(CALENDARIO=lambda: F1.generar_familia_calendario(cme, y1, cboe), ESTACION=lambda: F2.generar_estacionalidad_commodities(cme2, y2, cboe), CREDITO=lambda: F2.generar_credito_ftq(y2, cboe), DUAL=lambda: F2.generar_global_dual_mom(y2, cboe), BONOS_METALES=lambda: F4.generar_bonos_metales_mom_activo(y4, cboe))
    X = {k: f() for k, f in hacer.items()}; F = pd.DataFrame({k: por_mes(v["net_1x"]) for k, v in X.items()}); G = pd.DataFrame({k: por_mes(2 * v["net_1x"] - v["net_2x"]) for k, v in X.items()}); c = F.mean(axis=1); O: dict = {}
    # comprobación contra la serie publicada
    O["contra_publicada"] = {}
    for t in ("fabrica_primas_prop", "fabrica_primas_prop_v2", "fabrica_frecuente_prop_v4"):
        pub = pd.read_csv(ROOT / f"docs/research/{t}_20261206/SERIES_DESC_REP.csv.gz", index_col=0, parse_dates=True); O["contra_publicada"] |= {k: round(float(solo_desc(pub[k].dropna()).corr(solo_desc(X[n]["net_1x"]))), 4) for n, k in FAM.items() if k in pub}
    if len(O["contra_publicada"]) < 5 or min(O["contra_publicada"].values()) < .99: raise RuntimeError(f"una familia no es la publicada: {O['contra_publicada']}")
    roto = F.assign(BONOS_METALES=por_mes(sin_dbc(y4, cboe))); O["cinco_fondos_en_vez_de_seis"] = dict(familia_bien=round(sharpe(F.BONOS_METALES.dropna()), 2), familia_rota=round(sharpe(roto.BONOS_METALES.dropna()), 2), canasta_bien=round(sharpe(c), 3), canasta_rota=round(sharpe(roto.mean(axis=1)), 3), parecido_mensual=round(float(c.corr(roto.mean(axis=1))), 4))
    # 1. revisión
    tercio = lambda s: [round(sharpe(q), 2) for q in np.array_split(s.dropna(), 3)]; cov = F.cov()
    O["revision"] = {k: dict(meses=int(F[k].notna().sum()), bruto_anual=round(G[k].mean() * 1200, 2), costo_anual=round((G[k] - F[k]).mean() * 1200, 2), sharpe=round(sharpe(F[k].dropna()), 2), tercios=tercio(F[k]), parte_del_riesgo=round(float(cov[k].sum() / cov.to_numpy().sum()), 2), canasta_sin_ella=round(sharpe(F.drop(columns=k).mean(axis=1)), 2)) for k in F}
    O["canasta"] = dict(meses=len(c), sharpe=round(sharpe(c), 2), tercios=tercio(c), anual=round(c.mean() * 1200, 2), vol=round(c.std() * 12 ** .5 * 100, 2), sin_3_mejores=round(sharpe(c.sort_values()[:-3]), 2), desde_2022=round(sharpe(c["2022-01":]), 2)); O["correlaciones"] = F.corr().round(2).to_dict()
    partes = calendario_por_partes(cme, y1, cboe); O["calendario_por_partes"] = {k: dict(sharpe=round(sharpe(por_mes(partes[k]).dropna()), 2), tercios=tercio(por_mes(partes[k]))) for k in partes}
    # 2. arreglos
    A = {}; e = {"DUAL": escalonada(F2.generar_global_dual_mom, y2, cboe, 21), "CREDITO": escalonada(F2.generar_credito_ftq, y2, cboe, 5), "BONOS_METALES": escalonada(F4.generar_bonos_metales_mom_activo, y4, cboe, 3)}
    A["CALENDARIO_SIN_REPETIR"] = F.assign(CALENDARIO=por_mes(ensamble(partes[["fin_de_mes", "feriado"]]))); A["ESTACION_UN_SOLO_ORO"] = F.assign(ESTACION=por_mes(F2.generar_estacionalidad_commodities({k: cme[k] for k in ("SI", "CL")}, y2, cboe)["net_1x"])); A["REBALANCEO_ESCALONADO"] = F.assign(**{k: por_mes(v.iloc[25:].mean(axis=1)) for k, v in e.items()})
    A["LOS_TRES"] = A["REBALANCEO_ESCALONADO"].assign(CALENDARIO=A["CALENDARIO_SIN_REPETIR"].CALENDARIO, ESTACION=A["ESTACION_UN_SOLO_ORO"].ESTACION); rng = np.random.default_rng(5); i = rng.integers(0, len(c), (4000, len(c))); s = lambda z: z.mean(1) / z.std(1, ddof=1)
    O["arreglos"] = {k: dict(sharpe=round(sharpe(a.mean(axis=1)), 2), tercios=tercio(a.mean(axis=1)), diferencia=round(sharpe(a.mean(axis=1)) - sharpe(c), 2), p_no_mejora=round(float((s(a.mean(axis=1).to_numpy()[i]) <= s(c.to_numpy()[i])).mean()), 3)) for k, a in A.items()}
    O["suerte_del_dia"] = {k: dict(publicada=round(sharpe(por_mes(v[0]).dropna()), 2), minimo=round(min(q := [sharpe(por_mes(v[j]).dropna()) for j in v]), 2), mediana=round(float(np.median(q)), 2), maximo=round(max(q), 2), escalonada=round(sharpe(por_mes(v.iloc[25:].mean(axis=1)).dropna()), 2)) for k, v in e.items()}
    # 3. candidatas
    spy = y2["SPY"]["c"]; rf = F2._rf_diaria(cboe, spy.index); bolsa = por_mes(spy.pct_change() - rf); C: dict[str, pd.Series] = {}; pc: dict[str, float] = {}; extra: dict[str, dict] = {}; fut: dict[str, bool] = {}
    def contra(nombre: str, x: pd.Series, control) -> None: C[nombre] = x; q = [sharpe(por_mes(control(k)).dropna()) for k in range(SORTEOS)]; pc[nombre] = (1 + sum(v >= sharpe(por_mes(x).dropna()) for v in q)) / (1 + SORTEOS); extra[nombre] = dict(control_mediana=round(float(np.median(q)), 2))
    fx = F1.cargar_primas_yahoo_limpio(); T = tasas_cortas(); M = pd.DataFrame({m: fx[f"{m}USD"]["c"] for m in T if m != "USD"}).dropna(); M["USD"] = 1.; M = M[T.columns]; dias = pd.Series(M.index, M.index).diff().dt.days.fillna(1).to_numpy()
    interes = T.reindex(M.index, method="ffill").shift(1); RD = M.pct_change().clip(-.15, .15) + interes.sub(interes.USD, axis=0).mul(dias / 36500, axis=0); w = pesos_carry(M.index, T); cfx = F1.FRIC_FX_BPS / 1e4
    g = np.random.default_rng(11); contra("CARRY_DIVISAS", diaria(RD, w, cfx), lambda k: diaria(RD, pesos_carry(M.index, T, g), cfx)); extra["CARRY_DIVISAS"]["sin_la_tasa"] = round(sharpe(por_mes(diaria(M.pct_change().clip(-.15, .15), w, cfx)).dropna()), 2); fut["CARRY_DIVISAS"] = mira_el_futuro(lambda m, t: pesos_carry(m.index, t), M, T)
    put = indice_put(); rput = (put.pct_change() - F2._rf_diaria(cboe, put.index)); C["SEGURO_DE_BOLSA"] = rput - .001 * 12 / 252; Zp = pd.concat([por_mes(C["SEGURO_DE_BOLSA"]).rename("p"), bolsa.rename("b")], axis=1).dropna(); Zm = np.c_[np.ones(len(Zp)), Zp.b]; b = np.linalg.lstsq(Zm, Zp.p, rcond=None)[0]; res = (Zp.p - Zm @ b).to_numpy(); j = g.integers(0, len(Zp), (4000, len(Zp)))
    pc["SEGURO_DE_BOLSA"] = float(((res + b[0])[j].mean(1) <= 0).mean()); extra["SEGURO_DE_BOLSA"] = dict(sensibilidad=round(float(b[1]), 2), exceso_anual_sobre_bolsa=round(float(b[0]) * 1200, 2), tercios_del_exceso=[round(float(q.mean() * 1200), 2) for q in np.array_split(res + b[0], 3)]); fut["SEGURO_DE_BOLSA"] = False
    E = pd.DataFrame({k: pd.read_parquet(ROOT / f"data/macro_risk_premia/{k}.parquet").val for k in FONDOS}); E = E[E.index < "2026-10-01"]; shy = y4["SHY"]["c"]; E = E.reindex(E.index.intersection(shy.index)); shy = shy.reindex(E.index); re = F2._rf_diaria(cboe, E.index); RE = E.pct_change(fill_method=None).clip(-.2, .2).sub(re, axis=0); ce = F1.FRIC_ETF_BPS / 1e4
    vuelta = g.integers(60, len(E) - 60, SORTEOS); contra("RETROCESO_EN_TENDENCIA", diaria(RE, pesos_retroceso(E, shy, re), ce), lambda k: diaria(RE, pesos_retroceso(E, shy, re, corrido=int(vuelta[k])), ce)); extra["RETROCESO_EN_TENDENCIA"] |= dict(siempre_en_tendencia=round(sharpe(por_mes(diaria(RE, pesos_retroceso(E, shy, re, True), ce)).dropna()), 2), por_fondo={k: round(sharpe(por_mes(diaria(RE, pesos_retroceso(E, shy, re), ce) * 0 + diaria(RE[[k]], pesos_retroceso(E, shy, re)[[k]], ce)).dropna()), 2) for k in E}); fut["RETROCESO_EN_TENDENCIA"] = mira_el_futuro(pesos_retroceso, E, shy, re)
    K = pd.DataFrame({k: cme[k]["c"] for k in METALES_ENERGIA}).dropna(); RK = K.pct_change().clip(-.2, .2); V = RK.rolling(63, min_periods=20).std().clip(lower=1e-4); fk = F1._cme_fric_pct_df({k: cme[k] for k in METALES_ENERGIA}, K.index); N = pd.DataFrame({k: cot.publica_desde(cot.neto(k, "institucional")) for k in METALES_ENERGIA}); wk = pesos_productores(K.index, N, V)
    contra("COBERTURA_DE_PRODUCTORES", diaria(RK, wk, fk), lambda k: diaria(RK, pesos_productores(K.index, N, V, g), fk)); extra["COBERTURA_DE_PRODUCTORES"]["peso_medio"] = wk[wk.abs().sum(axis=1) > 0].mean().round(2).to_dict(); fut["COBERTURA_DE_PRODUCTORES"] = mira_el_futuro(lambda k, n, v: pesos_productores(k.index, n, v), K, N, V)
    O["candidatas"] = {k: {**suma_a_canasta(F, por_mes(x), bolsa, pc[k]), "tercios": tercio(por_mes(x)), "mira_el_futuro": fut[k], **extra[k]} for k, x in C.items()}
    (AQUI / "MEDIDAS.json").write_text(json.dumps(O, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8"); print(json.dumps(O, indent=None, ensure_ascii=False, default=float).replace('}, "', '},\n "'))


if __name__ == "__main__": main()
