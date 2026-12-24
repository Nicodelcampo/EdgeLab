from base import *
P = Panel(); B = Libro(P); X = ibs_sesion(P); w, h, bru, cos, _ = B.ops(np.where(X < .1, 1., 0.), "18:30", "15:55", syms=IDX); B.ibs = (bru - cos).sum(1) / np.maximum(h.sum(1), 1)
B.medir("REF_IBS10_1830_1555", np.where(X < .1, 1., 0.), "18:30", "15:55", syms=IDX, familia="ref"); s = np.sign
G = {"idx": IDX, "todos": TODOS, "no_idx": [k for k in TODOS if k not in IDX + ["EMD", "NKD"]]}
dia, noche, cierre1h, cierre30 = P.r("09:30", "15:55"), P.r("18:30", "09:30"), P.r("14:55", "15:55"), P.r("15:25", "15:55")
# A. Inventario del cierre: el flujo de la última hora se revierte de noche (Boyarchenko y otros)
for ns, x in (("ult1h", cierre1h), ("ult30", cierre30)):
    y = P.previo(x)
    for u in (0, .15, .3):
        for a, b in (("18:30", "09:25"), ("01:30", "04:00"), ("18:30", "15:55")):
            for g in ("idx", "no_idx"): B.medir(f"A_{ns}_fade_u{u}_{a}-{b}_{g}", np.where(np.abs(y) > u, -s(y), 0), a, b, syms=G[g], familia="A")
            B.medir(f"A_{ns}_solocompra_u{u}_{a}-{b}_idx", np.where(y < -u, 1, 0), a, b, syms=IDX, familia="A")
# B. Clientela por tramo: el tramo propio persiste (tug of war)
for nt, x, a, b in (("dia", dia, "09:35", "15:55"), ("noche", noche, "18:30", "09:25"), ("tarde", P.r("12:00", "15:55"), "12:00", "15:55"), ("maniana", P.r("09:30", "12:00"), "09:35", "12:00")):
    for v in (10, 20, 60):
        z = P.media(x, v)
        for u in (0, 1):
            for g in ("idx", "todos", "no_idx"): B.medir(f"B_{nt}_mom{v}_u{u}_{g}", np.where(np.abs(z) > u, s(z), 0), a, b, syms=G[g], familia="B")
# C. Reversión noche-día en corte transversal por clase
C = {"idx": IDX, "fx": ["6E", "6B", "6J"], "met": ["GC", "SI", "HG"], "todos": TODOS}
for h in ("09:35", "10:00", "10:30"):
    x = P.rs("18:30", h)
    for g, L in C.items():
        m = np.isin(P.syms, L); y = np.where(m, x, np.nan); z = y - np.nanmean(y, 1, keepdims=True); B.medir(f"C_xs_fade_{h}_{g}", -np.where(np.isfinite(z), z / np.nanmean(np.abs(z), 1, keepdims=True), 0), h, "15:55", syms=L, familia="C")
        B.medir(f"C_ts_fade_{h}_{g}", np.where(np.abs(x) > .5, -s(x), 0), h, "15:55", syms=L, familia="C")
# D. Amplitud y dispersión entre los 4 índices: con unanimidad y poca dispersión manda el factor común
for h in ("10:30", "11:00", "12:00", "14:00"):
    for no, x in (("desde930", P.rs("09:30", h)), ("desdeayer", np.where(P.ok, (P.ult(h) - P.previo(P.px("15:55"))) / P.atr, np.nan))):
        y = x[:, :4]; mu, sd = np.nanmean(y, 1), np.nanstd(y, 1); una = np.abs(np.nansum(s(y), 1)) == np.isfinite(y).sum(1); q = P.pct(np.nan_to_num(sd / (np.abs(mu) + .1))[:, None])[:, 0]
        for nn, c in (("unan_disp_baja", una & (q < .33)), ("disp_alta_fade", q > .67)):
            W = np.zeros(P.ok.shape); W[:, :4] = (np.where(c, s(mu), 0) * (-1 if "fade" in nn else 1))[:, None]; B.medir(f"D_{no}_{nn}_{h}", W, h, "15:55", syms=IDX, familia="D")
# E. Cierre de Europa: lo hecho entre 03:00 y 11:30 se devuelve o sigue
for h in ("11:00", "11:30", "12:00"):
    x = P.rs("03:00", h); eu = P.rs("09:30", h)
    for g, L in {"idx": IDX, "fx": ["6E", "6B"], "met": ["GC", "SI", "HG"]}.items():
        for u in (.3, .7): B.medir(f"E_fade_{h}_u{u}_{g}", np.where(np.abs(x) > u, -s(x), 0), h, "15:55", syms=L, familia="E"); B.medir(f"E_sigue_{h}_u{u}_{g}", np.where(np.abs(x) > u, s(x), 0), h, "15:55", syms=L, familia="E")
# F. Almuerzo: quietud 12:00-13:30 y dirección de la mañana
rg = np.where(P.ok, (np.nanmax(P.H[bin5("12:00"):bin5("13:25")], 0) - np.nanmin(P.L[bin5("12:00"):bin5("13:25")], 0)) / P.atr, np.nan); q = P.pct(rg); mm = P.rs("09:30", "12:00"); al = P.rs("12:00", "13:30")
for nn, c, d in (("quieto_sigue", q < .33, s(mm)), ("quieto_fade", q < .33, -s(mm)), ("movido_sigue_alm", q > .67, s(al)), ("movido_fade_alm", q > .67, -s(al)), ("desacuerdo_vuelve_maniana", s(al) != s(mm), s(mm))):
    for g in ("idx", "no_idx"): B.medir(f"F_{nn}_{g}", np.where(c, d, 0), "13:30", "15:55", syms=G[g], familia="F")
# G. Noche de otros mercados -> día de los índices (bonos, yen, oro, petróleo, Nikkei)
for k in ("ZN", "ZB", "6J", "GC", "CL", "NKD", "HG", "6E"):
    for h in ("09:35", "10:00"):
        x = P.rs("18:30", h)[:, P.syms.index(k)]; es = P.rs("18:30", h)[:, 0]
        for u in (.25,): B.medir(f"G_{k}_{h}_igual", np.repeat(np.where(np.abs(x) > u, s(x), 0)[:, None], 16, 1), h, "15:55", syms=IDX, familia="G"); B.medir(f"G_{k}_{h}_contra", np.repeat(np.where(np.abs(x) > u, -s(x), 0)[:, None], 16, 1), h, "15:55", syms=IDX, familia="G")
# H. Última hora de cada mercado no accionario hacia su propio ajuste (Baltussen y otros)
for k, a, b in (("CL", "13:55", "14:30"), ("NG", "13:55", "14:30"), ("GC", "12:55", "13:30"), ("SI", "12:50", "13:25"), ("HG", "12:25", "13:00"), ("ZN", "14:25", "15:00"), ("ZB", "14:25", "15:00"), ("6E", "14:25", "15:00"), ("6B", "14:25", "15:00"), ("6J", "14:25", "15:00")):
    x = P.rs("08:00", a)
    for u in (.3, .8): B.medir(f"H_ajuste_{k}_u{u}", np.where(np.abs(x) > u, s(x), 0), a, b, syms=[k], familia="H")
T = B.cerrar("TANDA1.json", 45); print(T[T.sh_bruto > .8].sort_values("sh_bruto", ascending=False).head(20).to_string())
