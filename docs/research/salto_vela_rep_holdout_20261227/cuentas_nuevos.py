"""Las mismas cuentas de `acciones_rentables_20261227`, con los meses nuevos ya leídos. Descriptivo. Uso: cuentas_nuevos.py desc <desc> | cuentas_nuevos.py leida <desc> <rep> <holdout>"""
# K68: no aplica — acciones al contado.
import sys
import numpy as np, pandas as pd
import leer as Y
sys.path.insert(0, str(Y.DIR.parent / "acciones_rentables_20261227"))
import cuentas as C


def operaciones(Gs, ops):
    """Operaciones con salida 15:50 y camino por minuto, para las filas con balance de `ops`."""
    S, W, D = [], [], []; lado = {(f, t): s for f, t, s in zip(ops.fecha, ops.tk, ops.lado)}
    for G in Gs:
        x, p = G["x"], G["p"]; D.append(G["dias"]); s = np.array([lado.get(z, 0) for z in zip(x.dia, x.tk)], float); en = Y.Z.entrada(G, s, np.full(len(x), 5.)); t, _ = Y.M.simular(G, ent=en, fin=380); k = np.flatnonzero(np.isfinite(t.r)); l, sa, pe = t.lado[k].to_numpy(), t.sale[k].to_numpy().astype(int), en[k, 2]; r = t.r[k].to_numpy() / 1e4
        ex = np.where((l > 0)[:, None], p[k, 2], p[k, 1]); cam = l[:, None] * (ex / pe[:, None] - 1); m = np.arange(390)[None]; W.append(np.where(m < 5, 0, np.where(m >= sa[:, None], r[:, None], np.fmax(cam, -9))).astype("f4")); px = x.base[k].to_numpy(); dol = G["v"][k] * (x.dv14[k].to_numpy() / 390)[:, None]
        S.append(pd.DataFrame(dict(dia=x.dia[k].to_numpy(), lado=l, precio=px * pe, r=r, giro=x.costo[k].to_numpy() / 1e4 - .007 / px, acc5=dol[:, :5].sum(1) / px, min_prev=dol[:, 4], atr=x["at"].to_numpy()[k])))
    return pd.concat(S, ignore_index=True), np.vstack(W), np.unique(np.concatenate(D))


if __name__ == "__main__":
    modo, *c = sys.argv[1:]; q = pd.read_csv(Y.DIR / ("OPS_DESC.csv.gz" if modo == "desc" else "OPS_LECTURA.csv.gz")); q = q[q.clase == "EVENTO"]
    Gs = [Y.preparar(Y.Z.K.abrir(c[0], k), c[0]) for k in ("eleccion", "reserva", "tercero")] if modo == "desc" else [Y.preparar(Y.M.cargar(k, None, [f"{a}{m:02d}" for a, m in Y.meses(b)]), c[0]) for k, b in ((c[1], "REP"), (c[2], "HOLDOUT"))]
    o, W, dias = operaciones(Gs, q); dias = dias[dias >= Y.DESDE]; pl = C.CU.planes()["TTP_FLEX_DIA_100K"]; L = []; print(len(q), len(o), len(dias))
    for n, dd in (("todo", dias), ("desde 2020", dias[dias > 20200101])):
        k = np.isin(o.dia, dd); u, w = o[k].reset_index(drop=True), W[k]; P, lo, _, us = C.serie(u, w, dd, pl["saldo"], np.minimum(.2, .3 * pl["pausa"] / u.atr.to_numpy()), .005, .75, 1., True, pl["pausa"]); r = C.CU.resumir(C.CU.correr(P, lo, pl, caminos=4000, dias=504), 252); L.append(dict(caso=f"Trade The Pool 100K, {n}", usd_anio=r["neto12"], cobra12=r["p_retiro12"], entra=round(us, 2)))
        for nb, com, mi in (("Interactive Brokers", .0043, .35), ("Alpaca", .0002, 0.)): P, *_ = C.serie(u, w, dd, 1e4, .25, com, mi); e = np.cumprod(1 + P); L.append(dict(caso=f"10.000 propios, {nb}, {n}", usd_anio=round(P.mean() * 252 * 1e4), sharpe=round(P.mean() / P.std() * 252 ** .5, 2), caida=round(100 * (1 - e / np.maximum.accumulate(e)).max(), 1)))
    L = pd.DataFrame(L); print(L.to_string(index=False)); L.to_csv(Y.DIR / f"CUENTAS_{modo.upper()}.csv", index=False)
