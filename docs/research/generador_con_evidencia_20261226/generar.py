"""Generador de reglas con evidencia: piezas, reglas, elección por aporte propio y examen del proceso. Sólo DESC. Uso: generar.py <carpeta con SPY.json, MDY.json, DIA.json, QQQ.json, IWM.json y VIX.json de Yahoo>.
K68: excluye — una operación no se abre si dentro del tope cae un cambio de contrato."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

US4 = ("ES", "NQ", "YM", "RTY"); ETF = ("SPY", "MDY", "DIA", "QQQ", "IWM"); TOPE, ARRIBA = 5, .7
# cada forma de ver la caída: función de la tabla de sesiones y tres valores vecinos
FORMAS = {
    "PISO": (lambda t, x: t.ibs < x, (.2, .3, .4)), "NOCHE_DESHECHA": (lambda t, x: (t.noche > x) & (t.dia < -x), (.2, .3, .4)), "RACHA": (lambda t, x: t.racha >= x, (2, 3, 4)),
    "MINIMO": (lambda t, x: t.c <= t[f"min{x}"], (5, 7, 10)), "GOLPE": (lambda t, x: t.ret < -x, (.75, 1.0, 1.25)), "AMPLIO": (lambda t, x: (t.rango > x) & (t.ibs < .5), (1.0, 1.2, 1.4)),
    "HUECO": (lambda t, x: (t.noche < -x) & (t.dia < 0), (.2, .3, .4)), "GIRO": (lambda t, x: (t.h > t.ph) & (t.ret < -x), (.1, .25, .4)), "REZAGO": (lambda t, x: (t.rel < -x) & (t.ret < 0), (.2, .3, .4)),
    "CAIDA5": (lambda t, x: t.ret5 < -x, (1.0, 1.5, 2.0)), "VOLUMEN": (lambda t, x: (t.vol > x) & (t.ret < -.25), (1.1, 1.25, 1.4)), "ESTIRADO": (lambda t, x: t.d20 < -x, (1.0, 1.5, 2.0))}
CONTEXTOS = {"": lambda t: t.c.notna(), "MIEDO": lambda t: t.vix >= 1, "TENDENCIA": lambda t: t.d200 > 0}


def _rasgos(t):
    """Todo con datos hasta el cierre de la sesión; `u` es de sesiones anteriores."""
    t["ret"] = (t.c - t.pc) / t.u; t["noche"] = (t.o - t.pc) / t.u; t["dia"] = (t.c - t.o) / t.u; t["ibs"] = (t.c - t.l) / (t.h - t.l).where(t.h > t.l); t["rango"] = (t.h - t.l) / t.u; t["ph"] = t.h.shift(1) + t.salto
    b = t.ret < 0; t["racha"] = b.groupby((~b).cumsum()).cumsum(); a = t.aj
    for n in (5, 7, 10): t[f"min{n}"] = np.where(a <= a.rolling(n).min(), t.c, -np.inf)
    t["ret5"] = (a - a.shift(5)) / t.u; t["d20"] = (a - a.rolling(20).mean()) / t.u; t["d200"] = (a - a.rolling(200, min_periods=150).mean()) / t.u; t["vol"] = t.v / t.v.rolling(20, min_periods=10).mean().shift(1); return t


def futuro(sym):
    M = S.cargar_con_pasado(sym); h, l = M.rango(570, 955); c, o = M.ultimo(955, 570), M.primera(M.O, 570, 5); n = len(M.ses); cs = M.S.c.to_numpy(float); pc = np.r_[np.nan, c[:-1]]
    # precio encadenado sin el salto del cambio de contrato: variación de cierre a cierre dentro del mismo contrato
    malo = M.empalme | ~M.contigua; d = np.where(malo, 0.0, np.nan_to_num(c - pc)); aj = np.nancumsum(d) + np.nanmin(cs) + 1e5
    ent, sal = M.primera(M.O, -355, 3), M.primera(M.O, 955, 3); corta, otro = np.cumsum(malo), np.cumsum(np.r_[False, M.bloque[1:] != M.bloque[:-1]]); fin = np.arange(n) + TOPE; e = np.minimum(fin, n - 1)
    t = pd.DataFrame(dict(o=o, h=h, l=l, c=c, pc=np.where(malo, np.nan, pc), aj=aj, salto=np.where(malo, np.nan, 0.0), u=M.S.atr.to_numpy(float), v=np.nansum(M.V[:, 570 - S.M0:955 - S.M0], 1), ent=np.r_[ent[1:], np.nan], sal=sal,
                          hay=(fin < n) & (corta[e] == corta) & ~M.empalme, cabe=(otro[e] == otro) & (M.bloque == "DESC"), desc=M.bloque == "DESC"), index=M.ses)
    t["vix"] = S._vix_sobre_media(M); k = S.MICRO.get(sym, sym); t["k"] = float(F.costo_puntos(k, "base", *((-355, 955) if k in F._spread_por_hora() or sym in F._spread_por_hora() else ()))); t["x"] = S.ibs_al(M, 955, "dia"); return sym, _rasgos(t)


def leer(p):
    r = json.loads(Path(p).read_text())["chart"]["result"][0]; q = r["indicators"]["quote"][0]; f = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y%m%d").astype(int)
    d = pd.DataFrame({k: q[k] for k in ("open", "high", "low", "close", "volume")}, index=f); d["f"] = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], index=f) / d.close; d = d[~d.index.duplicated()].dropna(subset=["open", "high", "low", "close"]); return d


def etf(carpeta, s):
    d = leer(Path(carpeta) / f"{s}.json"); v = leer(Path(carpeta) / "VIX.json").close; o, h, l, c = (d[k] * d.f for k in ("open", "high", "low", "close")); pc = c.shift(1); u = (np.maximum(h, pc) - np.minimum(l, pc)).rolling(20).mean().shift(1); n = len(d)
    b = np.array([a5_bloque(i) for i in d.index]); otro = np.cumsum(np.r_[False, b[1:] != b[:-1]]); fin = np.arange(n) + TOPE; e = np.minimum(fin, n - 1)
    t = pd.DataFrame(dict(o=o, h=h, l=l, c=c, pc=pc, aj=c, salto=0.0, u=u, v=d.volume.astype(float), ent=np.r_[o.to_numpy()[1:], np.nan], sal=c, hay=fin < n, cabe=(otro[e] == otro) & (b == "DESC"), desc=b == "DESC", vix=(v / v.rolling(10, min_periods=6).mean()).reindex(d.index), k=2e-4 * c), index=d.index); t = _rasgos(t); t["x"] = t.ibs; return t


def preparar(T):
    """Agrega el rezago contra los otros índices y la salida de cada día: se decide una vez, vale para todas las reglas."""
    R = pd.concat({s: t.ret for s, t in T.items()}, axis=1); n = R.notna().sum(axis=1)
    for s, t in T.items():
        t["rel"] = R[s] - (R.sum(axis=1) - R[s].fillna(0)).div((n - 1).where(n > 1)).reindex(t.index); x, p = t.x.to_numpy(), t.sal.to_numpy(); m = len(t); fin = np.full(m, -1)
        for j in range(1, 2 * TOPE + 1): i = np.arange(m - j); ok = (fin[i] < 0) & np.isfinite(p[i + j]) & ((x[i + j] > ARRIBA) | (j >= TOPE)); fin[i[ok]] = i[ok] + j
        t["fin"] = fin; t["ok"] = t.hay & (fin > 0) & np.isfinite(t.ent) & np.isfinite(t.u) & (t.u > 0); q = pd.Series(p).ffill().to_numpy(); e, u, k = t.ent.to_numpy(), t.u.to_numpy(), t.k.to_numpy()
        # resultado de cada operación repartido por día, valuada al cierre: fila = día de señal, columna = sesiones después
        G = np.zeros((m, 2 * TOPE + 1))
        for j in range(1, 2 * TOPE + 1): i = np.arange(m - j); d = i[(fin[i] >= i + j) & t.ok.to_numpy()[i]]; G[d, j] = (q[d + j] - (e[d] if j == 1 else q[d + j - 1])) / u[d] - (k[d] / u[d] if j == 1 else 0)
        t.attrs = {}; T[s] = (t, G)
    return T


def correr(T, act):
    """Una regla sin encimar operaciones. Devuelve lo ganado por día (promedio entre mercados) y las operaciones (día, bruto, costo)."""
    dias, ops = {}, []
    for s, (t, G) in T.items():
        a = np.flatnonzero(act[s] & t.ok.to_numpy()); fin, cabe, ses = t.fin.to_numpy(), t.cabe.to_numpy(), t.index.to_numpy(); r = np.zeros(len(t)); libre = 0; c = (t.k / t.u).to_numpy()
        for d in a:
            if d < libre: continue
            libre = fin[d]
            if not cabe[d]: continue
            n = fin[d] - d; r[d + 1:fin[d] + 1] += G[d, 1:n + 1]; ops.append((ses[d], G[d].sum() + c[d], c[d]))
        dias[s] = pd.Series(r, index=ses).where(t.desc)
    return pd.concat(dias, axis=1).mean(axis=1), np.array(ops).reshape(-1, 3)


def reglas(T, corrida=0):
    """Las 36 reglas: lo ganado por día y sus operaciones. `corrida` mueve todas las señales la misma cantidad de sesiones (fechas falsas)."""
    D, O = {}, {}
    for f, (fn, ps) in FORMAS.items():
        for c, cx in CONTEXTOS.items():
            z = [correr(T, {s: np.roll((fn(t, p) & cx(t)).to_numpy(bool), corrida) for s, (t, _) in T.items()}) for p in ps]; k = f"{f}+{c}" if c else f; D[k] = sum(a for a, _ in z) / 3; O[k] = np.concatenate([b for _, b in z])
    return pd.DataFrame(D).dropna(how="all"), O


def siempre(T): return correr(T, {s: np.ones(len(t), bool) for s, (t, _) in T.items()})
def sh(x): return float(x.mean() / x.std() * 252 ** .5) if x.std() > 0 else 0.0


def elegir(D, O, base, en, maximo=6, parecido=.6):
    """Filtro de costo y de comprar cualquier día; después, de a una, la que más aporta por fuera de lo ya elegido. `en` dice qué fechas se pueden mirar."""
    X = D[en(D.index.to_numpy())]; b = base[en(base[:, 0])]; piso = (b[:, 1] - b[:, 2]).mean(); pasa = []
    for k in D:
        o = O[k][en(O[k][:, 0])]
        if len(o) >= 60 and o[:, 1].mean() > 1.5 * o[:, 2].mean() and (o[:, 1] - o[:, 2]).mean() > piso: pasa.append(k)
    w = 1 / X.std(); Z = X * w; ya = []; C = Z.corr()
    while pasa and len(ya) < maximo:
        cand = [k for k in pasa if k not in ya and all(C.loc[k, j] < parecido for j in ya)]
        if not cand: break
        if ya: A = np.c_[Z[ya].to_numpy(), np.ones(len(Z))]; res = {k: _alfa(Z[k].to_numpy(), A) for k in cand}
        else: res = {k: sh(Z[k]) for k in cand}
        m = max(res, key=res.get)
        if res[m] <= 0: break
        ya.append(m)
    return ya, w, pasa


def _alfa(y, A): b = np.linalg.lstsq(A, y, rcond=None)[0]; r = y - A @ b; return float(b[-1] / r.std() * 252 ** .5)


def canasta(D, ks, w): return (D[ks] * w[ks]).mean(axis=1)


def apuestas(D, ks):
    """Cuántas apuestas independientes equivalen a la canasta de igual riesgo: n / (1 + (n-1) por la correlación media)."""
    if len(ks) < 2: return float(len(ks))
    C = D[ks].corr().to_numpy(); n = len(ks); r = (C.sum() - n) / (n * (n - 1)); return n / (1 + (n - 1) * r)


CORTES = {"pares → impares": (lambda f: f // 10000 % 2 == 0, lambda f: f // 10000 % 2 == 1), "impares → pares": (lambda f: f // 10000 % 2 == 1, lambda f: f // 10000 % 2 == 0),
          "hasta 2016 → 2017+": (lambda f: f < 20170000, lambda f: f >= 20170000), "2017+ → hasta 2016": (lambda f: f >= 20170000, lambda f: f < 20170000)}


def proceso(D, O, base):
    """Sharpe afuera de lo elegido adentro, por corte."""
    r = {}
    for n, (a, b) in CORTES.items(): ks, w, _ = elegir(D, O, base, a); r[n] = sh(canasta(D, ks, w)[b(D.index.to_numpy())]) if ks else 0.0
    return r


def _falsa(k):
    D, O = reglas(TT, k); r = proceso(D, O, BB); return np.mean(list(r.values()))


def main():
    global TT, BB
    C = sys.argv[1]; pd.set_option("display.width", 230, "display.max_rows", 200, "display.max_columns", 30)
    with ProcessPoolExecutor(3) as ex: T = preparar(dict(ex.map(futuro, US4)))
    D, O = reglas(T); mer, base = siempre(T); meses = len(np.unique(D.index // 100)); V = preparar({s: etf(C, s) for s in ETF}); DV, OV = reglas(V); merv, basev = siempre(V)
    tabla = pd.DataFrame([dict(regla=k, ops_mes=len(O[k]) / 3 / meses, neto=(O[k][:, 1] - O[k][:, 2]).mean(), bruto_costo=O[k][:, 1].mean() / O[k][:, 2].mean(), sharpe=sh(D[k]), pares=sh(D[k][D.index // 10000 % 2 == 0]), impares=sh(D[k][D.index // 10000 % 2 == 1]), hasta2016=sh(D[k][D.index < 20170000]), desde2017=sh(D[k][D.index >= 20170000]), viejo_neto=(OV[k][:, 1] - OV[k][:, 2]).mean(), viejo_sharpe=sh(DV[k].dropna()), viejo_ops=len(OV[k]) // 3) for k in D])
    print("comprar cualquier día: neto", round((base[:, 1] - base[:, 2]).mean(), 3), "Sharpe", round(sh(mer.dropna()), 2), "| viejo", round((basev[:, 1] - basev[:, 2]).mean(), 3), round(sh(merv.dropna()), 2)); print(tabla.round(2).sort_values("sharpe", ascending=False).to_string(index=False)); tabla.round(4).to_csv(Path(__file__).parent / "REGLAS.csv", index=False, lineterminator="\n")
    rng = np.random.default_rng(3); filas = []; todo = list(D)
    def compara(n, ks, w, X, m, pasa):
        x = canasta(X, ks, w); tz = 1 / X.std(); az = [sh(canasta(X, list(rng.choice(todo, len(ks), replace=False)), w)) for _ in range(500)]; j = pd.concat([x, m], axis=1).dropna(); al = _alfa(j.iloc[:, 0].to_numpy(), np.c_[j.iloc[:, 1], np.ones(len(j))])
        filas.append(dict(corte=n, elegidas=len(ks), pasan=len(pasa), canasta=sh(x), las_36=sh(canasta(X, todo, w)), las_que_pasan=sh(canasta(X, pasa, w)), primera=sh(X[ks[0]]), azar_mediana=np.median(az), le_gana_al_azar=np.mean(np.array(az) < sh(x)), sin_mercado=al, apuestas=apuestas(X, ks), actuales=sh(canasta(X, ["PISO+MIEDO", "NOCHE_DESHECHA+MIEDO"], w)))); print(n, ks)
    for n, (a, b) in CORTES.items(): ks, w, pasa = elegir(D, O, base, a); compara(n, ks, w, D[b(D.index.to_numpy())], mer, pasa)
    ks, w, pasa = elegir(D, O, base, lambda f: f > 0); wv = 1 / DV.std(); compara("todo DESC → ETF 1993-2005", ks, wv, DV.dropna(), merv, pasa)
    Z = pd.DataFrame(filas); print(Z.round(2).T.to_string()); Z.round(4).to_csv(Path(__file__).parent / "EXAMEN.csv", index=False, lineterminator="\n")
    x = canasta(D, ks, w); print("correlación diaria media de las 36", round((D.corr().to_numpy().sum() - 36) / 36 / 35, 2), "| apuestas en las 36", round(apuestas(D, todo), 1), "| ops por mes de la canasta", round(sum(len(O[k]) / 3 for k in ks) / meses, 1)); print(D[ks].corr().round(2).to_string())
    TT, BB = T, base; real = np.mean(list(proceso(D, O, base).values())); n = min(len(t) for t, _ in T.values())
    with ProcessPoolExecutor(4) as ex: nul = np.array(list(ex.map(_falsa, rng.integers(30, n - 30, 120), chunksize=5)))
    print(f"proceso entero: Sharpe afuera promedio {real:.2f}; con fechas corridas mediana {np.median(nul):.2f}, 95 % {np.quantile(nul, .95):.2f}, p {(1 + (nul >= real).sum()) / (len(nul) + 1):.3f}")


if __name__ == "__main__": main()
