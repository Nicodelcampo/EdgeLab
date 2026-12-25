"""Familias 2 a 8 en futuros (y yen al contado). Uso: tanda2.py impar|par [familias]. 'impar' = elección, 'par' = reserva (una sola vez, sólo lo nominado)."""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *

RESTO = 1 if sys.argv[1] == "impar" else 0
FAMS = sys.argv[2].split(",") if len(sys.argv) > 2 else list("2345678")
filas = []


def corre(fam, nombre, syms, f):
    """f(p) -> (entrada, salida, lado) real; f devuelve opcionalmente un cuarto valor: lado del placebo de fecha."""
    R, Z = [], []
    for s in syms:
        p = panel(s); e, x, l, *z = f(p); par = p.ses // 10000 % 2 == RESTO; l = np.where(par, l, 0); R.append(op(p, e, x, l))
        Z.append(op(p, e, x, np.where(par, z[0], 0)) if z else op(p, np.asarray(e, float) - 60, np.asarray(x, float) - 60, l))
    d = pd.concat(R); r = med(d, nombre); q = med(pd.concat(Z)); r.update(fam=fam, pl_bruto=q.get("bruto"), pl_t=q.get("tb"), costo=round(d.c.mean(), 3) if len(d) else np.nan, serie=" ".join(syms))
    r["por"] = " ".join(f"{a}{b:+.3f}" for a, b in d.groupby("sym", sort=False).g.mean().items()); filas.append(r)


FX = ["6E", "6B"]
if "2" in FAMS:
    ecb = lambda p: p.hora("Europe/Berlin", 14, 15); lon = lambda p: p.hora("Europe/London", 16); fra = lambda p: p.hora("Europe/Berlin", 8); tok = lambda p: p.hora("Asia/Tokyo", 9, 55) ; m = 1010
    corre("2", "vender divisa 08:00 Fráncfort a fix BCE", FX, lambda p: (fra(p), ecb(p), -1))
    corre("2", "vender divisa 02:00 NY a fix Londres", FX, lambda p: (120, lon(p), -1))
    corre("2", "comprar divisa fix Londres a 16:50", FX, lambda p: (lon(p), m, 1))
    corre("2", "comprar divisa fix BCE a 16:50", FX, lambda p: (ecb(p), m, 1))
    corre("2", "vender divisa 18:05 a fix Tokio", FX, lambda p: (-355, tok(p), -1))
    corre("2", "comprar divisa fix Tokio a 02:00", FX, lambda p: (tok(p), 120, 1))
    if (N3 / "hd" / "usdjpy_2020.parquet").exists() or (CACHE / "usdjpy.npz").exists():
        corre("2", "comprar USDJPY 18:05 a fix Tokio", ["usdjpy"], lambda p: (-355, tok(p), 1))
        corre("2", "vender USDJPY fix Tokio a 02:00", ["usdjpy"], lambda p: (tok(p), 120, -1))
if "3" in FAMS:
    lon = lambda p: p.hora("Europe/London", 16); e = panel("ES"); r = pd.Series(e.mv(-360, 1000), e.ses)
    def ayer(p, u): v = r.reindex(p.ses).shift(1).to_numpy(); return firma_usd(p.sym) * np.where(np.abs(v) > u, np.sign(v), 0)
    for h, nh in ((-355, "18:05"), (120, "02:00"), (480, "08:00")):
        for u in (0.25, 0.6): corre("3", f"ES ayer > {u}: vender dólar {nh} a Londres", FX, lambda p, h=h, u=u: (h, lon(p), ayer(p, u)))
if "4" in FAMS:
    L = lambda p, h, mi=0: p.hora("Europe/London", h, mi); S = lambda p, h, mi=0: p.hora("Asia/Shanghai", h, mi)
    for s in (["GC"], ["SI"]):
        corre("4", f"{s[0]} vender 13:00 a 15:00 Londres", s, lambda p: (L(p, 13), L(p, 15), -1))
        corre("4", f"{s[0]} comprar 15:05 Londres a 16:50 NY", s, lambda p: (L(p, 15, 5), 1010, 1))
        corre("4", f"{s[0]} vender 08:00 a 10:30 Londres", s, lambda p: (L(p, 8), L(p, 10, 30), -1))
        corre("4", f"{s[0]} comprar 18:05 a 10:15 Shanghái", s, lambda p: (-355, S(p, 10, 15), 1))
