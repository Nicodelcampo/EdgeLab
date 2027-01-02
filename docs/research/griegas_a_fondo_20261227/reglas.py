"""K68: excluye — sesiones con empalme afuera (`M.empalme`). Reglas de IDEAS.md sobre la cobertura calculada por `exposicion.py`. Uso: reglas.py CARPETA"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent; sys.path.insert(0, str(AQUI.parent / "combinaciones_intradia_20261227"))
from puntaje import INDICES, mercados, rellenar, t_dia
from edgelab import costos, noticias
from edgelab.sdk import en_cuenta as E, senales as S

HORAS = [570, 630, 840, 870, 900, 930, 955, 960]; REJ = np.round(np.arange(-.05, .0501, .001), 4); H = {h: i for i, h in enumerate(HORAS)}


def cadena(D, s, pre="expo"):
    z = np.load(D / f"{pre}_{dict(NQ='QQQ', RTY='IWM').get(s, 'SPY')}.npz"); return dict(fecha=z["fecha"], M=z["M"], otros=z["otros"])


def cadenas(D, pre="expo"): C = {s: cadena(D, s, pre) for s in ("NQ", "ES", "RTY")}; return C | {"YM": C["ES"]}


def en(A, r):
    """Interpola A[día, rejilla] en el movimiento r[día]."""
    x = np.clip((r + .05) / .001, 0, 99.999); x0 = np.nan_to_num(x).astype(int); w = x - x0; n = np.arange(len(r)); return A[n, x0] * (1 - w) + A[n, x0 + 1] * w


def grande(v, q=2 / 3, n=250):
    a = pd.Series(np.abs(v)); return (a > a.rolling(n, min_periods=120).quantile(q).shift(1)).to_numpy()


def sobre(v, q=.5, n=250): a = pd.Series(v); return (a > a.rolling(n, min_periods=120).quantile(q).shift(1)).to_numpy()


def armar(s, M, Z):
    """Tabla por sesión: precios (en rangos medios) y flujos obligados, alineados con la cadena."""
    a = S.ancho_sesion(M); C = rellenar(M.C); u = lambda b: C[:, b - S.M0 - 1]; pc = M.previo(M.ultimo(965)); pos = pd.Series(np.arange(len(Z["fecha"])), index=Z["fecha"]).reindex(M.ses).to_numpy(); ok = np.isfinite(pos) & np.isfinite(pc) & ~M.empalme & np.isfinite(a) & (a > 0); return a, C, u, pc, pos, ok


def flujos(Z, pos, r, corr=0):
    """Compra (+) o venta (−) obligada. Clave (signo, desde, hasta, tramo): 'hoy' = lo que vence en el día."""
    q = np.clip(np.nan_to_num(pos).astype(int) - corr, 0, len(Z["fecha"]) - 1); T = Z["M"]; o = {}
    for t in (840, 900, 930):
        for sg, k in (("A", 0), ("B", 1)):
            hoy = -(en(T[q, k, 0, H[960]], r[t]) - en(T[q, k, 0, H[t]], r[t])); o[sg, t, "hoy"] = hoy; o[sg, t, "todo"] = hoy - (en(T[q, k, 1, H[960]], r[t]) - en(T[q, k, 1, H[t]], r[t]))
    for t in (630, 840, 900, 930): o["gA", t] = en(T[q, 2, 0, H[t]] + T[q, 2, 1, H[t]], r[t]); o["gB0", t] = en(T[q, 3, 0, H[t]], r[t]); o["gT", t] = en(T[q, 3, 0, H[t]] + T[q, 3, 1, H[t]], r[t])
    o["vA"] = T[q, 4, 0, H[570], 50] + T[q, 4, 1, H[570], 50]; o["otros"] = Z["otros"][q]
    for n, x in (("previo", np.zeros(len(q))), ("diez", r.get(600))):          # al cierre de la víspera y con el precio de las 10:00: ninguna condición ve un precio posterior
        if x is not None: h = 0 if n == "previo" else 1; bruta = en(T[q, 3, 0, h] + T[q, 3, 1, h], x); o["gamma", n] = en(T[q, 2, 0, h] + T[q, 2, 1, h], x) / bruta; o["vence", n] = en(T[q, 3, 0, h], x) / bruta; o["vanna", n] = o["vA"] / bruta
    return o


def eventos(ses, nombres, minuto):
    c = noticias.cargar(); t = c.ts_utc.dt.tz_convert("America/New_York"); q = c.evento.isin(nombres) & (t.dt.hour * 60 + t.dt.minute == minuto); return np.isin(ses, (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day)[q])


def reglas(s, M, Z, corr=0):
    a, C, u, pc, pos, ok = armar(s, M, Z); r = {t: u(t) / pc - 1 for t in (630, 840, 900, 930)}; f = flujos(Z, pos, r, corr); ab = M.primera(M.O, 570, 5); mov = lambda x, y: (u(y) - u(x)) / a; R = {}
    ran = (np.nanmax(np.where(np.isfinite(M.H), M.H, -np.inf)[:, 570 - S.M0:900 - S.M0], 1) - np.nanmin(np.where(np.isfinite(M.L), M.L, np.inf)[:, 570 - S.M0:900 - S.M0], 1)) / a; sg = np.sign; quieto = ~sobre(ran)
    c1, c2, c3, c4 = f["A", 900, "todo"], f["A", 840, "todo"], f["B", 900, "hoy"], f["B", 840, "hoy"]
    R["C1"] = (sg(c1), grande(c1), 900, 955); R["C2"] = (sg(c2), grande(c2), 840, 955); R["C3"] = (sg(c3), grande(c3), 900, 955); R["C4"] = (sg(c4), grande(c4), 840, 955); R["C5"] = (sg(c1), grande(c1) & quieto, 900, 955)
    e = pd.read_csv(AQUI.parent / "cadenas_causales_20261227" / "SERIES.csv.gz", parse_dates=["fecha"], index_col=0)[f"tamano_{s}"]; tam = np.nan_to_num(S._de_la_vispera(M, e)); g1 = -f["gA", 930] * r[930] * 100 + tam * r[930] + f["A", 930, "todo"]
    R["G1"] = (sg(g1), grande(g1), 930, 960); R["G2"] = (sg(r[930]), f["gA", 930] < 0, 930, 960); h1 = (u(630) - ab) / a; gb = grande(f["gA", 630])
    R["G3a"] = (sg(h1), (f["gA", 630] < 0) & gb, 630, 955); R["G3b"] = (-sg(h1), (f["gA", 630] > 0) & gb, 630, 955)
    o = f["otros"]; cara = o[:, 3] / o[:, 4]; caro = sobre(cara); d = eventos(M.ses, ["CPI", "NFP_EMPLOYMENT_SITUATION", "PPI"], 510); fed = eventos(M.ses, ["FOMC_DECISION"], 840); v = f["vA"] > 0; uno = np.ones(len(a))
    R["V1"] = (uno, d & v & caro, 525, 955); R["V2"] = (uno, d & v & caro, 585, 955); R["V3"] = (uno, fed & v & (cara > 1), 885, 955); R["V1 dato"] = (uno, d, 525, 955); R["V2 dato"] = (uno, d, 585, 955); R["V3 dato"] = (uno, fed, 885, 955)
    return {k: (np.where(ok & q & M.pedidas() & (l != 0), l * mov(x, y), np.nan), np.where(ok & ~q & M.pedidas() & (l != 0), l * mov(x, y), np.nan)) for k, (l, q, x, y) in R.items()}, a, u, f, ok


def costo(s, M, a, u): c = E.contrato(s); return costos.friccion_rt_puntos(c, "base") / a


def main():
    D = Path(sys.argv[1]); MM = mercados(); L = []; NUL = {}; CO = cadenas(D); g = np.random.default_rng(3); corr = g.integers(25, 400, 60)
    for s, M in MM.items():
        R, a, u, f, ok = reglas(s, M, CO[s]); c = costo(s, M, a, u); print(s, "días con cadena", int((ok & M.pedidas()).sum()), "gamma A<0 a las 15:30", round(float((f["gA", 930] < 0)[ok].mean()), 2), "vanna A>0", round(float((f["vA"] > 0)[ok].mean()), 2))
        for k, (x, y) in R.items(): L.append(pd.DataFrame(dict(regla=k, mercado=s, fecha=M.ses, si=x, no=y, costo=c)))
        for i, z in enumerate(corr):
            Q = reglas(s, M, CO[s], int(z))[0]
            for k, (x, _) in Q.items(): NUL.setdefault((k, i), []).append((np.nansum(x), np.isfinite(x).sum()))
    T = pd.concat(L); T.to_pickle(D / "REGLAS.pkl"); F = []
    for k in T.regla.unique():
        for e, q in (("todo", T.fecha > 0), ("2018+", T.fecha >= 20180101), ("2022+", T.fecha >= 20220101)):
            x = T[(T.regla == k) & q]; y = x.dropna(subset=["si"]); n = x.dropna(subset=["no"]); b = y.si.mean(); az = [sum(p for p, _ in v) / max(sum(m for _, m in v), 1) for (kk, _), v in NUL.items() if kk == k]
            F.append(dict(regla=k, desde=e, ops=len(y), dias_mes=y.fecha.nunique() / max((x.fecha // 100).nunique(), 1), bruto=b, costo=y.costo.mean(), t_bruto=t_dia(y.si, y.fecha), neto=b - y.costo.mean(), t=t_dia(y.si - y.costo, y.fecha), sin_condicion=n.no.mean(), p_otra_fecha=np.mean(np.array(az) >= b) if e == "todo" else np.nan, **{s: y[y.mercado == s].si.mean() for s in INDICES}))
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "REGLAS.csv", index=False); pd.set_option("display.width", 250, "display.max_columns", 30); print(F.round(3).to_string())


if __name__ == "__main__": main()
