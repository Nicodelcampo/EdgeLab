"""K68: `senales.cargar_con_pasado` (excluye empalmes). Desviación contra la media de 25 velas de 5, 15 y 30 minutos: primera vez de cada tramo, entrada en el minuto siguiente, salida a los 30, 60 o 120 minutos o al tocar la media.
Todo en rangos medios de sesión, con costo de hoy. Control: mismo minuto en todos los otros días. Uso: dentro_del_dia.py"""
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import en_cuenta as E, senales as S
AQUI = __file__.rsplit("/", 1)[0]; MERCADOS = ("NQ", "ES", "RTY", "YM", "GC", "SI", "CL", "6J"); TRAMOS = dict(dia=(585, 900), noche=(-240, 480)); DESDE = 20120101
def lleno(a, ini):
    i = np.where(np.isfinite(a), np.arange(a.shape[1]), 0); i = np.maximum.accumulate(i, 1); z = np.take_along_axis(a, i, 1); z[:, :ini] = a[:, :ini]; return z
def mercado(s):
    M = S.cargar_con_pasado(s, ("DESC",)); at = np.asarray(S.ancho_sesion(M), float); ok = M.pedidas() & ~M.empalme & M.contigua & np.isfinite(at) & (M.ses >= DESDE); C = lleno(M.C, 0); Op = np.where(np.isfinite(M.O), M.O, C); H, L, V = np.where(np.isfinite(M.H), M.H, C), np.where(np.isfinite(M.L), M.L, C), np.nan_to_num(M.V); c0 = M.col(0); n, T = C.shape
    ct = E.contrato(s); u = M.ultimo(960); hoy = u[ok & (u > 0)][-1]; costo = costos.friccion_rt_usd(ct, "base") * costos.tick_size(ct) / costos.tick_value_usd(ct) / hoy; fil = np.arange(n); R = []
    for tf in (5, 15, 30):
        k = T // tf; c = C[:, :k * tf].reshape(n, k, tf)[:, :, -1]; h, l = H[:, :k * tf].reshape(n, k, tf).max(2), L[:, :k * tf].reshape(n, k, tf).min(2); v = V[:, :k * tf].reshape(n, k, tf).sum(2); w = np.lib.stride_tricks.sliding_window_view(c, 25, 1); me, sd = np.full((n, k), np.nan), np.full((n, k), np.nan); me[:, 24:], sd[:, 24:] = w.mean(2), w.std(2)
        dz, da = (c - me) / sd, (c - me) / at[:, None]; vm = pd.DataFrame(v).rolling(20, min_periods=10).median().shift(1).to_numpy(); climax = v > 2 * vm; pos = (c - l) / np.where(h > l, h - l, np.nan); fin = (np.arange(k) + 1) * tf - c0                # minuto en que ya cerró la vela
        for tr, (a, b) in TRAMOS.items():
            en = (fin >= a) & (fin <= b)
            for forma, d, cortes in (("desvios", dz, (2, 2.5, 3, 3.5)), ("rangos", da, (.3, .45, .6, .8))):
                for q in cortes:
                    for lado in (1, -1):
                        base = (d * -lado >= q) & en & ok[:, None]
                        for conf, m in (("sola", base), ("climax", base & climax), ("rechazo", base & ((pos if lado > 0 else 1 - pos) > .6)), ("climax y rechazo", base & climax & ((pos if lado > 0 else 1 - pos) > .6))):
                            hay = m.any(1); j = m.argmax(1); f = fil[hay]; j = j[hay]
                            if len(f) < 60: continue
                            e = (j + 1) * tf; pe = Op[f, np.minimum(e, T - 1)]; tope = c0 + (955 if tr == "dia" else 565); med = me[f, j]
                            for sal in (30, 60, 120, "media"):
                                if sal == "media":
                                    x = np.minimum(e + 120, tope); z = np.empty(len(f))
                                    for i in range(len(f)): t = (H if lado > 0 else L)[f[i], e[i]:x[i]] * lado >= med[i] * lado; z[i] = med[i] if t.any() else Op[f[i], x[i]]
                                    ctl = None
                                else:
                                    x = np.minimum(e + sal, tope); z = Op[f, x]
                                    g = {t: np.nanmean(((Op[ok, min(t + sal, tope)] - Op[ok, t]) / at[ok])) for t in np.unique(e)}; ctl = lado * np.array([g[t] for t in e])
                                b_ = lado * (z - pe) / at[f]; co = costo * pe / at[f]; g_ = np.isfinite(b_)
                                R.append((s, tf, tr, forma, q, lado, conf, sal, M.ses[f][g_], b_[g_], (b_ - co)[g_], ctl[g_] if ctl is not None else np.zeros(g_.sum())))
    return R
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: R = [x for r in ex.map(mercado, MERCADOS) for x in r]
    F, t = [], lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 20 else np.nan
    for s, tf, tr, fo, q, l, co, sa, fe, b, n, c in R:
        p = (fe // 10000) % 2 == 0; r = fe >= 20200101; F.append(dict(mercado=s, vela=tf, tramo=tr, forma=fo, corte=q, lado=l, conf=co, salida=str(sa), ops=len(b), bruto=b.mean(), neto=n.mean(), t_neto=t(n), t_bruto=t(b - c), t_par=t(n[p]), t_impar=t(n[~p]), neto_par=n[p].mean(), neto_impar=n[~p].mean(), neto_2020=n[r].mean() if r.any() else np.nan))
    D = pd.DataFrame(F); D.round(4).to_csv(AQUI + "/DENTRO_DEL_DIA.csv.gz", index=False); print(len(D), "casillas; neto>0:", (D.neto > 0).mean().round(3), "bruto>0:", (D.bruto > 0).mean().round(3), "t>2:", (D.t_neto > 2).sum(), "t<-2:", (D.t_neto < -2).sum())
    for g in ("mercado", "tramo", "lado", "conf", "vela", "forma", "salida"): print(D.groupby(["tramo", g] if g != "tramo" else g)[["bruto", "neto"]].mean().round(4).T.to_string())
    print("corr entre mitades", D[["t_par", "t_impar"]].corr().iloc[0, 1].round(3))
    for a, b in (("par", "impar"), ("impar", "par")): e = D[D.ops > 150].nlargest(30, "t_" + a); print("30 mejores en años", a, "->", b, "neto", e["neto_" + b].mean().round(4), "positivas", (e["neto_" + b] > 0).mean().round(2))
    print(D[(D.t_par > 1) & (D.t_impar > 1)].nlargest(25, "t_neto").round(3).to_string())
