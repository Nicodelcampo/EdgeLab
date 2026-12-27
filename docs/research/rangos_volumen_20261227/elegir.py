"""Condiciones solas y de a pares sobre la tabla de eventos. Se elige en media historia y se mide en la otra. Uso: elegir.py <eventos.parquet> <CELDAS.csv>."""
# K68: ajusta — la tabla sale de matrices con el salto de contrato quitado.
import sys
import numpy as np, pandas as pd
GR = {"índices": ("ES", "NQ", "YM", "RTY", "EMD"), "metales": ("GC", "SI", "HG"), "energía": ("CL", "NG"), "bonos y divisas": ("ZN", "ZB", "6E", "6B", "6J")}
t = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 20 and x.std() > 0 else np.nan


def condiciones(T):
    C = {}; g = T.groupby(["sym", "rango", "falsa"])
    for c, n in (("vol_rango", "volumen del rango"), ("vol_vela", "volumen de la vela"), ("vela_a_favor", "volumen de la vela hacia la ruptura"), ("ancho", "ancho del rango"), ("picos_stop", "picos hacia el stop"), ("picos_delante", "picos por delante"), ("velas_stop", "historia hacia el stop"), ("hvn", "rango en nodo de volumen")):
        v = T[c] + np.random.default_rng(1).random(len(T)) * 1e-9; r = v.groupby([T.sym, T.rango, T.falsa]).rank(pct=True); C[f"{n}: bajo"] = r <= 1 / 3; C[f"{n}: medio"] = (r > 1 / 3) & (r <= 2 / 3); C[f"{n}: alto"] = r > 2 / 3
    C["absorción detrás"] = (T.abs_detras >= 1) & (T.abs_delante == 0); C["absorción delante"] = (T.abs_delante >= 1) & (T.abs_detras == 0); C["sin absorción"] = (T.abs_delante == 0) & (T.abs_detras == 0)
    C["fakeout: barrió el otro lado"] = T.barrio_otro == 1; C["fakeout: segundo intento"] = T.segundo_intento == 1; C["sin fakeout"] = (T.barrio_otro == 0) & (T.segundo_intento == 0); z = T.vwap_z
    C["hacia el VWAP"] = z < 0; C["se aleja del VWAP"] = z > 0; C["hacia el VWAP, desde 1 a 2 desvíos"] = (z <= -1) & (z > -2); C["hacia el VWAP, desde más de 2"] = z <= -2; C["se aleja, a menos de 1"] = (z > 0) & (z < 1); C["se aleja, de 1 a 2"] = (z >= 1) & (z < 2); C["se aleja, más de 2"] = z >= 2
    for a, b, n in ((-360, 120, "18 a 02"), (120, 480, "02 a 08"), (480, 570, "08 a 09:30"), (570, 660, "09:30 a 11"), (660, 840, "11 a 14"), (840, 1020, "14 a 17")): C[f"hora {n}"] = (T["min"] >= a) & (T["min"] < b)
    return pd.DataFrame({k: v.to_numpy(bool) for k, v in C.items()})


def dia(r, f): x = pd.Series(r).groupby(f).mean(); return x


