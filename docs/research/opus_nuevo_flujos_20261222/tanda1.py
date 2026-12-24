"""Tanda 1: mapa amplio de flujos con hora fija. Se reporta el mejor de los dos lados y se cuentan ambos."""
import json, numpy as np, pandas as pd
from base import *
R = {}
def add(nom, fn, syms):
    ds = []
    for s in syms: p = panel(s); a = fn(p); ds.append((p, a))
    D = {g: pd.concat([ops(p, g * np.nan_to_num(a[0]), *a[1:]) for p, a in ds]) for g in (1, -1)}
    x = {g: mide(D[g]) for g in D}; g = max(x, key=lambda k: x[k].get("bruto", -9)); R[nom] = dict(lado="sigue/compra" if g > 0 else "contra/vende", **x[g]); R[nom]["p_otro"] = x[-g].get("p", 1.)
def mov(p, a, b, k=0.): r = (p.px(b) - p.px(a)) / p.u; return np.where(np.abs(r) > k, np.sign(r), 0)
S = lambda x: x.split()
for k in (0., .25):
    q = f"k{k}"
    # A. tras la liquidacion
    for sy, hh, a in (("CL", "14:30", "13:30"), ("NG", "14:30", "13:30"), ("CL", "14:30", "09:00"), ("NG", "14:30", "09:00"), ("GC", "13:30", "12:30"), ("SI", "13:25", "12:25"), ("HG", "13:00", "12:00"), ("GC", "13:30", "08:20"), ("SI", "13:25", "08:25"), ("HG", "13:00", "08:10"), ("ZN", "15:00", "14:00"), ("ZB", "15:00", "14:00")):
        add(f"A_post_liq|{sy}|{a}-{hh}|{q}", lambda p: (mov(p, a, hh, k), mi(hh) + 5, "16:30"), [sy])
    # B. rebalanceo de ETF apalancados hacia la liquidacion: retorno desde la liquidacion previa
    for sy, hh in (("NG", "14:30"), ("CL", "14:30"), ("SI", "13:25"), ("GC", "13:30")):
        for an in (30, 60):
            def f(p):
                r = (p.px(mi(hh) - an - 5) - p.previo(p.px(hh))) / p.u; return np.where(np.abs(r) > k * 2, np.sign(r), 0), mi(hh) - an, hh
            add(f"B_letf|{sy}|{an}min|k{2*k}", f, [sy])
    # C. fixing de Londres 16:00 en divisas, 15:00 oro; ventana Platts 16:00-16:30 crudo; LME 17:00 cobre
    for sy in ("6E", "6B", "6J"):
        for an in (60, 180): add(f"C_post_fix16|{sy}|{an}|{q}", lambda p: (mov(p, lon(p, "16:00") - an, lon(p, "16:00"), k), lon(p, "16:00") + 5, "15:00"), [sy])
        add(f"C_hacia_fix16|{sy}|{q}", lambda p: (mov(p, "08:00", lon(p, "15:30"), k), lon(p, "15:30") + 5, lon(p, "16:00")), [sy])
    for sy in ("GC", "SI"): add(f"C_post_PM|{sy}|{q}", lambda p: (mov(p, lon(p, "14:00"), lon(p, "15:00"), k), lon(p, "15:00") + 10, "13:30"), [sy])
    add(f"C_post_platts|CL|30|{q}", lambda p: (mov(p, lon(p, "16:00"), lon(p, "16:30"), k), lon(p, "16:30") + 5, "14:25"), ["CL"])
    add(f"C_post_platts|CL|120|{q}", lambda p: (mov(p, lon(p, "14:30"), lon(p, "16:30"), k), lon(p, "16:30") + 5, "14:25"), ["CL"])
    add(f"C_post_LME17|HG|{q}", lambda p: (mov(p, lon(p, "13:00"), lon(p, "17:00"), k), lon(p, "17:00") + 5, "16:00"), ["HG"])
    # D. cierre de Europa en indices
    I = S("ES NQ YM RTY")
    add(f"D_post_eur|0930|{q}", lambda p: (mov(p, "09:30", lon(p, "16:30"), k), lon(p, "16:30") + 5, "15:55"), I)
    add(f"D_post_eur|0300|{q}", lambda p: (mov(p, "03:00", lon(p, "16:30"), k), lon(p, "16:30") + 5, "15:55"), I)
    add(f"D_post_eur|ult60|{q}", lambda p: (mov(p, lon(p, "15:30"), lon(p, "16:30"), k), lon(p, "16:30") + 5, "15:55"), I)
    # E. cierre de Tokio
    for nm, sy in (("IND", I), ("6J", ["6J"]), ("GC", ["GC"])):
        add(f"E_post_tokio|{nm}|{q}", lambda p: (mov(p, "19:00", tok(p, "15:00"), k), tok(p, "15:00") + 10, "09:25"), sy)
    # G. EIA miercoles: reaccion 10:25-10:45 -> 14:25 (sin semanas con feriado lunes: aproximado por sesion del lunes)
    add(f"G_eia_reac|CL|{q}", lambda p: (np.where(p.dow == 2, mov(p, "10:25", "10:45", k), 0), "10:50", "14:25"), ["CL"])
    add(f"G_api_reac|CL|{q}", lambda p: (np.where(p.dow == 2, mov(p, "18:00", "09:00", k), 0), "09:05", "10:25"), ["CL"])
