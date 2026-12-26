"""Segunda lista cerrada (familias 9 a 12). Uso: tanda5.py impar | par <texto de la regla nominada>"""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *
pd.set_option("display.width", 230); pd.set_option("display.max_colwidth", 70)
RESTO = 1 if sys.argv[1] == "impar" else 0; SOLO = sys.argv[2] if len(sys.argv) > 2 else ""
FX = ["6E", "6B"]; SPOT = ["audusd", "nzdusd", "usdcad", "usdchf"]; MP = ["GC", "SI", "HG", "CL", "NG"]; IDX = ["ES", "NQ", "YM", "RTY"]; TODO = FX + MP + ["ZN", "ZB"]
e = panel("ES"); RE = pd.Series(e.mv(-360, 1000), e.ses); out = []


def corre(nom, S, f):
    """f(p) -> entrada, salida, lado, lado placebo"""
    if SOLO and SOLO not in nom: return
    D, Z = [], []
    for s in S:
        p = panel(s); par = p.ses // 10000 % 2 == RESTO; a, b, l, z = f(p); D.append(op(p, a, b, np.where(par, l, 0))); Z.append(op(p, a, b, np.where(par, z, 0)))
    d = pd.concat(D); r = med(d, nom); q = med(pd.concat(Z)); r.update(costo=round(d.c.mean(), 3), pl_bruto=q.get("bruto"), pl_t=q.get("tb"), por=" ".join(f"{a}{b:+.2f}" for a, b in d.groupby("sym", sort=False).g.mean().items())); out.append(r)


def signo(v, u): return np.where(np.abs(v) > u, np.sign(np.nan_to_num(v)), 0)


def seguidas(p, k):
    """True si las k sesiones previas están completas en el panel (sin huecos de bloques sellados ni feriados largos)."""
    d = pd.Series(p.q).diff(k).dt.days.to_numpy(); return d <= k * 7 / 5 + 3


for h, nh in ((-355, "18:05"), (480, "08:00")):                        # 9
    lon = lambda p: p.hora("Europe/London", 16)
    for k, u in ((1, 1.), (1, 1.5), (5, 2.), (5, 3.)):
        def f(p, k=k, u=u, h=h):
            v = RE.rolling(k).sum().shift(1).reindex(p.ses).to_numpy(); ok = seguidas(p, k); s = firma_usd(p.sym) * signo(v, u) * ok; z = pd.Series(s).shift(3).fillna(0).to_numpy(); return h, lon(p), s, z
        corre(f"9 ES {k} días más de {u}: vender dólar {nh} a Londres", FX + SPOT, f)
for h in (540, 660, 840):                                              # 10
    for G, g in ((TODO, "todo"), (FX, "divisas"), (IDX, "índices")):
        def f(p, h=h):
            dia = p.px(h - 1) - p.px(-355); c = p.px(1000, 10); ini = pd.Series(p.px(-355)).shift(4).to_numpy(); v = (p.px(h - 1) - ini) / p.u; ok = seguidas(p, 4) & (pd.Series(p.mala).rolling(5).sum().fillna(9).to_numpy() == 0)
            s = -signo(v, 1.) * ok; return h, 1010, np.where(p.q.dayofweek == 4, s, 0), np.where(np.isin(p.q.dayofweek, [1, 2, 3]), s, 0)
        corre(f"10 viernes contra la semana {h // 60}:00 a 16:50, {g}", G, f)
for u in (.5, 1.):                                                     # 11
    for G, g in ((TODO, "todo"), (FX, "divisas"), (IDX, "índices")):
        def f(p, u=u): v = p.mv(-355, 959); s = signo(v, u); return 960, 1010, s, pd.Series(s).shift(1).fillna(0).to_numpy()
        corre(f"11 a favor del día más de {u}, 16:00 a 16:50, {g}", G, f)
for h, nh in ((-355, "18:05"), (570, "09:30")):                        # 12
    for u in (1., 2.):
        for G, g in ((MP, "materias primas"), (IDX, "índices")):
            def f(p, u=u, h=h):
                r = pd.Series(np.where(p.mala, 0, p.mv(-355, 1000)), p.ses).fillna(0); a = r.groupby(r.index // 100).cumsum(); a = a.groupby(a.index // 100).shift(1).to_numpy(); s = -signo(a, u)
                return h, 955, np.where(habil_desde_fin(p) == 1, s, 0), np.where((habil_desde_fin(p) > 5) & (habil_desde_inicio(p) > 5), s, 0)
            corre(f"12 último hábil contra el mes más de {u}, {nh} a 15:55, {g}", G, f)
T = pd.DataFrame(out)[["regla", "n", "dias", "bruto", "tb", "costo", "neto", "tn", "pl_bruto", "pl_t", "anios", "sin10", "por"]]; T.to_csv(AQUI / f"T5_{sys.argv[1]}.csv", index=False); print(T.drop(columns=["anios", "sin10"]).to_string(index=False))
