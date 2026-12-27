"""La cuenta de 100.000 de Trade The Pool, con hasta 20 % por acción y 0,6 % de riesgo por operación, si algo sale peor. Uso: castigo.py <tmp>. Sólo DESC."""
# K68: no aplica — acciones al contado.
import sys
import numpy as np, pandas as pd
import cuentas as C
pl = C.CU.planes()["TTP_FLEX_DIA_100K"]; o, W, dias = C.operaciones(sys.argv[1]); o1, W1, _ = C.operaciones(sys.argv[1], 1); dias = dias[dias >= 20040901]; L = []; pd.set_option("display.width", 200)


def f(n, o, W, dias, extra=0., ttp=True, tope=True):
    o = o.assign(giro=o.giro + extra / 1e4); y = dict(caso=n, ops_mes=round(len(o) / len(np.unique(dias // 100)), 1))
    for e, k in ((1., "medida"), (.5, "mitad"), (0., "nada")):
        P, lo, _, us = C.serie(o, W, dias, pl["saldo"], np.minimum(.2, .3 * pl["pausa"] / o.atr.to_numpy()) if tope else .2, .005, .75, 1., ttp, pl["pausa"], e); r = C.CU.resumir(C.CU.correr(P, lo, pl, caminos=4000, dias=504), 252); y |= {f"neto12_{k}": r["neto12"], f"cobra12_{k}": r["p_retiro12"], f"una12_{k}": r["p_una12"]}
        if e == 1: y |= dict(entra=round(us, 2), dias_operados=round(float((P != 0).mean()), 2))
    L.append(y)


f("base", o, W, dias); f("sin el tope de riesgo por operación", o, W, dias, tope=False); f("un minuto tarde", o1, W1, dias); f("5 pb peor", o, W, dias, 5); f("10 pb peor", o, W, dias, 10); f("un minuto tarde y 5 pb peor", o1, W1, dias, 5)
for n, q, dd in (("desde 2017", o.dia > 20170101, dias[dias > 20170101]), ("desde 2020", o.dia > 20200101, dias[dias > 20200101]), ("sólo compras", o.lado > 0, dias), ("sólo ventas", o.lado < 0, dias)): f(n, o[q.to_numpy()], W[q.to_numpy()], dd)
f("sin los filtros de volumen", o, W, dias, 0, False); L = pd.DataFrame(L); L.to_csv(C.AQ / "CASTIGO.csv", index=False); print(L.to_string(index=False)); q = (o.acc5 >= 2e5).to_numpy(); print("bruto por operación con y sin 200.000 acciones:", round(1e4 * o.r[q].mean(), 1), round(1e4 * o.r[~q].mean(), 1))

# control por otro camino: el resultado del día, sumado a mano operación por operación
P, lo, _, _ = C.serie(o, W, dias, 1e5, np.minimum(.2, .006 / o.atr.to_numpy()), .005, .75, 1., True, None); H = dict.fromkeys(dias.tolist(), 0.); m = o.groupby("dia").size()
for z in o.itertuples():
    q = int(min(1e5 * min(.2, .006 / z.atr, 1 / m[z.dia]), .05 * z.min_prev if z.acc5 >= 2e5 else 0) / z.precio)
    if q: H[z.dia] += (0 if 0 < z.r * z.precio < .10 else q * z.precio * z.r) - 2 * max(.005 * q, .75) - q * z.precio * z.giro
print("control: mayor diferencia en USD", round(float(np.abs(np.array([H[d] for d in dias]) - P * 1e5).max()), 4), "| camino termina en el resultado:", bool(np.allclose(W[:, -1], o.r, atol=1e-5)), "| rango diario mediano", round(float(o.atr.median()), 4), "| peso mediano", round(float(np.minimum(.2, .006 / o.atr).median()), 3))