# F/G. direccion fija por calendario
U = lambda p, c: np.where(c, 1, 0)
add("G_pre_eia|CL|0900-1025", lambda p: (U(p, p.dow == 2), "09:00", "10:25"), ["CL"]); add("G_pre_eia|CL|1830-1025", lambda p: (U(p, p.dow == 2), "18:30", "10:25"), ["CL"])
add("G_pre_eia|NG|0900-1025", lambda p: (U(p, p.dow == 3), "09:00", "10:25"), ["NG"]); add("G_pre_eia|NG|1830-1025", lambda p: (U(p, p.dow == 3), "18:30", "10:25"), ["NG"])
for sy, hh in (("CL", "14:30"), ("NG", "14:30"), ("GC", "13:30"), ("HG", "13:00"), ("SI", "13:25")):
    add(f"G_viernes|{sy}|0900-liq", lambda p: (U(p, p.dow == 4), "09:00", hh), [sy]); add(f"G_viernes|{sy}|1830-1630", lambda p: (U(p, p.dow == 4), "18:30", "16:30"), [sy])
from edgelab.research import catalogo_condiciones as CC
def fin(p):
    memo, z = {}, np.zeros(p.n, int); i0 = np.zeros(p.n, int)
    for i, f in enumerate(p.ses):
        k = (f // 10000, f // 100 % 100); h = memo.setdefault(k, [d.year * 10000 + d.month * 100 + d.day for d in CC._habiles_del_mes(*k)]); j = int(np.searchsorted(h, f)); z[i] = len(h) - j; i0[i] = j + 1
    return i0, z
for sy in ("GC", "SI", "HG", "NG"):     # opciones: metales vencen 4 habiles antes de fin de mes
    add(f"F_opex|{sy}|previos3", lambda p: (U(p, np.isin(fin(p)[1], (5, 6, 7))), "18:30", "16:30"), [sy]); add(f"F_opex|{sy}|post3", lambda p: (U(p, np.isin(fin(p)[1], (1, 2, 3))), "18:30", "16:30"), [sy])
for sy in ("6E", "6B", "6J", "GC"): add(f"F_ultimo_dia|{sy}|post_fix", lambda p: (U(p, fin(p)[1] == 1), lon(p, "16:00") + 5, "16:00"), [sy])
con = [k for k in R if "p" in R[k]]; ps = [R[k]["p"] for k in con] + [R[k]["p_otro"] for k in con]; q = bh_fdr(ps)[1]
for i, k in enumerate(con): R[k]["q"] = round(q[i], 3)
json.dump(dict(variantes=2 * len(R), medidas=R), open(A / "TANDA1.json", "w"), indent=1)
print("variantes", 2 * len(R)); T = pd.DataFrame(R).T.drop(columns=["p_otro"]); T = T.sort_values("t_b", ascending=False); pd.set_option("display.width", 260, "display.max_rows", 200, "display.max_columns", 30); print(T.head(60).to_string()); print("positivas netas", int((T.neto.astype(float) > 0).sum()), "de", len(T))
