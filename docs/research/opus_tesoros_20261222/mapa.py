from base import *
c = calendario(); n = c[~c.tips & ~c.frn]
G = {"nom_todas": n.a, "2_3_5_7": n[n.plazo <= 7].a, "10": n[n.plazo == 10].a, "20_30": n[n.plazo >= 20].a, "10_20_30": n[n.plazo >= 10].a, "TIPS": c[c.tips].a, "liquida": n.i}
SEG = [("18:30","08:20"),("08:20","10:00"),("08:20","12:55"),("10:00","12:55"),("13:05","15:00"),("13:05","15:55"),("18:30","15:55")]
nv = 0
for sym in ["ZN","ZB","ES","NQ"]:
    M = Mk(sym); noeom = M.fin > 3; print(f"\n{sym} costo/ATR {np.nanmean(M.c/M.u):.3f} 2022+ {np.nanmean((M.c/M.u)[M.ses>20220000]):.3f}   (bruto ATR | t), sin los 3 últimos hábiles")
    R = {s: M.tramo(*s) for s in SEG}; print(f"{'':16s}" + "".join(f"{a}-{b:9s}" for a, b in SEG)); print(f"{'todos':16s}" + "".join("%+.3f %+.1f    " % est(R[s][noeom])[:2] for s in SEG))
    for g, a in G.items():
        for k in (-2, -1, 0, 1, 2):
            e = np.isin(M.ses, list(corre(a, k))) & noeom; q = [est(R[s][e]) for s in SEG]; nv += len(SEG); print(f"{g:10s}{k:+d} {q[-1][2]:4d}" + "".join("%+.3f %+.1f%s   " % (x[0], x[1], "*" if abs(x[1]) > 2 else " ") for x in q))
print("celdas", nv)
