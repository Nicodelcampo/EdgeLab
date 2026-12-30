"""Acierto a minutos contra el 52,63 % que pide una binaria que paga 90 %, y moneda fuerte contra débil en Forex. DESC. Uso: medir.py [reglas|vuelta|fuerza]

K68: no aplica — Forex al contado no tiene cambio de contrato; las reglas de futuros traen sus sesiones ya filtradas.
RECORRIDO: no aplica — sólo compara precios medios al cierre de cada minuto."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab import holdout
from edgelab.sdk import senales as Q
from edgelab.sdk.tanda import exigir_subido

ACA = Path(__file__).resolve().parent; RAIZ = ACA.parents[2]; PIDE = 1 / 1.9; PLAZOS = (1, 5, 15, 30, 60)
PARES = dict(EUR=("EURUSD_m1_jforex", 1), GBP=("GBPUSD_m1_jforex", 1), AUD=("AUDUSD_m1_jforex", 1), CHF=("USDCHF_m1_jforex", -1), JPY=("USDJPY_m1", -1))


def cargar(monedas):
    """Logaritmo del precio medio en dólares por moneda y su spread, en una grilla de minutos UTC. Un hueco de más de 5 minutos queda vacío."""
    P, S = {}, {}
    for m in monedas:
        n, s = PARES[m]; d = pd.read_parquet(RAIZ / f"data/dukascopy_m1/{n}.parquet", columns=["time_utc_ns", "bid_close", "ask_close", "bid_vol", "ask_vol"])
        d = d[(d.time_utc_ns < holdout.HOLDOUT_APERTURA_UTC_NS) & (d.bid_vol + d.ask_vol > 0)].drop_duplicates("time_utc_ns"); k = d.time_utc_ns.to_numpy() // 60_000_000_000
        me = (d.bid_close.to_numpy() + d.ask_close.to_numpy()) / 2; P[m] = pd.Series(s * np.log(me), k); S[m] = pd.Series((d.ask_close.to_numpy() - d.bid_close.to_numpy()) / me, k)
    g = np.arange(max(x.index[0] for x in P.values()), min(x.index[-1] for x in P.values()) + 1); f = lambda D: np.column_stack([D[m].reindex(g).ffill(limit=5).to_numpy() for m in monedas])
    t = pd.DatetimeIndex((g * 60 + 60).astype("datetime64[s]")).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)          # hora en que cierra la vela: recién ahí se decide
    ses = t + pd.Timedelta(hours=6); fecha = (ses.year * 10000 + ses.month * 100 + ses.day).to_numpy(); u = np.unique(fecha); si = [x for x in u if not holdout.es_holdout_trade_date(int(x)) and holdout.a5_bloque(int(x)) == "DESC"]
    return f(P), f(S), t, fecha, np.isin(fecha, si)


def corre(P, h):
    """Lo que hace el precio en los próximos `h` minutos."""
    r = np.full(P.shape, np.nan); r[:-h] = P[h:] - P[:-h]; return r


def acierto(gano, dia):
    """Acierto sin empates, parte de empates y t contra lo que pide la binaria, agrupado por día."""
    e = gano == 0; g = pd.DataFrame(dict(a=(gano[~e] > 0) - PIDE, d=dia[~e])).groupby("d").a.agg(["sum", "size"]); n = g["size"].sum(); m = g["sum"].sum() / n if n else np.nan
    return dict(n=int(len(gano)), acierto=round(float(m + PIDE), 4), empates=round(float(e.mean()), 3), t=round(float(m * n / np.sqrt(((g["sum"] - m * g["size"]) ** 2).sum())), 2))


def reglas():
    q = []; W = {}
    for k in json.loads((RAIZ / "docs/estrategias/AUDITORIA.json").read_text(encoding="utf-8")):
        p = RAIZ / f"docs/estrategias/{k}.csv.gz"; d = pd.read_csv(p) if p.exists() else pd.DataFrame()
        if not {"entra_ny", "sale_ny"} <= set(d): continue
        d = d[d.sesion >= 20180101]; X = {h: [] for h in PLAZOS}; dias = {h: [] for h in PLAZOS}
        for sym, g in d.groupby("mercado"):
            M = W.get(sym) or W.setdefault(sym, Q.cargar(sym)); i = np.searchsorted(M.ses, g.sesion); a = pd.to_datetime(g.entra_ny); m = (a.dt.hour * 60 + a.dt.minute).to_numpy(); m = np.where(m >= 1080, m - 1440, m) - Q.M0; s = np.where(g.lado == "COMPRA", 1, -1); ok = (i < len(M.ses)) & (m >= 0) & (m + 60 < M.C.shape[1]); i, m, s = i[ok], m[ok], s[ok]
            for h in PLAZOS: r = s * (M.C[i, m + h - 1] - M.O[i, m]); v = np.isfinite(r); X[h].append(np.sign(r[v])); dias[h].append(M.ses[i[v]])
        f = dict(regla=k, gana=round(float((d.R_bruto > 0).mean()), 3))
        for h in PLAZOS: a = acierto(np.concatenate(X[h]), np.concatenate(dias[h])); f |= {f"a{h}": a["acierto"], f"t{h}": a["t"], "n": a["n"]}
        q.append(f)
    T = pd.DataFrame(q); T.to_csv(ACA / "reglas.csv", index=False); print(T.to_string(index=False)); w = T.n / T.n.sum(); print("todas, pesadas:", {h: round(float((T[f"a{h}"] * w).sum()), 4) for h in PLAZOS})


def vuelta():
    mon = ["EUR", "GBP", "AUD", "CHF"]; P, _, t, dia, si = cargar(mon); hora = t.hour.to_numpy(); anio = dia // 10000; q = []; F = {h: np.where(np.roll(si, -h)[:, None], corre(P, h), np.nan) for h in (1, 5, 15)}
    for w in (1, 5, 15):
        a = np.full(P.shape, np.nan); a[w:] = P[w:] - P[:-w]; normal = pd.DataFrame(np.abs(a)).rolling(1440, min_periods=700).mean().shift(1).to_numpy(); mueve = np.isfinite(a) & (a != 0) & si[:, None]
        for h, fu in F.items():
            for j, m in enumerate(mon):
                b = mueve[:, j] & np.isfinite(fu[:, j]) & (np.arange(len(t)) % h == 0); s = -np.sign(a[:, j]) * np.sign(fu[:, j])
                for grande in (False, True):
                    c = np.flatnonzero(b & (np.abs(a[:, j]) > 2.5 * normal[:, j]) if grande else b); x = pd.DataFrame(dict(h=hora[c], par=anio[c] % 2 == 0, s=s[c]))
                    g = x[x.s != 0].groupby(["h", "par"]).s.agg(lambda v: (v > 0).mean()).unstack(); z = x[x.s != 0].groupby(["h", "par"]).size().unstack(); e = x.groupby("h").s.agg(lambda v: (v == 0).mean())
                    q += [dict(mira=w, plazo=h, moneda=m, grande=grande, hora=u, impar=g[False].get(u), par=g[True].get(u), n_impar=z[False].get(u), n_par=z[True].get(u), empates=e[u]) for u in g.index]
    T = pd.DataFrame(q).dropna(); T.round(4).to_csv(ACA / "vuelta.csv", index=False); R = {}
    for elige, lee in (("impar", "par"), ("par", "impar")):
        lado = np.where(T[elige] >= .5, 1, -1); f = lambda c: np.where(lado > 0, T[c], 1 - T[c]); U = T.assign(e=f(elige), l=f(lee)); U["z"] = (U.e - PIDE) / np.sqrt(.25 / U["n_" + elige]); V = U.nlargest(20, "z"); p = lambda V: round(float((V.l * V["n_" + lee]).sum() / V["n_" + lee].sum()), 4)
        R[f"elige_{elige}"] = dict(superan_al_elegir=int((U.e > PIDE).sum()), de_esas_superan_despues=int(((U.e > PIDE) & (U.l > PIDE)).sum()), veinte_mejores_al_elegir=round(float(V.e.mean()), 4), veinte_mejores_despues=p(V), despues_con_z_mayor_a_4=p(U[U.z > 4]) if (U.z > 4).any() else None, celdas_z4=int((U.z > 4).sum()))
        print(V[["mira", "plazo", "moneda", "grande", "hora", "e", "l", "n_" + lee, "empates"]].head(12).round(4).to_string(index=False))
    T["l"] = (T.par * T.n_par + T.impar * T.n_impar) / (T.n_par + T.n_impar); T["n"] = T.n_par + T.n_impar; w = lambda g: round(float((g.l * g.n).sum() / g.n.sum()), 4)
    R["contra_el_movimiento"] = {f"mira {a}, plazo {b}, {'grandes' if c else 'todos'}": w(g) for (a, b, c), g in T.groupby(["mira", "plazo", "grande"])}; R["a_las_9"] = {f"mira {a}, plazo {b}, {'grandes' if c else 'todos'}": w(g) for (a, b, c), g in T[T.hora == 9].groupby(["mira", "plazo", "grande"])}
    print(json.dumps(R, indent=1)); (ACA / "vuelta.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8")


def fuerza():
    az = np.random.default_rng(12); R = {}
    for nombre, mon in (("cinco", ["EUR", "GBP", "AUD", "CHF"]), ("con_yen", ["EUR", "GBP", "AUD", "CHF", "JPY"])):
        P, S, t, dia, si = cargar(mon); P = np.c_[P, np.where(np.isfinite(P).all(1), 0., np.nan)]; S = np.c_[S, np.zeros(len(S))]; en = np.flatnonzero((t.minute == 0) & si); q = []; D = []; todo = np.flatnonzero(t.minute == 0); hora = t.hour.to_numpy()
        for w in (60, 240, 1440):
            k = todo[todo >= w]; r = P[k] - P[k - w]; r = r - r.mean(1, keepdims=True); ok = np.isfinite(r).all(1); k, r = k[ok], r[ok]; a, b = r.argmax(1), r.argmin(1); dif = r.max(1) - r.min(1); alto = dif > pd.Series(dif).rolling(1440, min_periods=500).quantile(.8).shift(1).to_numpy(); v = np.isin(k, en)
            for h in (5, 15, 60, 240, 1440):
                z = v & (k + h < len(P)); i, x, y = k[z], a[z], b[z]; f = (P[i + h, x] - P[i, x]) - (P[i + h, y] - P[i, y]); c = S[i, x] + S[i, y]; fin = np.isfinite(f) & np.isfinite(c) & si[np.minimum(i + h, len(si) - 1)]
                for g in (False, True):
                    for hh, (d0, d1) in dict(todas=(0, 23), h03_05=(3, 5), h08_11=(8, 11)).items():
                        u = fin & (hora[i] >= d0) & (hora[i] <= d1) & (alto[z] if g else True); d = pd.DataFrame(dict(f=f[u] * 1e4, d=dia[i[u]], y=dia[i[u]] // 10000)); m = d.groupby("d").f.mean(); s = np.sign(f[u]); ac = acierto(s, dia[i[u]]); t_ = m.mean() / m.std() * len(m) ** .5; D.append(m.rename(len(q)))
                        q.append(dict(mira=w, sostiene=h, extremo=g, horas=hh, n=int(u.sum()), acierto=ac["acierto"], empates=ac["empates"], bruto_pb=m.mean(), t=t_, spread_pb=float(c[u].mean() * 1e4), t_pares=(lambda x: x.mean() / x.std() * len(x) ** .5)(m[m.index // 10000 % 2 == 0]), t_impares=(lambda x: x.mean() / x.std() * len(x) ** .5)(m[m.index // 10000 % 2 == 1])))
        T = pd.DataFrame(q); T["neto_mejor_lado_pb"] = T.bruto_pb.abs() - T.spread_pb; X = pd.concat(D, axis=1).to_numpy(); n = np.isfinite(X).sum(0); X = np.nan_to_num(X); sd = np.sqrt((X ** 2).sum(0)); nulo = np.array([np.abs((az.choice([-1., 1.], len(X))[:, None] * X).sum(0) / sd).max() for _ in range(1000)])
        T.round(4).to_csv(ACA / f"fuerza_{nombre}.csv", index=False); R[nombre] = dict(dias=int(n.max()), desde=int(dia[si].min()), techo_azar_t=round(float(np.quantile(nulo, .95)), 2), mejor_t=round(float(T.t.abs().max()), 2), acierto_mayor=float(T.acierto.max()), acierto_menor=float(T.acierto.min()), celdas_que_pagan_el_spread=int((T.neto_mejor_lado_pb > 0).sum()))
        print(nombre); print(T.reindex(T.t.abs().sort_values(ascending=False).index).head(14).round(3).to_string(index=False)); print(T.nlargest(8, "neto_mejor_lado_pb").round(3).to_string(index=False)); print(T[(T.horas == "todas") & ~T.extremo].round(3).to_string(index=False))
    print(json.dumps(R, indent=1)); (ACA / "fuerza.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    exigir_subido(ACA); {"reglas": reglas, "vuelta": vuelta, "fuerza": fuerza}[sys.argv[1]]()