if "5" in FAMS:
    foto = lambda p: np.where(p.ses >= 20210114, 960, 900); B = ["ZN", "ZB"]
    u1 = lambda p: habil_desde_fin(p) == 1; refi = lambda p: np.isin(p.q.month, [2, 5, 8, 11]); otros = lambda p: (habil_desde_fin(p) > 6) & (habil_desde_inicio(p) > 3)
    for h, nh in ((-355, "18:05"), (510, "08:30"), (780, "13:00")): corre("5", f"último hábil: comprar {nh} a la foto", B, lambda p, h=h: (h, foto(p), u1(p), otros(p)))
    corre("5", "último hábil: comprar 60 min antes de la foto", B, lambda p: (foto(p) - 60, foto(p), u1(p), otros(p)))
    corre("5", "último hábil: vender foto a 16:50", B, lambda p: (foto(p) + 1, 1010, -1 * u1(p), -1 * otros(p)))
    corre("5", "refinanciación (feb may ago nov): 18:05 a la foto", B, lambda p: (-355, foto(p), u1(p) & refi(p), otros(p)))
    corre("5", "meses sin refinanciación: 18:05 a la foto", B, lambda p: (-355, foto(p), u1(p) & ~refi(p), otros(p)))
    corre("5", "penúltimo hábil: 18:05 a la foto", B, lambda p: (-355, foto(p), habil_desde_fin(p) == 2, otros(p)))
    corre("5", "primer hábil: vender 18:05 a 15:00", B, lambda p: (-355, 900, -1 * (habil_desde_inicio(p) == 1), -1 * otros(p)))
    corre("5", "último hábil: comprar 18:05 a la foto, sólo ZN", ["ZN"], lambda p: (-355, foto(p), u1(p), otros(p)))
if "6" in FAMS:
    I = ["ES", "NQ", "YM", "RTY"]
    def cae(p, h, k): v = (p.px(h - 1) - pd.Series(p.px(959)).shift(1).to_numpy()) / p.u; return np.where(v < -k, -1, 0)
    for h, nh in ((900, "15:00"), (930, "15:30")):
        for k in (0.5, 1.0, 1.5): corre("6", f"índices caen más de {k}: vender {nh} a 15:59", I, lambda p, h=h, k=k: (h, 959, cae(p, h, k), np.where(cae(p, h, k) == 0, -1, 0)))
if "7" in FAMS:
    ro = lambda p: (habil_desde_inicio(p) >= 5) & (habil_desde_inicio(p) <= 9); no = lambda p: habil_desde_inicio(p) > 9
    for s, liq in ((["CL", "NG"], 870), (["GC", "SI", "HG"], 805)):
        n = "+".join(s)
        corre("7", f"{n} días 5-9: vender 09:00 a la liquidación", s, lambda p, q=liq: (540, q, -1 * ro(p), -1 * no(p)))
        corre("7", f"{n} días 5-9: vender última hora a la liquidación", s, lambda p, q=liq: (q - 60, q, -1 * ro(p), -1 * no(p)))
        corre("7", f"{n} días 5-9: comprar liquidación a 16:50", s, lambda p, q=liq: (q + 1, 1010, ro(p), no(p)))
if "8" in FAMS:
    F = lambda p, h, mi=0: p.hora("Europe/Berlin", h, mi)
    corre("8", "vender EUR y GBP 09:00 a 17:30 Fráncfort", FX, lambda p: (F(p, 9), F(p, 17, 30), -1))
    corre("8", "comprar EUR y GBP 17:30 Fráncfort a 16:50 NY", FX, lambda p: (F(p, 17, 30), 1010, 1))
    corre("8", "última hora de la bolsa europea: seguir la mañana", FX, lambda p: (F(p, 16, 30), F(p, 17, 30), np.sign(np.where(np.abs(p.mv(F(p, 9), F(p, 16, 29))) > .3, p.mv(F(p, 9), F(p, 16, 29)), 0))))
    corre("8", "después del cierre europeo: contra la jornada", FX, lambda p: (F(p, 17, 35), 1010, -np.sign(np.where(np.abs(p.mv(F(p, 9), F(p, 17, 34))) > .3, p.mv(F(p, 9), F(p, 17, 34)), 0))))
T = pd.DataFrame(filas)[["fam", "regla", "serie", "n", "dias", "bruto", "tb", "costo", "neto", "tn", "pl_bruto", "pl_t", "anios", "sin10", "por"]]
T.to_csv(AQUI / f"T2_FAMILIAS_{sys.argv[1]}_{''.join(FAMS)}.csv", index=False); pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 62)
print(T.drop(columns=["serie", "anios", "sin10"]).to_string(index=False))
