from base import *
c = calendario(); n = c[~c.tips & ~c.frn]; MK = {s: Mk(s) for s in ["ZN","ZB","ES","NQ"]}; nv = 0
f = lambda x: "%+.3f %+.1f%s(%d)" % (x[0], x[1], "*" if abs(x[1]) > 2 else "", x[2])
SEG = [("18:30","08:20"),("08:20","13:00"),("13:00","15:00"),("15:00","15:55"),("18:30","15:55")]
print("A. fin de mes por posición (1 = último hábil), bruto ATR")
for s in ["ZN","ZB","ES","NQ"]:
    M = MK[s]; R = {q: M.tramo(*q) for q in SEG}; mes = M.ses // 100 % 100
    for nom, m in {"todos": mes > 0, "refin(2,5,8,11)": np.isin(mes, [2,5,8,11]), "trim(3,6,9,12)": mes % 3 == 0, "otros": mes % 3 == 1, "2022+": M.ses > 20220000}.items():
        for p in (5,4,3,2,1): print(s, f"{nom:16s} T-{p}", "  ".join(f(est(R[q][m & (M.fin == p)])) for q in SEG)); nv += 5
        for p in (1,2): print(s, f"{nom:16s} D+{p}", "  ".join(f(est(R[q][m & (M.ini == p)])) for q in SEG)); nv += 5
# B. rebalanceo de fin de mes: rendimiento relativo ES-ZN del mes hasta la víspera (15:55), dentro de meses sin cortes
print("\nB. signo de (acciones - bonos) del mes hasta la víspera; ZN/ZB largo si acciones arriba, ES/NQ corto")
A, B = MK["ES"], MK["ZN"]; com, ia, ib = np.intersect1d(A.ses, B.ses, return_indices=True)
def mtd(M):
    p = M.px("15:55"); r = np.r_[np.nan, p[1:] / p[:-1] - 1]; r[~M.contigua | M.empalme] = np.nan; return pd.Series(r, M.ses)
d = pd.DataFrame(dict(a=mtd(A), b=mtd(B))).dropna(how="all"); d["m"] = d.index // 100; g = (d.a.fillna(0) - d.b.fillna(0)).groupby(d.m).cumsum(); sd = g.abs().rolling(250, min_periods=60).mean().shift(1)
for s in ["ZN","ZB","ES","NQ"]:
    M = MK[s]; z = M.ses; v = np.full(len(z), np.nan); gg = g.reindex(z).to_numpy(); ss = sd.reindex(z).to_numpy(); v[1:] = (gg / ss)[:-1]; v[~M.contigua] = np.nan; v[z // 100 != np.r_[0, z[:-1]] // 100] = np.nan
    lado = np.sign(v) * (1 if s[0] == "Z" else -1); R = {q: M.tramo(*q) for q in SEG}
    for nom, m in {"T-5..T-3": (M.fin >= 3) & (M.fin <= 5), "T-2..T-1": M.fin <= 2, "T-1": M.fin == 1, "resto": M.fin > 5}.items():
        for nu, u in {"|z|>0": 0, "|z|>1": 1}.items():
            for la in (1, -1): print(s, f"{nom:9s}{nu} lado{la:+d}", "  ".join(f(est((lado * R[q])[m & (np.abs(v) > u) & (lado == la)])) for q in SEG)); nv += 5
# C. sorpresa de la subasta: reacción 12:55->13:05 y concesión 08:20->12:55, sigue o revierte 13:05->15:00/15:55
print("\nC. reacción a la subasta (lado = signo de ZN) y concesión previa; dólares del tramo siguiente en cada mercado")
for ga, a in {"todas": n.a, "10_20_30": n[n.plazo >= 10].a, "2_3_5_7": n[n.plazo <= 7].a}.items():
    for sf, (x, y) in {"reac 12:55-13:05": ("12:55","13:05"), "reac 12:55-13:15": ("12:55","13:15"), "conces 08:20-12:55": ("08:20","12:55"), "conces 5d": (None, None)}.items():
        Z = MK["ZN"]
        if x: q = pd.Series(Z.tramo(x, y), Z.ses)
        else:
            p = Z.px("12:55"); q = pd.Series(np.r_[[np.nan]*3, p[3:] - p[:-3]] / Z.u, Z.ses); ok = Z.contigua & ~Z.empalme; ok = ok & np.r_[False, ok[:-1]] & np.r_[False, False, ok[:-2]]; q[~ok] = np.nan
        esc = q.abs().rolling(250, min_periods=60).median().shift(1); ent = "13:20" if y == "13:15" else "13:10"
        for ev in ("subasta", "sin"):
            for s in ["ZN","ZB","ES","NQ"]:
                M = MK[s]; w = (q / esc).reindex(M.ses).to_numpy(); e = np.isin(M.ses, a.to_numpy()); e = e if ev == "subasta" else ~np.isin(M.ses, n.a.to_numpy())
                o = [est((np.sign(w) * M.tramo(ent, h))[e & (np.abs(w) > u) & (np.sign(w) == l)]) for h in ("15:00","15:55") for u in (1,) for l in (1,-1)]; nv += len(o)
                print(f"{ga:9s}{sf:19s}{ev:8s}{s}", "sube/baja a 15:00:", f(o[0]), f(o[1]), " a 15:55:", f(o[2]), f(o[3]))
print("celdas", nv)
