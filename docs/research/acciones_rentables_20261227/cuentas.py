"""«Salto o vela» sin tocar, con las condiciones de cada cuenta. Uso: cuentas.py <tmp>. Sólo DESC; no prueba la ventaja: los meses ya se usaron."""
# K68: no aplica — acciones al contado; los días de división se sacan en `bajar.py`.
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "balances_intradia_20261227"), str(AQ.parents[2])]
import lados as Z
from edgelab.propfirm import cuenta as CU
M = Z.M


def operaciones(tmp, tarde=0):
    """Una fila por operación y su camino minuto a minuto (peor punta), con salida 15:50."""
    c = json.loads((Z.AQ / "CONGELADO.json").read_text()); e = pd.read_parquet(f"{tmp}/f/earn.parquet"); a = pd.to_datetime(e.accepted_et); w = a.dt.hour < 10; hoy = set(zip(e.ticker[w], a[w].dt.strftime("%Y%m%d").astype(int))); S, W, D = [], [], []
    for g in ("eleccion", "reserva", "tercero"):
        G = Z.abrir(tmp, g); x, p = G["x"], G["p"]; D.append(G["dias"]); b = (x.bal == 1).to_numpy(); R = Z.reglas(G); antes = np.array([(t, d) not in hoy for t, d in zip(x.tk, x.dia)]); gr = np.abs(x.salto.to_numpy()) > c["grande"]; T = {}
        for n, r, q in (("salto", "sigue el salto 09:35", b & gr), ("vela", "sigue lo hecho 09:35", b & antes)): s, j = R[r]; T[n] = Z.entrada(G, np.where(q, s, 0), j, tarde)
        s, v = T["salto"], T["vela"]; choca = np.isfinite(s[:, 0]) & np.isfinite(v[:, 0]) & (s[:, 0] != v[:, 0]); en = np.where(np.isfinite(s), s, v); en[choca] = np.nan
        for fin in (380, 390):
            t, _ = M.simular(G, ent=en, fin=fin); k = np.flatnonzero(np.isfinite(t.r))
            if fin == 390: S[-1]["r_cierre"] = t.r.reindex(S[-1].index).to_numpy() / 1e4; continue
            l, sa, pe = t.lado[k].to_numpy(), t.sale[k].to_numpy().astype(int), en[k, 2]; r = t.r[k].to_numpy() / 1e4; ex = np.where((l > 0)[:, None], p[k, 2], p[k, 1]); cam = l[:, None] * (ex / pe[:, None] - 1); m = np.arange(390)[None]; cam = np.where(m < 5 + tarde, 0, np.where(m >= sa[:, None], r[:, None], np.fmax(cam, -9))); W.append(cam.astype("f4"))
            px = x.base[k].to_numpy(); dol = G["v"][k] * (x.dv14[k].to_numpy() / 390)[:, None]; S.append(pd.DataFrame(dict(dia=x.dia[k], tk=x.tk[k], lado=l, precio=px * pe, r=r, giro=(x.costo[k] / 1e4 - .007 / px), acc5=dol[:, :5].sum(1) / px, min_prev=dol[:, 4], atr=x["at"].to_numpy()[k]), index=k))
    return pd.concat(S, ignore_index=True), np.vstack(W), np.unique(np.concatenate(D))


def serie(o, W, dias, saldo, peso, com, minimo, tope=1., ttp=False, pausa=None, f=1.):
    """Resultado y mínimo del día en fracción del saldo. `peso` por operación, `tope` de exposición; com por acción y mínimo por orden. f: parte de la ventaja bruta que queda."""
    n = o.groupby("dia").r.transform("size").to_numpy(); w = np.minimum(peso, tope / n); usd = w * saldo
    if ttp: usd = np.where(o.acc5 >= 2e5, np.minimum(usd, .05 * o.min_prev), 0)
    q = np.floor(usd / o.precio.to_numpy()); usd = q * o.precio.to_numpy(); r = o.r.to_numpy() - (1 - f) * o.r.mean(); cc = np.where(q > 0, 2 * np.maximum(com * q, minimo) + usd * o.giro.to_numpy(), 0); g = usd * r
    if ttp: g = np.where((r > 0) & (r * o.precio.to_numpy() < .10), 0, g)
    i = np.searchsorted(dias, o.dia.to_numpy()); P = np.bincount(i, (g - cc) / saldo, len(dias)); C = np.zeros((len(dias), 390), "f4"); np.add.at(C, i, (W * usd[:, None] - cc[:, None]).astype("f4") / saldo); lo = np.minimum(C.min(1), 0)
    if pausa: k = lo <= -pausa; P = np.where(k, -pausa - .001, P); lo = np.where(k, -pausa - .001, lo)
    return P, lo, float((cc.sum() / usd.sum()) * 1e4), float((q > 0).mean())


if __name__ == "__main__":
    tmp = sys.argv[1]; pd.set_option("display.width", 220); o, W, dias = operaciones(tmp); dias = dias[dias >= 20040901]; nm = len(np.unique(dias // 100)); d = o.groupby("dia").agg(r=("r", "mean"), c=("r_cierre", "mean")); print(len(o), "operaciones;", round(len(o) / nm, 1), "por mes; bruto por día 15:50", round(1e4 * d.r.mean(), 1), "al cierre", round(1e4 * d.c.mean(), 1), "| por operación", round(1e4 * o.r.mean(), 1), round(1e4 * o.r_cierre.mean(), 1)); L = []
    for n, com, mi in (("TTP_FLEX_DIA_100K", .005, .75), ("TTP_FLEX_DIA_25K", .005, .75), ("TRADING_PIT_ACCIONES_50K", .005, .75)):
        pl = CU.planes()[n]
        for peso in (.05, .10, .15, .20, .30):
            z = dict(cuenta=n, peso=peso)
            for f, nf in ((1., "medida"), (.5, "mitad"), (0., "nada")): P, lo, co, us = serie(o, W, dias, pl["saldo"], peso, com, mi, 1., True, pl["pausa"], f); r = CU.resumir(CU.correr(P, lo, pl, caminos=4000, dias=504), 252); z |= {f"neto12_{nf}": r["neto12"], f"p_cobro12_{nf}": r["p_retiro12"]}; z |= dict(costo_pb=round(co, 1), entra=round(us, 2)) if f == 1 else {}
            L.append(z)
    L = pd.DataFrame(L); L.to_csv(AQ / "CUENTAS.csv", index=False); print(L.to_string(index=False)); K = []
    for cap in (5e3, 1e4, 2.5e4, 5e4, 1e5):
        for nb, com, mi in (("IBKR por tramos", .0035 + .0008, .35), ("Alpaca sin comisión", .0002, 0.)):
            for f in (1., .5):
                P, lo, co, us = serie(o, W, dias, cap, .25, com, mi, 1., False, None, f); eq = np.cumprod(1 + P); K.append(dict(capital=int(cap), broker=nb, efecto=f, costo_pb=round(co, 1), entra=round(us, 2), anual=round(100 * P.mean() * 252, 1), desvio=round(100 * P.std() * 252 ** .5, 1), sharpe=round(P.mean() / P.std() * 252 ** .5, 2), peor_dia=round(100 * P.min(), 1), caida=round(100 * (1 - eq / np.maximum.accumulate(eq)).max(), 1), usd_mes=round(P.mean() * 21 * cap)))
    K = pd.DataFrame(K); K.to_csv(AQ / "CAPITAL.csv", index=False); print(K.to_string(index=False))
