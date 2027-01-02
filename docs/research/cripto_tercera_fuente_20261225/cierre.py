"""Después de medir.py: familia entera contra el azar, elección cruzada, vecinos de EMISION y suma con COMBO y RUPTURA.
Uso: python cierre.py <carpeta temporal> <series.pkl>"""
import sys

import numpy as np
import pandas as pd

import medir as M

T = M.Path(sys.argv[1]); C = pd.read_pickle(sys.argv[2])["c"]; C.index = pd.to_datetime(C.index); DD, sh = M.DD, M.sh; v = np.asarray(DD.isin(C.index)); i0 = np.flatnonzero(v)[0]; SER = pd.read_pickle(T / "ser.pkl")
FI = pd.read_csv(M.A / "VARIANTES.csv").set_index("regla"); F = []


def nota(k, x): F.append((k, x)); print(k, x, flush=True)


def corrido(W, X, j):
    Z = W.copy(); Z[i0:] = np.roll(W[i0:], j, 0)
    if Z.shape[1] > 2: s = -np.sign(Z[:, 0]); b = np.where(M.M_G, 1.0, 0.0) / np.maximum(M.M_G.sum(1, keepdims=True), 1); Z = np.column_stack([-.5 * s, .5 * s[:, None] * b])
    return M.cuenta(Z, *X)


def emision(n, u, extra=0, cual=None, modo="LF", st=M.lee("stable").reindex(DD)):
    x = st.sum(axis=1, min_count=1) if cual is None else st[cual]; L = np.log(x.where(x > 0)).to_numpy(); a, b = M.atras(1 + extra), M.atras(n + 1 + extra); g = np.where(b >= 0, L[a] - L[b], np.nan) / n - u; return M.mayores({s: M.modo(g, modo) for s in M.S})


