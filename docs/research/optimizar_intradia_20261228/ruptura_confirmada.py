"""K68: excluye — RUPTURA_PREVIA y ORB_NQ de `F.operar`, sólo DESC. A fondo la entrada con confirmación: minuto a minuto, orden en vez de vela cerrada, placebo, costos, retraso y cuenta. Uso: ruptura_confirmada.py CARPETA_LOCAL"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from base import AQUI, DESDE  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.sdk import en_cuenta as E, estrategias as X, fichas as F, senales as S, variantes as V  # noqa: E402

NIVELES = (0.0, .01, .02, .03, .04, .05, .06, .08, .10, .15, .20)


def base(M, k):
    o = F.operar(M, F.completar(X.catalogo()[k]["ficha"]), detalle=True); o = o[o.clase == "EVENTO"].reset_index(drop=True); i = pd.Series(np.arange(len(M.ses)), M.ses).reindex(o.fecha).to_numpy().astype(int)
    return pd.DataFrame(dict(fecha=o.fecha, i=i, m=o.m_ent.astype(int) - S.M0, y=o.m_sal.astype(int) - S.M0, l=o.lado.astype(float), e=o.p_ent, a=S.ancho_sesion(M)[i], b=o.bruto * o.riesgo_pts))


def confirmada(M, x, nivel, espera=60, stop=None, mismo_stop=True, extra=0.0, tarde=0):
    """Orden de entrada `nivel` rangos más allá del precio de la regla, viva `espera` minutos y mientras la regla siga adentro. `stop`: en rangos; con `mismo_stop` queda donde lo tenía la regla,
    si no se cuenta desde la entrada nueva. `tarde`: minutos entre tocar el nivel y entrar. Devuelve puntos brutos, minuto de entrada y peor momento; vacío si no entró."""
    R = np.full(len(x), np.nan); P = np.full(len(x), np.nan); ME = np.full(len(x), -1)
    for n, (r, m, y, l, e, a, b) in enumerate(x[["i", "m", "y", "l", "e", "a", "b"]].itertuples(index=False)):
        r, m, y = int(r), int(m), int(y); q = np.ceil(nivel * a / .25 - 1e-9) * .25; h = min(m + espera, y + (b < 0)); f = (M.H if l > 0 else M.L)[r]; c = (M.L if l > 0 else M.H)[r]; t = np.flatnonzero(l * (f[m:h] - e) >= q - 1e-9) if nivel > 0 else np.array([0])
        if not len(t): continue
        j = m + t[0] + tarde
        if tarde:
            if j >= y or not np.isfinite(M.O[r, j]): continue
            p = l * (M.O[r, j] - e)
        else: p = max(q, np.nan_to_num(l * (M.O[r, j] - e), nan=q)) if t[0] else q
        p += extra; ME[n] = j; sal = b
        if stop is not None:
            s = -stop * a if mismo_stop else p - stop * a; w = np.flatnonzero(l * (c[j:y + 1] - e) <= s)
            if len(w): sal = min(s, l * (M.O[r, j + w[0]] - e)) if w[0] else s
        R[n] = sal - p; z = l * (c[j:y + 1] - e) - p; P[n] = max(-np.nanmin(np.r_[0.0, z]), -R[n], 0) if sal != b else max(-np.nanmin(np.r_[0.0, l * (c[j:y] - e) - p]), -R[n], 0)
    return R, ME, P


def main(local):
    M = S.cargar_con_pasado("NQ", ("DESC",)); ci = M.ultimo(960); hoy = ci[np.isfinite(ci) & M.pedidas()][-1]; g = np.random.default_rng(7); T = []
    for k in ("RUPTURA_PREVIA", "ORB_NQ"):
        x = base(M, k); f = hoy / x.e.to_numpy(); d = x.fecha.to_numpy(); v = d >= DESDE; c = lambda e="base": costos.friccion_rt_usd("MNQ", e) / 2 / f; ne = lambda R, e="base": (R - c(e)) / x.a.to_numpy(); print("\n", k, len(x))
        def fila(nom, R, e="base"):
            z = ne(R, e); s = lambda w: (np.nansum(z[w]), float(V.t_suma(z[w][:, None], d[w])[0]), int(np.isfinite(z[w]).sum())); an = pd.Series(np.nan_to_num(z) - np.nan_to_num(ne(x.b.to_numpy(), e))).groupby(d // 10000).sum(); p, q = s(v), s(~v); T.append(dict(regla=k, variante=nom, ops=p[2], suma=p[0], por_op=p[0] / max(p[2], 1), t=p[1], ops_previo=q[2], suma_previo=q[0], t_previo=q[1], anios_mejor=int((an > 0).sum()), anios=len(an))); return z
        for q in NIVELES: fila(f"nivel {q}", confirmada(M, x, q)[0])
        for q in (15, 30, 120, 240): fila(f"0.03 espera {q}", confirmada(M, x, .03, espera=q)[0])
        for q in (1, 2, 3, 5): fila(f"0.03 y {q} min tarde", confirmada(M, x, .03, tarde=q)[0])
        fila("original costo adverso", x.b.to_numpy(), "adverso"); fila("0.03 costo adverso", confirmada(M, x, .03)[0], "adverso"); fila("0.03 adverso y 4 ticks peor", confirmada(M, x, .03, extra=1.0)[0], "adverso")
        st = X.catalogo()[k]["ficha"]["stop_atr"]
        for q in (.6 * st, .8 * st, st): fila(f"0.03 stop {q:.2f} desde la entrada nueva", confirmada(M, x, .03, stop=q, mismo_stop=False)[0])
        # placebo: misma proporción de operaciones salteadas al azar y mismo peaje pagado, sin mirar si confirmó
        R = confirmada(M, x, .03)[0]; ent = np.isfinite(R); real = np.nansum(ne(R)[v]); az = []
        for _ in range(1000): w = g.random(len(x)) < ent[v].mean(); az.append(np.sum(((x.b - .03 * x.a).to_numpy() * w - c() * w)[v] / x.a.to_numpy()[v]))
        print("entra en", round(ent[v].mean(), 3), "| real", round(real, 1), "| salteando al azar con el mismo peaje:", round(np.mean(az), 1), "p", np.mean(np.array(az) >= real), "| las que no confirman, por operación:", round(np.nanmean(ne(x.b.to_numpy())[v & ~ent]), 4))
        q = d >= 20200101; U = {}
        for nom, (r, _, p) in {"original": (x.b.to_numpy(), None, confirmada(M, x, 0.0)[2]), "0.03": confirmada(M, x, .03)}.items():
            w = q & np.isfinite(r); s = pd.DataFrame(dict(d=d[w], u=(r * 2 * f)[w] - costos.friccion_rt_usd("MNQ", "base"), p=(p * 2 * f)[w])); cu = s.u.groupby(s.d).sum(); eq = cu.cumsum(); U[nom] = s; print(f"  {nom} desde 2020: {s.u.sum() / (M.pedidas() & (M.ses >= 20200101)).sum() * 21:.0f} USD por mes con un micro, t {cu.mean() / cu.std() * len(cu) ** .5:.2f}, peor día {cu.min():.0f}, caída {(eq.cummax() - eq).max():.0f}, acierto {(s.u > 0).mean():.2f}")
        pd.to_pickle(U, local / f"conf_{k}.pkl")
        ra = lambda M_, q: confirmada(M_, q.rename(columns={"m0": "m", "y0": "y", "lado": "l"}).assign(b=q.b * q.a), .03)[0]; print("  en un mercado al azar, t bruto", round(V.prueba_neutra(ra), 2), "| igual que la pieza común:", np.nanmax(np.abs(R / x.a - V.con_confirmacion(M, V.preparar(M, x.rename(columns={"m": "m0", "y": "y0"}).assign(lado=x.l, b=x.b / x.a), exige=.9), .03))).round(6))
    T = pd.DataFrame(T); T.round(4).to_csv(AQUI / "CONFIRMACION.csv", index=False); pd.set_option("display.width", 220); print(T.round(3).to_string())


if __name__ == "__main__": main(Path(sys.argv[1]))
