from base import *
from vol import vix
P = Panel(); B = Libro(P); X = ibs_sesion(P); w, h, bru, cos, _ = B.ops(np.where(X < .1, 1., 0.), "18:30", "15:55", syms=IDX); B.ibs = (bru - cos).sum(1) / np.maximum(h.sum(1), 1); s = np.sign
V, R9 = vix(P); NI = [k for k in TODOS if k not in IDX + ["EMD", "NKD"]]
u30 = P.previo(P.r("15:25", "15:55")); dia = P.previo(P.r("09:30", "15:25"))
# I. Venta de los últimos 30 minutos: quién paga la liquidez (Nagel: rinde más con VIX alto)
for a, b in (("18:30", "15:55"), ("18:30", "09:25"), ("09:35", "15:55")):
    base = u30 < -.15
    for n, c in (("todo", base), ("vix20", base & (V > 20)), ("vixbajo", base & (V <= 20)), ("sinIBS10", base & ~(X < .1)), ("sinIBS20", base & ~(X < .2)), ("dia_sube", base & (dia > 0)), ("dia_baja", base & (dia < 0)), ("vix20_sinIBS10", base & (V > 20) & ~(X < .1))):
        B.medir(f"I_{n}_{a}-{b}", np.where(c, 1, 0), a, b, syms=IDX, familia="I")
# J. Presión de la subasta de cierre: el salto alrededor de las 16:00 se devuelve
for v0, v1 in (("15:45", "16:00"), ("15:50", "16:05"), ("15:55", "16:10"), ("16:00", "16:15"), ("16:00", "16:45")):
    x = P.previo(P.r(v0, v1))
    for u in (.05, .12):
        for a, b in (("18:30", "09:25"), ("18:30", "15:55"), ("09:35", "15:55")):
            B.medir(f"J_{v0}-{v1}_fade_u{u}_{a}-{b}", np.where(np.abs(x) > u, -s(x), 0), a, b, syms=IDX, familia="J")
            B.medir(f"J_{v0}-{v1}_compra_u{u}_{a}-{b}", np.where(x < -u, 1, 0), a, b, syms=IDX, familia="J")
# K. Relación entre mercados que se aprende: signo del vínculo noche ajena -> día de índices en las n sesiones previas
for hh in ("09:35", "10:00"):
    N = P.rs("18:30", hh); Y = np.nanmean(P.r(hh, "15:55")[:, :4], 1); votos = {}
    for n in (60, 120):
        for k in ("CL", "ZN", "6J", "6E", "GC", "HG", "NKD", "ES"):
            x = N[:, P.syms.index(k)]; z = P.media((x * Y)[:, None] if False else np.where(np.isfinite(x * Y), x * Y, np.nan)[:, None], n)[:, 0]; votos[n, k] = np.where(np.isfinite(z) & np.isfinite(x), s(z) * np.clip(x, -1, 1), 0)
            B.medir(f"K_{k}_{hh}_n{n}", np.repeat(np.where(np.abs(votos[n, k]) > .1, s(votos[n, k]), 0)[:, None], 16, 1), hh, "15:55", syms=IDX, familia="K")
        t = sum(votos[n, k] for k in ("CL", "ZN", "6J", "6E", "GC", "HG", "NKD", "ES"))
        for u in (0, .8): B.medir(f"K_voto_{hh}_n{n}_u{u}", np.repeat(np.where(np.abs(t) > u, s(t), 0)[:, None], 16, 1), hh, "15:55", syms=IDX, familia="K")
# L. Noche con o sin volumen: con volumen es noticia y sigue; sin volumen se devuelve
vn = np.nansum(P.V[bin5("18:30"):bin5("09:25")], 0); vn = np.where(vn > 0, vn, np.nan); rv = np.column_stack([vn[:, j] / pd.Series(vn[:, j]).rolling(20, min_periods=10).median().shift(1).to_numpy() for j in range(16)])
for hh in ("09:35", "10:00"):
    x = P.rs("18:30", hh)
    for g, L in (("idx", IDX), ("no_idx", NI)):
        for u in (.3, .6):
            B.medir(f"L_vol_alto_sigue_{hh}_u{u}_{g}", np.where((rv > 1.3) & (np.abs(x) > u), s(x), 0), hh, "15:55", syms=L, familia="L"); B.medir(f"L_vol_bajo_fade_{hh}_u{u}_{g}", np.where((rv < .9) & (np.abs(x) > u), -s(x), 0), hh, "15:55", syms=L, familia="L")
# O. Vendedores de gamma: con la curva del VIX invertida la tarde sigue; con curva normal se devuelve
for hh in ("12:00", "14:00", "15:00"):
    x = np.where(P.ok, (P.ult(hh) - P.previo(P.px("15:55"))) / P.atr, np.nan)
    for u in (.4, .8):
        for n, c, g in (("inv_sigue", R9 > 1, 1), ("normal_fade", R9 < .9, -1), ("vix25_sigue", V > 25, 1), ("vix15_fade", V < 15, -1)): B.medir(f"O_{n}_{hh}_u{u}", np.where(c & (np.abs(x) > u), g * s(x), 0), hh, "15:55", syms=IDX, familia="O")
B.cerrar("TANDA2.json", 45)