if __name__ == "__main__":
    D = M.alts(); M.M_G = D[1] & np.isfinite(D[2]); TODO = M.corre_todo(); XM = TODO["B EMISION 7d LF"][1]
    # 1. familia: la mejor de las 28 con señal diaria, contra la mejor de las mismas 28 corridas juntas de fecha
    r = np.random.default_rng(11); mx = [max(sh(corrido(W, X, j)[1][v]) for W, X in TODO.values()) for j in r.integers(30, v.sum() - 30, 200)]; real = FI.loc[list(TODO), "sharpe"].max(); nota("familia: mejor real", real); nota("familia: mejor corrida, mediana y p95", np.round(np.quantile(mx, [.5, .95]), 2).tolist()); nota("familia: p", round((1 + sum(m >= real for m in mx)) / 201, 3))
    # 2. elección cruzada
    for a, b in (("pares", "impares"), ("impares", "pares")): k = FI[a].idxmax(); nota(f"elegida en {a}", f"{k}: {FI.loc[k, a]} -> {b} {FI.loc[k, b]}, previo {FI.loc[k, 'previo']}")
    # 3. vecinos de EMISION (después del dato)
    V = []
    for n in (3, 5, 7, 10, 14):
        for u in (0, 2.5e-4, 5e-4, 7.5e-4, 1e-3): V.append(dict(que="vecino", n=n, umbral_pct=u * 100) | dict(zip(("sharpe", "previo"), (round(sh(M.cuenta(emision(n, u), *XM)[1][q]), 2) for q in (v, DD < "2022-01-01")))))
    for q, a in (("un día más tarde", dict(extra=1)), ("tres días más tarde", dict(extra=3)), ("sólo USDT", dict(cual="USDT")), ("sólo USDC", dict(cual="USDC"))): V.append(dict(que=q, n=7, umbral_pct=.05) | dict(zip(("sharpe", "previo"), (round(sh(M.cuenta(emision(7, 5e-4, **a), *XM)[1][z]), 2) for z in (v, DD < "2022-01-01")))))
    for s, c in (("sólo BTC", 0), ("sólo ETH", 1)): W = emision(7, 5e-4); W = 2 * W * (np.arange(2) == c); V.append(dict(que=s, n=7, umbral_pct=.05) | dict(zip(("sharpe", "previo"), (round(sh(M.cuenta(W, *XM)[1][z]), 2) for z in (v, DD < "2022-01-01")))))
    V = pd.DataFrame(V); V.to_csv(M.A / "VECINOS_EMISION.csv", index=False); print(V.pivot_table(index="n", columns="umbral_pct", values="sharpe", aggfunc="first")); print(V.pivot_table(index="n", columns="umbral_pct", values="previo", aggfunc="first")); print(V[V.que != "vecino"].to_string())
    e = pd.DataFrame(dict(n=SER["B EMISION 7d LF"].neto, act=np.abs(TODO["B EMISION 7d LF"][0]).sum(1) > 0)); y = e.groupby(e.index.year).agg(neto_pct=("n", lambda x: round(x.sum() * 100, 1)), dias=("act", "sum"), sharpe=("n", lambda x: round(sh(x), 2))); y["comprar_y_mantener_pct"] = (pd.Series(.5 * M.RET["BTC"] + .5 * M.RET["ETH"], DD).groupby(DD.year).sum() * 100).round(1); y.to_csv(M.A / "EMISION_POR_ANIO.csv"); print(y)
    # 4. suma con COMBO y RUPTURA a igual riesgo
    base = C.C2R1 / C.C2R1.std(); mant = pd.Series(np.nan_to_num(.5 * M.RET["BTC"] + .5 * M.RET["ETH"]), DD); S = []
    ref = pd.DataFrame(dict(COMBO=C.COMBO, RUP=C.RUP)); q = np.random.default_rng(2); n = len(C); BL = ((q.integers(0, n, (2000, n // 10 + 1))[:, :, None] + np.arange(10)) % n).reshape(2000, -1)[:, :n]
    print("base COMBO", round(sh(C.COMBO), 2), "RUP", round(sh(C.RUP), 2), "C2R1", round(sh(C.C2R1), 2))
    for k in SER:
        x = SER[k].neto.reindex(C.index).fillna(0.0)
        if x.std() == 0: continue
        z = x / x.std(); j = lambda w: base + w * z; m = lambda f: f.groupby(f.index.to_period("M")).sum(); y = j(.5).to_numpy(); a, b = base.to_numpy()[BL], y[BL]; dif = (b.mean(1) / b.std(1) - a.mean(1) / a.std(1)); tot = j(.5); mm = m(tot).nlargest(3).index
        S.append(dict(regla=k, sharpe=round(sh(x), 2), corr_COMBO=round(z.corr(C.COMBO), 2), corr_RUP=round(z.corr(C.RUP), 2), corr_BTCETH=round(z.corr(mant.reindex(C.index)), 2), corr_mes_COMBO=round(m(x).corr(m(C.COMBO)), 2), corr_mes_RUP=round(m(x).corr(m(C.RUP)), 2), suma_2_1_1=round(sh(base * 1 + .447 * z), 2), suma_mitad=round(sh(j(.5)), 2), suma_igual=round(sh(j(1)), 2), p_no_mejora=round(float((dif <= 0).mean()), 3),
                      pares=round(sh(tot[tot.index.year % 2 == 0]), 2), impares=round(sh(tot[tot.index.year % 2 == 1]), 2), sin3=round(sh(tot[~tot.index.to_period("M").isin(mm)]), 2)))
    S = pd.DataFrame(S).sort_values("suma_mitad", ascending=False); S.to_csv(M.A / "SUMA.csv", index=False); print(S.head(14).to_string(index=False)); mm = base.groupby(base.index.to_period("M")).sum().nlargest(3).index
    nota("C2R1 solo: pares, impares, sin 3", [round(sh(base[base.index.year % 2 == 0]), 2), round(sh(base[base.index.year % 2 == 1]), 2), round(sh(base[~base.index.to_period("M").isin(mm)]), 2)])
    for k in ("B EMISION 7d LF", "E TENDENCIA 20d LF"):
        W, X = TODO[k]; L = [corrido(W, X, j)[1][v] for j in r.integers(30, v.sum() - 30, 300)]; f = lambda x: sh(base.to_numpy() + .5 * x / x.std()); real = f(SER[k].neto.reindex(C.index).fillna(0).to_numpy()); z = [f(x) for x in L]; nota(f"suma con {k}: real, media y p95 de la misma corrida de fecha, p", [round(real, 2), round(np.mean(z), 2), round(np.quantile(z, .95), 2), round((1 + sum(a >= real for a in z)) / 301, 3)])
        x = SER[k].neto.reindex(C.index).fillna(0); b = mant.reindex(C.index); be = x.cov(b) / b.var(); nota(f"{k}: parte de estar comprado (beta) y Sharpe del resto", [round(be, 2), round(sh(x - be * b), 2)])
    B, E = SER["B EMISION 7d LF"].neto[v], SER["E TENDENCIA 20d LF"].neto[v]; nota("correlación EMISION con TENDENCIA 20d", round(B.corr(E), 2))
    pd.DataFrame(F, columns=["que", "valor"]).to_csv(M.A / "CIERRE.csv", index=False)
    o = SER["B EMISION 7d LF"]; o = o[v].copy(); o.index.name = "fecha"; o.round(7).to_csv(M.A / "SERIE_EMISION_7D_DESC.csv")
