from base import *
from vol import vix
P = Panel(); B = Libro(P); X = ibs_sesion(P); w, h, bru, cos, _ = B.ops(np.where(X < .1, 1., 0.), "18:30", "15:55", syms=IDX); B.ibs = (bru - cos).sum(1) / np.maximum(h.sum(1), 1)
V, R9 = vix(P); m = lambda n, W, a, b, **k: B.medir(n, np.where(W, 1, 0) if W.dtype == bool else W, a, b, **{**dict(syms=IDX, familia="J3"), **k})
E = (("18:30", "09:25"), ("18:30", "12:00"), ("18:30", "15:55"))
x = {(i, f): P.previo(P.r(i, f)) for i in ("15:25", "15:50", "15:55", "16:00", "16:05", "16:15") for f in ("16:10", "16:30", "16:45", "16:50") if i < f}
for (i, f), y in x.items():
    for u in (.08, .12, .2):
        for a, b in E: m(f"v_{i}-{f}_u{u}_{b}", y < -u, a, b)
C = x["16:00", "16:45"]; M = x["15:50", "16:45"]
for n, y in (("C1600", C), ("M1550", M)):
    for a, b in E:
        z = y < -.12
        m(f"{n}_sinIBS10_{b}", z & ~(X < .1), a, b); m(f"{n}_vix20_{b}", z & (V > 20), a, b); m(f"{n}_vixbajo_{b}", z & (V <= 20), a, b); m(f"{n}_VENTA_{b}", np.where(y > .12, -1, 0), a, b); m(f"{n}_SUBE_compra_{b}", y > .12, a, b)
        m(f"{n}_EMD_{b}", z, a, b, syms=["EMD"]); m(f"{n}_noidx_{b}", z, a, b, syms=[k for k in TODOS if k not in IDX + ["EMD", "NKD"]])
        for st in (.5, 1.0): m(f"{n}_stop{st}_{b}", z, a, b, stop=st)
        k3 = np.nansum((y < -.08)[:, :4], 1) >= 3; m(f"{n}_3de4_{b}", np.repeat(k3[:, None], 16, 1), a, b)
for a, b in E: m(f"CIEGO_compra_siempre_{b}", np.ones(C.shape, bool), a, b)
T = B.cerrar("TANDA3.json", 40)
print(T[T.index.str.contains("C1600|M1550|CIEGO")].to_string())
v = T[T.index.str.startswith("v_")]; v["fin"] = v.index.str.split("_").str[-1]; v["par"] = v.index.str.split("_").str[1]; v["u"] = v.index.str.split("_").str[2]
for k in ("sh", "sh22", "neto", "neto22"): print(k); print(v.pivot_table(index="par", columns=["fin", "u"], values=k, aggfunc="first").to_string())