if __name__ == "__main__":
    pd.set_option("display.width", 240); pd.set_option("display.max_rows", 200); T = pd.read_parquet(sys.argv[1]); C = condiciones(T); N = list(C); A = C.to_numpy(np.float32); G = T.sym.map({s: g for g, l in GR.items() for s in l}).to_numpy(); im = (T.fecha // 10000 % 2 == 1).to_numpy(); f = T.fecha.to_numpy(); print(len(T), "eventos,", T.fecha.nunique(), "días")
    print("\n== Cada condición, todos los rangos y mercados juntos: bruto en ATR contra el costo"); L = []
    for fa, fn in ((0, "ruptura"), (1, "falsa")):
        for k in ["todas"] + N:
            q = (T.falsa == fa).to_numpy() & (C[k].to_numpy() if k != "todas" else True); r = T.b_2h.to_numpy(); w = T.b_largo.to_numpy(); d = dia(r[q], f[q]); e = dia(w[q], f[q]); L.append(dict(tipo=fn, cond=k, n=q.sum(), costo=T.c_2h[q].mean(), b2h=d.mean(), t2h=t(d), blargo=e.mean(), tlargo=t(e), **{g: r[q & (G == g)].mean() for g in GR}))
    L = pd.DataFrame(L); print(L.round(3).to_string(index=False))
    S = []                                                    # elección: cada base x cada condición y par
    for sal in ("2h", "largo"):
        neto = np.nan_to_num((T[f"b_{sal}"] - T[f"c_{sal}"]).to_numpy(np.float64)); va = np.isfinite(T[f"b_{sal}"]).to_numpy()
        for g in GR:
            for ra in [*T.rango.unique(), "todos"]:
                for fa in (0, 1):
                    b = va & (G == g) & (T.falsa == fa).to_numpy() & ((T.rango == ra).to_numpy() if ra != "todos" else True); R = {}
                    for m, z in (("i", b & im), ("p", b & ~im)):
                        X = np.c_[np.ones(z.sum(), np.float32), A[z]].astype(np.float64); r = neto[z][:, None]; n = X.T @ X; s = X.T @ (X * r); s2 = X.T @ (X * r * r)
                        with np.errstate(all="ignore"): mu = s / n; R[m] = (n, mu, mu / np.sqrt(np.maximum(s2 / n - mu * mu, 1e-12) / n))
                    a, c = np.triu_indices(len(N) + 1); nm = ["—"] + N
                    S.append(pd.DataFrame(dict(sal=sal, grupo=g, rango=ra, falsa=fa, c1=a, c2=c, n_i=R["i"][0][a, c], m_i=R["i"][1][a, c], t_i=R["i"][2][a, c], n_p=R["p"][0][a, c], m_p=R["p"][1][a, c], t_p=R["p"][2][a, c])))
    S = pd.concat(S, ignore_index=True); S = S[(S.n_i >= 100) & (S.n_p >= 100)]; print("\nvariantes con 100 o más por mitad:", len(S)); print("neto positivo en las dos mitades:", round(((S.m_i > 0) & (S.m_p > 0)).mean(), 4), "| correlación de t entre mitades:", round(S[["t_i", "t_p"]].corr().iloc[0, 1], 3))
    def usa(r):
        q = (G == r.grupo) & (T.falsa == r.falsa).to_numpy() & ((T.rango == r.rango).to_numpy() if r.rango != "todos" else True)
        for c in (r.c1, r.c2): q = q & (C.iloc[:, c - 1].to_numpy() if c else True)
        return q & np.isfinite(T[f"b_{r.sal}"]).to_numpy()
    for K in (10, 30, 100):
        P = []; Pt = []
        for de, a, m in (("i", ~im, "p"), ("p", im, "i")):
            for r in S.nlargest(K, f"t_{de}").itertuples(): q = usa(r) & a; P.append(pd.DataFrame(dict(f=f[q], r=(T[f"b_{r.sal}"] - T[f"c_{r.sal}"]).to_numpy()[q], b=T[f"b_{r.sal}"].to_numpy()[q]))); Pt.append(getattr(r, f"m_{de}"))
        P = pd.concat(P); d = P.groupby("f")[["r", "b"]].mean(); print(f"las {K} mejores de una mitad: donde se eligieron {np.mean(Pt):+.3f}; en la otra mitad neto {d.r.mean():+.3f} (t {t(d.r):.1f}, {len(d)} días), bruto {d.b.mean():+.3f} (t {t(d.b):.1f})")
    S["min_t"] = S[["t_i", "t_p"]].min(axis=1); nm = np.array(["—"] + N); S["c1"] = nm[S.c1]; S["c2"] = nm[S.c2]; X = S.nlargest(25, "min_t"); print("\n== mejores por el peor t de las dos mitades (mirado en las dos: sólo descripción)"); print(X.round(3).to_string(index=False)); S.nlargest(2000, "min_t").round(4).to_csv(sys.argv[2], index=False)
