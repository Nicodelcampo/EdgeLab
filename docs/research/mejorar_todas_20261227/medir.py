"""K68: excluye — operaciones sin empalmes (`operaciones.py`, `F.operar`, `combinar.py`). Cinco cambios de manejo y un puntaje de diez causas sobre todas las reglas; se elige antes de 2018 y se controla después. Uso: medir.py CARPETA_LOCAL"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent; sys.path.insert(0, str(AQUI.parent / "combinaciones_intradia_20261227"))
from puntaje import CON, INDICES, SEG, condiciones, mercados, panel, pendiente, reloj, t_dia
from edgelab.sdk import estrategias as X, fichas as F, senales as S
NUEVAS = ["volumen", "recorrido", "tendencia", "cierre_ayer", "proteccion"]; CORTE = 20180101
def nuevas(M, p):
    V = np.nan_to_num(M.V).cumsum(1); H, L = np.fmax.accumulate(M.H, 1), np.fmin.accumulate(M.L, 1); c = M.ultimo(960); d = np.where(M.empalme, 0, np.nan_to_num(c - p["previo"])); seg = pd.read_csv(AQUI.parent / "cadenas_causales_20261227" / "SERIES.csv.gz", parse_dates=["fecha"], index_col=0).seguro
    return dict(V=V, V20=pd.DataFrame(V[:, ::15]).rolling(20, min_periods=15).mean().shift(1).to_numpy(), H=H, L=L, tend=pd.Series(d).rolling(20).sum().shift(1).to_numpy(), cierre=M.previo(c - M.ultimo(930)), seg=S._de_la_vispera(M, seg.dropna().diff()))
def causas(x, M, p, q):
    i = p["fila"].reindex(x.fecha).to_numpy().astype(int); j = np.clip(x.m.to_numpy() - S.M0 - 1, 0, S.COLUMNAS_MIN - 1); k = j // 15; L = x.lado.to_numpy(); b = lambda c, v: np.where(np.isfinite(v), c, np.nan).astype(float)          # j = última vela cerrada; el volumen se compara en múltiplos de 15
    v, a = q["V"][i, k * 15], q["V20"][i, k]; r = (q["H"][i, j] - q["L"][i, j]) / p["ancho"][i]; return x.assign(volumen=b(v > a, a), recorrido=b(r < .8, r), tendencia=b(L * q["tend"][i] > 0, q["tend"][i]), cierre_ayer=b(L * q["cierre"][i] > 0, q["cierre"][i]), proteccion=b(L * q["seg"][i] > 0, q["seg"][i]))
def manejo(x, M, p, sale):
    """Resultado (en rangos, sin costo) de cada cambio con las velas de un minuto. Si la operación duerme abierta, no se toca."""
    i = p["fila"].reindex(x.fecha).to_numpy().astype(int); R = {k: x.R.to_numpy(float).copy() for k in ("G1", "G2", "G3", "G4")}; R["G5"] = np.full(len(x), np.nan); hecho = np.ones(len(x), bool); C = p["C"]
    for n, (r, m, y, l, e, b) in enumerate(zip(i, x.m.to_numpy(int), sale, x.lado, x.entrada, x.R)):
        a = p["ancho"][r]; m0 = m - S.M0; y0 = min(y - S.M0, S.COLUMNAS_MIN - 1); fin = 955 - S.M0
        if y0 <= m0 or not np.isfinite(e): continue
        def corta(k, hasta):
            z = l * ((M.L if l > 0 else M.H)[r, m0:hasta] - e) / a; t = np.flatnonzero(z <= -k)
            return None if not len(t) else min(-k, np.nan_to_num(l * (M.O[r, m0 + t[0]] - e) / a, nan=-k) if t[0] else -k)
        if m0 < fin - 5: c = corta(.4, fin); R["G1"][n] = l * (C[r, fin - 1] - e) / a if c is None else c
        if m0 + 60 < y0 and l * (C[r, m0 + 59] - e) < 0: R["G2"][n] = l * (C[r, m0 + 60] - e) / a
        c = corta(.25, y0)
        if c is not None: R["G4"][n] = c
        z = l * ((M.L if l > 0 else M.H)[r, m0:min(m0 + 30, max(y0 - 1, m0 + 1))] - e) / a; llega = np.nanmin(np.r_[9.0, z]) < -.052; hecho[n] = llega; R["G3"][n] = b + .05 if llega else 0.0
        z = l * ((M.H if l > 0 else M.L)[r, m0:y0] - e) / a; t = np.flatnonzero(z >= .15)
        if len(t): R["G5"][n] = b - max(.15, np.nan_to_num(l * (M.O[r, m0 + t[0]] - e) / a, nan=.15))
    return x.assign(**R, lleno=hecho)
def reglas(D, MM):
    """Operaciones de cada regla con reloj real: (nombre, mercado, tabla)."""
    R = []
    for r in sorted(D.glob("*_*.pkl")): k, s = r.stem.split("_"); o = pd.read_pickle(r); o = o[o.fecha == o.sale].reset_index(drop=True) if k in ("SOM", "FRANKLIN") else o; R.append((k if s == "NQ" else f"{k}_{s}", s, reloj(o, MM[s])))
    dia = lambda o: pd.to_datetime(o.fecha.astype(str)); hora = lambda m: pd.to_timedelta(m, "m"); f = F.completar(X.catalogo()["ORB_NQ"]["ficha"]); o = F.operar(MM["NQ"], f, detalle=True); o = o[o.clase == "EVENTO"].reset_index(drop=True); ti = dia(o)
    R.append(("ORB_NQ", "NQ", pd.DataFrame(dict(t_in=ti + hora(o.m_ent), t_out=ti + hora(o.m_sal), lado=o.lado, precio=o.p_ent, bruto=o.bruto * o.riesgo_pts, fecha=o.fecha, sale=o.fecha))))
    c = pd.read_csv(AQUI.parent / "combinaciones_intradia_20261227" / "OPERACIONES_COMBINACIONES.csv.gz"); c = c[c.n.isin([1, 2]) & (c.puntaje == 4)]
    for (n, s), o in c.groupby(["n", "mercado"]):
        o = o.reset_index(drop=True); M = MM[s]; i = pd.Series(np.arange(len(M.ses)), index=M.ses).reindex(o.fecha).to_numpy().astype(int); a = S.ancho_sesion(M)[i]; m = {1: 571, 2: 900}[n]; R.append(({1: "AFLOJA", 2: "TARDE"}[n] + "_" + s, s, pd.DataFrame(dict(t_in=dia(o) + hora(m), t_out=dia(o) + hora(o.sale), lado=o.lado, precio=M.primera(M.O, m, 3)[i], bruto=o.R * a, fecha=o.fecha, sale=o.fecha))))
    return R
def tabla(D):
    MM = mercados(); P = {s: panel(M) for s, M in MM.items()}; Q = {s: nuevas(M, P[s]) for s, M in MM.items()}; T = []
    for n, s, o in reglas(D, MM):
        o = o.reset_index(drop=True); x = condiciones(o, s, MM, P); i = P[s]["fila"].reindex(o.fecha).to_numpy().astype(int); x["entrada"] = np.where(np.isfinite(o.precio), o.precio, P[s]["C"][i, x.m.to_numpy() - S.M0 - 1]); y = o.t_out.dt.hour.to_numpy() * 60 + o.t_out.dt.minute.to_numpy(); y = np.where(o.fecha != o.sale, -999, np.where(y >= 1080, y - 1440, y))
        x = causas(x, MM[s], P[s], Q[s]); intra = 1 if n == "ORB_NQ" else 0; z = manejo(x.assign(m=x.m + intra), MM[s], P[s], y).assign(m=x.m, regla=n.replace("AFLOJA_" + s, "AFLOJA").replace("TARDE_" + s, "TARDE")); T.append(z)
    T = pd.concat(T, ignore_index=True); sig = T.groupby("regla").sigue.mean() > .5; T["clase"] = np.where(T.regla.map(sig), "seguidora", "contraria")
    for c, L in (("seguidora", SEG + NUEVAS), ("contraria", CON + ["volumen", "tendencia", "proteccion"])): q = T.clase == c; T.loc[q, "puntaje"] = T.loc[q, L].mean(axis=1).where(T.loc[q, L].notna().sum(axis=1) >= len(L) - 3) * len(L)          # con datos faltantes, la proporción cumplida
    return T
def par(d, f): g = pd.DataFrame(dict(d=d, f=f)).dropna(); return (g.d.mean(), t_dia(g.d, g.f), len(g)) if len(g) > 29 else (np.nan, np.nan, len(g))
def main():
    D = Path(sys.argv[1]); T = tabla(D); T.to_pickle(D / "MEJORAR.pkl"); V, N = T.fecha < CORTE, T.fecha >= CORTE; G, H = [], []; c = T.costoR; dif = {"G1": T.G1 - T.R, "G2": T.G2 - T.R, "G3": np.where(T.lleno, T.G3 - T.R, -(T.R - c)), "G4": T.G4 - T.R, "G5": T.G5 - c}
    for n in list(T.regla.unique()) + ["TODAS"]:
        q = (T.regla == n) | (n == "TODAS"); a, b = par((T.R - c)[q & V], T.fecha[q & V]), par((T.R - c)[q & N], T.fecha[q & N]); f = dict(regla=n, antes_neto=a[0], antes_t=a[1], neto=b[0], t=b[1], ops=b[2])
        for k, d in dif.items(): d = pd.Series(d, index=T.index); u, v = par(d[q & V], T.fecha[q & V]), par(d[q & N], T.fecha[q & N]); f |= {k + "_a": u[0], k + "_ta": u[1], k: v[0], k + "_t": v[1]}
        G.append(f)
    g = np.random.default_rng(4)
    for n in T.regla.unique():
        x = T[(T.regla == n) & T.puntaje.notna()]; u, v = x[x.fecha < CORTE], x[x.fecha >= CORTE]; f = dict(regla=n, clase=x.clase.iloc[0])
        for e, w in (("antes", u), ("ahora", v)):
            if len(w) > 60: b = pendiente(w.R, w.puntaje, w.fecha, 0); f |= {f"punto_{e}": b[0], f"t_{e}": b[1]}
        med = u.puntaje.median() if len(u) > 60 else v.puntaje.median(); alto = v.puntaje > med; ne = v.R - v.costoR; w = 1.0 + alto; dd = lambda z: z.groupby(v.fecha).sum(); sh = lambda z: dd(z).mean() / dd(z).std() * dd(z).size ** .5; f |= dict(corte=med, alto=ne[alto].mean(), t_alto=t_dia(ne[alto], v.fecha[alto]), ops_alto=int(alto.sum()), bajo=ne[~alto].mean(), t_uno=sh(ne), t_doble=sh(ne * w))
        an = (v.fecha // 10000).to_numpy(); az = []
        for _ in range(300): o = np.lexsort((g.random(len(v)), an)); k = np.empty(len(v), bool); k[np.argsort(an, kind="stable")] = alto.to_numpy()[o]; az.append(ne[k].mean())
        f["p_azar"] = np.mean(np.array(az) >= f["alto"]); H.append(f)
    G, H = pd.DataFrame(G), pd.DataFrame(H); G.round(4).to_csv(AQUI / "MANEJO.csv", index=False); H.round(4).to_csv(AQUI / "CAUSAS.csv", index=False); pd.set_option("display.width", 260, "display.max_columns", 40); print(G.round(3).to_string()); print(H.round(3).to_string())
    for cl in ("seguidora", "contraria"):
        for e, w in (("antes", V), ("ahora", N)): z = T[w & (T.clase == cl)]; b = pendiente(z.R, z.puntaje, z.fecha, z.regla); print(f"\n{cl} {e}: por punto {b[0]:+.4f} t {b[1]:.2f} ops {b[2]}", [(k, *np.round(pendiente(z.R, z[k], z.fecha, z.regla)[:2], 3).tolist()) for k in (SEG if cl == "seguidora" else CON) + NUEVAS])
if __name__ == "__main__": main()
