"""K68: excluye — operaciones sin empalmes. Revisión de «acompañada» (después de ver que pasó en `grupo.py C`): quién acompaña, si es otra cosa disfrazada, si aparece en reglas que no participaron, y qué cambia en la cuenta. Sólo DESC.
RECORRIDO: sólo mira si otra operación está abierta en la apertura del minuto de entrada. Uso: acompanada.py CARPETA_GRUPO CARPETA_TODAS"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grupo import AQUI, CINCO, CORTE, azar, causas_de, cuenta, diferencia, linea, resumen, tablas  # noqa: E402
from stop_rz import V, costos  # noqa: E402

LICENCIA = ("A20", "C", "E", "F", "N", "O", "P", "Q", "R", "S", "V", "Z")


def estado(x, C):
    """Lado de la compañera abierta en la apertura del minuto de entrada (0 = ninguna o ya cerró)."""
    por = {k: v[["m0", "y0", "lado"]].to_numpy() for k, v in C.groupby("i")}; r = np.zeros(len(x))
    for j, (i, a) in enumerate(x[["i", "m0"]].itertuples(index=False)):
        o = por.get(i)
        if o is not None: r[j] = np.sign(o[(o[:, 0] < a) & (o[:, 1] >= a), 2].sum())
    return r


def fila(que, d, w, f, g):
    F = []
    for e, q in (("desde 2018", f >= CORTE), ("antes", f < CORTE)):
        b, t = diferencia(d[q], w[q], f[q], g[q]); F.append(dict(que=que, etapa=e, con=int(w[q].sum()), sin=int((~w[q]).sum()), neto_con=d[q & w].mean(), neto_sin=d[q & ~w].mean(), dif=b, t=t, p=(azar(d[q], w[q], f[q], g[q], 500) >= b).mean() if w[q].any() and np.isfinite(b) else np.nan))
    return F


def dolares(M, x, micro, pv, veces=1.0):
    ci = M.ultimo(960); hoy = ci[np.isfinite(ci) & M.pedidas()][-1]; f = hoy / x.e.to_numpy() * pv; c = costos.friccion_rt_usd(micro, "base"); U = x.b.to_numpy() * x.a.to_numpy() * f - c; P = np.empty(len(x))
    for n, (r, m, y, l, e, b, a) in enumerate(x[["i", "m0", "y0", "lado", "e", "b", "a"]].itertuples(index=False)): h = max(int(y), int(m) + 1); z = l * ((M.L if l > 0 else M.H)[int(r), int(m):h] - e); P[n] = max(-np.nanmin(np.r_[0.0, z]), -b * a, 0) * f[n] + c
    return U * veces, P * veces


def main(D, todas):
    T = {n: (s, M, x) for n, s, M, x in tablas(D)}; NQ = {n: v[2].assign(regla=n) for n, v in T.items() if v[0] == "NQ"}; F = []; val = lambda z: ((z.b - z.costo).to_numpy(), z.fecha.to_numpy())
    M = T["T"][1]; dos = pd.concat([NQ["ORB_NQ"], NQ["T"]], ignore_index=True); d, f = val(dos); g = dos.regla.to_numpy(); L = dos.lado.to_numpy()
    J = {n: estado(dos, NQ[n]) for n in CINCO}; J = {n: np.where(g == n, 0, v) for n, v in J.items()}; junta = np.array([J[n] * L for n in CINCO]); w = (junta > 0).any(0); F += fila("T y ORB_NQ: alguna de las cinco", d, w, f, g)
    for n in CINCO: k = g != n; F += fila(f"T y ORB_NQ: sólo {n}", d[k], (J[n] * L > 0)[k], f[k], g[k])
    F += fila("T y ORB_NQ: alguna sin contar Som", d, (junta[[0, 1, 3, 4]] > 0).any(0), f, g)
    hora = (dos.m0 // 30).astype(str).to_numpy(); F += fila("T y ORB_NQ: igualando la media hora de entrada", d, w, f, g.astype(object) + hora); i, a = dos.i.to_numpy(), dos.m0.to_numpy(); C = V.ultimo_conocido(M); u = dos.a.to_numpy(); fav = L * (C[i, a - 1] - C[i, a - 46]) / u; dia = L * (C[i, a - 1] - M.primera(M.O, 570, 5)[i]) / u; prev = M.previo(M.ultimo(960)); no = L * (M.primera(M.O, 570, 5)[i] - prev[i]) / u
    tr = lambda z: pd.qcut(pd.Series(z), 4, labels=False, duplicates="drop").fillna(9).astype(int).astype(str).to_numpy()
    for nom, z in (("los últimos 45 minutos", fav), ("lo andado desde 9:30", dia), ("el salto de apertura", no)): F += fila(f"T y ORB_NQ: igualando {nom}", d, w, f, g.astype(object) + tr(z))
    for r in ("T", "ORB_NQ"): k = g == r; q = pd.Series(d[k & w & (f >= CORTE)]).groupby(f[k & w & (f >= CORTE)] // 10000).mean() - pd.Series(d[k & ~w & (f >= CORTE)]).groupby(f[k & ~w & (f >= CORTE)] // 10000).mean(); print(r, "con menos sin, por año:", q.round(3).to_dict())
    K = causas_de(D); K = K[K.regla == "T"].drop_duplicates("fecha").set_index("fecha").puntaje; k = g == "T"; p7 = (K.reindex(f[k]) >= 7).to_numpy(); F += fila("T: igualando 7 causas o más", d[k], w[k], f[k], p7.astype(str).astype(object)); print("T, 7 causas entre acompañadas y solas:", p7[w[k]].mean().round(2), p7[~w[k]].mean().round(2))
    O = {n: x.assign(regla=n) for n, s, _, x in tablas(todas) if s == "NQ" and n in (*LICENCIA, "RUPTURA_PREVIA")}; Y = pd.concat(O.values(), ignore_index=True); Y = Y[Y.y0 >= 0].reset_index(drop=True); dy, fy = val(Y); gy = Y.regla.to_numpy(); wy = np.array([estado(Y, NQ[n]) * Y.lado.to_numpy() for n in CINCO]); con, alg = (wy > 0).any(0), None
    K2 = causas_de(todas); sig = K2.groupby("regla").sigue.mean(); segu = {n for n in O if n == "RUPTURA_PREVIA" or sig.get(n, 0) > .5}; e = np.isin(gy, list(segu)); print("seguidoras que no participaron:", sorted(segu)); F += fila("Otras reglas que siguen el movimiento", dy[e], con[e], fy[e], gy[e]) + fila("Otras reglas que van en contra", dy[~e], con[~e], fy[~e], gy[~e])
    for n in sorted(segu): k = gy == n; F += fila(f"   {n}", dy[k], con[k], fy[k], gy[k])
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "ACOMPANADA.csv", index=False); print(F.round(3).to_string())
    ses = M.ses[M.pedidas()]; U = {}; X = {**{n: NQ[n] for n in ("T", "ORB_NQ")}, "ES5N": T["ES5N_ES"][2]}; a = lambda v, s, z: pd.Series(v).groupby(z).sum().reindex(ses, fill_value=0.0).to_numpy() * s
    for n, x in X.items():
        m = T["ES5N_ES"][1] if n == "ES5N" else M; us, pe = dolares(m, x, "MES" if n == "ES5N" else "MNQ", 5 if n == "ES5N" else 2); y = np.ones(len(x)) if n == "ES5N" else w[g == n].astype(float); fe = x.fecha.to_numpy()
        for et, k in ((n, np.ones(len(x))), *((() if n == "ES5N" else ((f"{n} acompañada", y), (f"{n} doble si acompañada", 1 + y))))): U[et] = (a(us * k, 1, fe), a(pe * k, -1, fe))
    G = pd.read_pickle(D / "GRUPO.pkl"); t3, t1 = G["T+R+Z"], G["T"]; assert (t3[0] == ses).all(); rz = (t3[1] - t1[1], t3[2] - t1[2]); s = lambda *v: tuple(sum(q[j] for q in v) for j in (0, 1)); dob = lambda v, k: (v[0] * k, v[1] * k)
    U |= {"T+R+Z": s(U["T"], rz), "T acompañada +R+Z": s(U["T acompañada"], rz), "T doble si acompañada +R+Z": s(U["T doble si acompañada"], rz), "T+R+Z + ES5N": s(U["T"], rz, U["ES5N"]), "T+R+Z + 2 ES5N": s(U["T"], rz, dob(U["ES5N"], 2)), "T acompañada +R+Z + 2 ES5N": s(U["T acompañada"], rz, dob(U["ES5N"], 2)), "ORB_NQ + 2 ES5N": s(U["ORB_NQ"], dob(U["ES5N"], 2)), "T+R+Z + ORB_NQ acompañada": s(U["T"], rz, U["ORB_NQ acompañada"]), "T y ORB_NQ acompañadas +R+Z": s(U["T acompañada"], rz, U["ORB_NQ acompañada"])}
    Q = pd.DataFrame([dict(que=n, **resumen(v[0], ses), **cuenta(v[0], v[1], ses), **{"cuenta_30": cuenta(v[0], v[1], ses, .3)["cuenta_mitad"], "pierde_30": cuenta(v[0], v[1], ses, .3)["pierde"]}) for n, v in U.items()]); Q.round(3).to_csv(AQUI / "CUENTA.csv", index=False); print(Q.round(2).to_string())


if __name__ == "__main__": main(Path(sys.argv[1]), Path(sys.argv[2]))
