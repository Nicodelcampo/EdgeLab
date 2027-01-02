"""Panel, costos por hora y resumen para probar las reglas publicadas. Sólo DESC. Reusa el panel de futuros_flujos_hora_fija_20261225."""
import json, sys
from pathlib import Path

import numpy as np
import pandas as pd

R = Path("/home/user/EdgeLab/docs/research")
sys.path[:0] = ["/home/user/EdgeLab", str(R / "futuros_flujos_hora_fija_20261225"), str(R / "metales_reapertura_afuera_20261225")]
from edgelab import costos
from flujos import Panel, panel

AQUI = Path(__file__).parent
N4 = Path("/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad/n4")
MIC = dict(GC="MGC", SI="SIL", HG="MHG")
H = {a: {int(h): v["media"] for h, v in x["por_hora_ct"].items()} for a, x in json.loads((R / "spread_no_equity_20261217/RESULTADO.json").read_text())["instrumentos"].items() if a in ("SI", "HG")}


def spread(sym, m):
    """Spread en ticks al minuto m (0 = medianoche NY; 18:00 = -360)."""
    if sym == "GC":
        for a, b, t in ((-360, -355, 11.7), (-355, -345, 6.8), (-345, -330, 4.6), (-330, -240, 4.0), (180, 500, 3.2)):
            if a <= m < b: return t
        return costos.spread_ticks("MGC")
    h = int(((m // 60) - 1) % 24); return H[sym].get(h, costos.spread_ticks(MIC[sym]))


def costo(p, ent, sal, bajo=False):
    """Costo de ida y vuelta en puntos del micro. bajo = 1,6 ticks de spread antes de 2024."""
    b = MIC[p.sym]; e, s = float(np.nanmedian(ent)), float(np.nanmedian(sal)); base = costos.friccion_rt_ticks(b) - costos.spread_ticks(b); sp = (spread(p.sym, e) + spread(p.sym, s)) / 2
    sp = np.where(p.ses < 20240101, min(sp, 1.6), sp) if bajo else np.full(p.n, sp)
    return (base + sp) * costos.tick_size(b)


def tr(p, ent, sal, lado, atraso=0, filtro=None):
    """Una operación por sesión: entra en ent+atraso, sale en sal."""
    lado = np.broadcast_to(np.nan_to_num(np.asarray(lado, float)), (p.n,)); a, z = p.px(np.asarray(ent, float) + atraso), p.px(sal); k = (lado != 0) & np.isfinite(z - a) & np.isfinite(p.u) & ~p.mala
    if filtro is not None: k &= filtro
    d = pd.DataFrame(dict(sym=p.sym, ses=p.ses, pts=lado * (z - a), u=p.u, px=a, c=costo(p, ent, sal), cb=costo(p, ent, sal, True)))[k]; return cierra(d)


def cierra(d):
    d = d.copy(); d["b"] = d.pts / d.u; d["n"] = (d.pts - d.c) / d.u; d["nb"] = (d.pts - d.cb) / d.u; d["n2"] = (d.pts - 2 * d.c) / d.u; d["pb"] = d.pts / d.px * 1e4; d["cpb"] = d.c / d.px * 1e4; return d


def t(x): x = x.dropna(); return x.mean() / x.std() * len(x) ** .5 if len(x) > 2 else np.nan


def fila(nombre, d, corte="todo", a=0, b=99999999):
    d = d[(d.ses >= a) & (d.ses < b)]
    if len(d) < 5: return dict(regla=nombre, corte=corte, ops=len(d))
    G = d.groupby("ses")[["b", "n", "nb", "n2", "pb", "cpb"]].mean(); y = G.n.groupby(G.index // 10000).mean(); meses = len(np.unique(G.index // 100))
    return dict(regla=nombre, corte=corte, ops=len(d), dias=len(G), pb=round(G.pb.mean(), 2), costo_pb=round(G.cpb.mean(), 2), bruto=round(G.b.mean(), 4), t_b=round(t(G.b), 1), neto=round(G.n.mean(), 4), t_n=round(t(G.n), 1), neto_bajo=round(G.nb.mean(), 4), neto_x2=round(G.n2.mean(), 4), sin10=round(G.n.sort_values().iloc[:-10].mean(), 4) if len(G) > 20 else np.nan, anios=f"{(y > 0).sum()}/{len(y)}", por_mes=round(len(G) / meses, 1))


def oanda(s, fin=None):
    """Panel de OANDA con la misma interfaz (sólo aperturas)."""
    sys.argv = [sys.argv[0], str(N4)]; import probar
    probar.FIN = {}
    q, P, u = probar.panel(s); k = q < (fin or 99999999); O = np.full((k.sum(), 1380), np.nan); O[:, :P.shape[2]] = P[0][k]
    return Panel(s, q[k], O, u[k], np.zeros(k.sum(), bool), None)


def tr_spot(p, ent, sal, lado, atraso=0):
    """Igual que tr, sin costo (spot medio): c = 0."""
    lado = np.broadcast_to(np.nan_to_num(np.asarray(lado, float)), (p.n,)); a, z = p.px(np.asarray(ent, float) + atraso), p.px(sal); k = (lado != 0) & np.isfinite(z - a) & np.isfinite(p.u)
    return cierra(pd.DataFrame(dict(sym=p.sym, ses=p.ses, pts=lado * (z - a), u=p.u, px=a, c=0.0, cb=0.0))[k])


def ver(F, archivo=None):
    F = pd.DataFrame(F); print(F.to_string(index=False), flush=True)
    if archivo: F.to_csv(AQUI / archivo, index=False)
    return F
