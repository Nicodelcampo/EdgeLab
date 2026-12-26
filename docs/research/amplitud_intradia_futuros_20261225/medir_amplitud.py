"""Tanda ancha sobre ELECCION: regresiones con control y reglas de las seis familias. Uso: python medir_amplitud.py <panel.npz>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from comun_amp import SYMS, Fut, k5, t_dia  # noqa: E402

AQUI = Path(__file__).parent; SAL = 385
z = np.load(sys.argv[1]); o = np.argsort(z["fe"]); fe, M, FI = z["fe"][o], z["M"][o].astype(float), z["F"][o].astype(float)
C = {k: i for i, k in enumerate(z["cols"])}; K = {k: i for i, k in enumerate(z["fijas"])}; f = {s: Fut(s, fe) for s in SYMS}; anio = fe // 10000
v = lambda c, t: M[:, C[c], k5(t)]
mn = lambda t: 5 * k5(t)
fila, reg = [], []


def sigue(s, t, hasta): return (f[s].px(hasta) - f[s].px(mn(t) + 1)) / f[s].atr


def anota(fam, nom, s, t, lado, hasta, ctrl=None, y=None, costo=None):
    """lado: +1/-1/0 por día. ctrl: puntaje del índice (con signo); el control toma igual cantidad de largos y de cortos por el puntaje más extremo."""
    y = sigue(s, t, hasta) if y is None else y; c = f[s].costo / f[s].atr if costo is None else costo
    ok = f[s].ok & np.isfinite(y) & np.isfinite(lado); q = ok & (lado != 0); n = int(q.sum())
    if n < 25: fila.append(dict(fam=fam, regla=nom, ind=s, hora=t, sale=hasta, n=n)); return
    b = lado[q] * y[q]; g = b - c[q]; a = anio[q]; base = y[ok].mean(); r = dict(fam=fam, regla=nom, ind=s, hora=t, sale=hasta, n=n, cortos=int((lado[q] < 0).sum()), bruto=b.mean(), neto=g.mean(), t_bruto=t_dia(b, fe[q]),
        exceso=(b - lado[q] * base).mean(), a10_17=b[a < 2018].mean() if (a < 2018).any() else np.nan, a18=b[a >= 2018].mean() if (a >= 2018).any() else np.nan, neto18=g[a >= 2018].mean() if (a >= 2018).any() else np.nan)
    if ctrl is not None:
        x = np.where(ok & np.isfinite(ctrl), ctrl, np.nan); nl, nc = int((lado[q] > 0).sum()), n - int((lado[q] > 0).sum()); od = np.argsort(np.nan_to_num(x, nan=0.0)); L = np.zeros(len(fe))
        if nl: L[od[-nl:]] = 1
        if nc: L[od[:nc]] = -1
        L[~ok] = 0; w = L != 0; r["control"] = (L[w] * y[w]).mean()
        d = pd.DataFrame(dict(d=np.where(q, lado * y, 0) - np.where(w, L * y, 0)))[ok]; r["dif_t"] = d.d.mean() / d.d.std() * len(d) ** .5 if d.d.std() > 0 else np.nan
    fila.append(r)


def ols(y, X):
    X = np.column_stack([np.ones(len(y)), X]); XI = np.linalg.inv(X.T @ X); b = XI @ X.T @ y; e = y - X @ b; V = XI @ ((X * e[:, None] ** 2).T @ X) @ XI; return b, b / np.sqrt(np.diag(V))


# --- regresiones: cada medida contra el resto del día, sola y con el índice ---
H = ("09:45", "10:00", "10:30", "11:30", "13:00", "14:30"); AMP = ("ap_ig", "ay_ig", "tw_ig", "ap_dv", "ay_dv", "tw_dv")
for s in SYMS:
    for t in H:
        y = sigue(s, t, SAL); x1, x2 = f[s].ap(mn(t)), f[s].ayer(mn(t)); extra = {k: v(k, t) for k in AMP + ("u30_ig", "med_ig")}
        extra["ig-dv"] = v("r_ig", t) - v("r_dv", t); extra["chicas-grandes"] = v("chicas", t) - v("grandes", t); extra["top10-resto"] = v("top10", t) - v("resto", t); extra["fuertes netas"] = v("fuerte_mas", t) - v("fuerte_menos", t)
        extra["sobre_ay"] = FI[:, K["sobre_ay"]]; extra["ret_ay_ig"] = FI[:, K["ret_ay_ig"]]; extra["saltos netos"] = FI[:, K["gap_mas"]] - FI[:, K["gap_menos"]]
        for k, x in extra.items():
            q = f[s].ok & np.isfinite(y) & np.isfinite(x) & np.isfinite(x1) & np.isfinite(x2)
            if q.sum() < 150: continue
            u = (x[q] - x[q].mean()) / x[q].std(); X = np.column_stack([u, x1[q], x2[q]]); b0, t0 = ols(y[q], u[:, None]); b1, t1 = ols(y[q], X); an = anio[q]; r = dict(ind=s, hora=t, medida=k, n=int(q.sum()), solo=b0[1], t_solo=t0[1], con_indice=b1[1], t_con=t1[1])
            for nom, w in (("t_10_17", an < 2018), ("t_18", an >= 2018)):
                r[nom] = ols(y[q][w], X[w])[1][1] if w.sum() > 80 else np.nan
            reg.append(r)
        for k in ("disp", "corr", "conc10", "rv30", "rv60"):         # ¿modula la continuación? interacción con el signo del índice
            if k == "corr" and t in ("09:45",): continue
            x = v(k, t) if k in C else FI[:, K[k]]; q = f[s].ok & np.isfinite(y) & np.isfinite(x) & np.isfinite(x1)
            if q.sum() < 150: continue
            u = (np.argsort(np.argsort(x[q])) / q.sum() - .5) / .289; X = np.column_stack([x1[q] * u, x1[q], u]); b, tt = ols(y[q], X); an = anio[q]
            reg.append(dict(ind=s, hora=t, medida=f"seguir x {k}", n=int(q.sum()), solo=np.nan, t_solo=np.nan, con_indice=b[1], t_con=tt[1], **{nm: ols(y[q][w], X[w])[1][1] if w.sum() > 80 else np.nan for nm, w in (("t_10_17", an < 2018), ("t_18", an >= 2018))}))
R = pd.DataFrame(reg).round(4); R.to_csv(AQUI / "T1_REGRESIONES_ELECCION.csv", index=False)

for s in SYMS:
    F = f[s]
    # 1 divergencia (lado = a favor de la mayoría de acciones, contra el índice)
    for t in ("10:00", "10:30", "11:30", "13:00", "14:30"):
        m = mn(t); ap, ay = F.ap(m), F.ayer(m)
        for hasta in (SAL, min(m + 61, SAL)):
            for a, ref in (("ap_ig", ap), ("ay_ig", ay), ("tw_ig", ap), ("ap_dv", ap)):
                x = v(a, t)
                for u in (0, .1, .2):
                    for w in (0, .05): anota("1 divergencia", f"{a} indice>{u} mayoria {w}", s, t, np.where((ref > u) & (x < .5 - w), -1, np.where((ref < -u) & (x > .5 + w), 1, 0)), hasta, -ref)
                q = F.ok & np.isfinite(ref) & np.isfinite(x); XX = np.column_stack([np.ones(q.sum()), ref[q], np.tanh(ref[q] * 2)]); b = np.linalg.lstsq(XX, x[q], rcond=None)[0]; e = np.full(len(fe), np.nan); e[q] = x[q] - XX @ b; e /= np.nanstd(e)
                for u in (1, 1.5): anota("1 divergencia", f"{a} sobrante>{u}", s, t, np.where(e > u, 1, np.where(e < -u, -1, 0)), hasta, -ref)
    # 2 empuje
    for t in ("09:45", "10:00", "10:30"):
        for a, ref in (("ap_ig", F.ap(mn(t))), ("ay_ig", F.ayer(mn(t))), ("ap_dv", F.ap(mn(t))), ("ay_dv", F.ayer(mn(t)))):
            for u in (.7, .8, .85, .9):
                for hasta in (150, SAL): anota("2 empuje", f"{a}>={u}", s, t, np.where(v(a, t) >= u, 1, np.where(v(a, t) <= 1 - u, -1, 0)), hasta, ref)
    # 3 filtro de entrada neutra
    for t in ("10:00", "10:30", "11:30", "13:00", "14:30"):
        for a in AMP:
            x = v(a, t); ref = F.ayer(mn(t)) if a[:2] == "ay" else F.ap(mn(t))
            for u in (.5, .6): anota("3 filtro", f"{a} de lado {u}", s, t, np.where(x > u, 1, np.where(x < 1 - u, -1, 0)), SAL, ref)
    # 4 estado de la mañana: seguir (el signo negativo es devolver)
    for t in ("11:00", "12:00", "13:00"):
        ap = F.ap(mn(t)); lado = np.sign(ap)
        for a in ("disp", "disp_iq", "corr", "conc10", "rv60"):
            x = v(a, t) if a in C else FI[:, K[a]]; q1, q2 = np.nanquantile(x[F.ok], [1 / 3, 2 / 3])
            for nom, w in (("bajo", x <= q1), ("medio", (x > q1) & (x <= q2)), ("alto", x > q2)):
                for u in (0, .3): anota("4 estado", f"{a} {nom} indice>{u}", s, t, np.where(w & (np.abs(ap) > u), lado, 0), SAL, ap)
    # 6 corto
    for t in ("10:00", "10:30", "11:30", "13:00", "14:30"):
        ap, ay = F.ap(mn(t)), F.ayer(mn(t)); gap = (F.px(0) - F.ay) / F.atr; ca = v("conc10", t) > np.nanquantile(v("conc10", t), 2 / 3); co = v("corr", t) > np.nanquantile(v("corr", t), 2 / 3)
        for a in ("ap_ig", "ay_ig", "tw_ig"):
            x = v(a, t)
            for u in (.4, .3, .2):
                for nom, w in (("sola", True), ("indice arriba de ayer", ay > 0), ("abrio arriba", gap > .1), ("concentrado", ca), ("correlacion alta", co), ("ayer cayo", FI[:, K["ret_ay_ig"]] < 0), ("ayer subio", FI[:, K["ret_ay_ig"]] > 0)):
                    anota("6 corto", f"{a}<={u} {nom}", s, t, np.where((x <= u) & w, -1, 0), SAL, ay if a == "ay_ig" else ap)
# 5 RTY menos NQ, en % con dos costos
r, q = f["RTY"], f["NQ"]; va = r.ok & q.ok
for t in ("10:00", "10:30", "11:30", "13:00", "14:30"):
    y = (r.px(SAL) / r.px(mn(t) + 1) - q.px(SAL) / q.px(mn(t) + 1)) * 100; co = (r.costo / r.px(1) + q.costo / q.px(1)) * 100; y = np.where(va, y, np.nan); ya = (r.C[:, mn(t) + 1] / r.px(0) - q.C[:, mn(t) + 1] / q.px(0)) * 100
    for nom, x in (("ig-dv", v("r_ig", t) - v("r_dv", t)), ("chicas-grandes", v("chicas", t) - v("grandes", t)), ("resto-top10", v("resto", t) - v("top10", t)), ("ap_ig-ap_dv", v("ap_ig", t) - v("ap_dv", t))):
        g = va & np.isfinite(x); sd = x[g].std()
        for u in (0, 1, 1.5): anota("5 RTY-NQ (%)", f"{nom}>{u}de", "RTY", t, np.where(~va, 0, np.where(x > u * sd, 1, np.where(x < -u * sd, -1, 0))), SAL, ya, y, co)
T = pd.DataFrame(fila).round(4); T.to_csv(AQUI / "T2_REGLAS_ELECCION.csv", index=False)

pd.set_option("display.width", 230); print("regresiones", len(R), "| |t_con|>2:", (R.t_con.abs() > 2).mean().round(3), ">3:", (R.t_con.abs() > 3).sum())
print(R.reindex(R.t_con.abs().sort_values(ascending=False).index).head(22).to_string(index=False))
P = T[T.bruto.notna()]; print("reglas", len(T), "con n>=25", len(P)); print(P.groupby("fam").agg(n=("n", "size"), t_media=("t_bruto", "mean"), t_sd=("t_bruto", "std"), pos2=("t_bruto", lambda x: (x > 2).sum()), neg2=("t_bruto", lambda x: (x < -2).sum()), dif=("dif_t", "mean")).round(2))
