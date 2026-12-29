"""K68: no aplica, acciones sin contratos. Mide las reglas 1 a 21 de IDEAS.md. RECORRIDO: motivo, el mínimo de la víspera sólo dice si se activó la regla 201; no hay stop ni objetivo.
Cada decisión a la hora h usa cierres anteriores a h y entra en la apertura de h. Uso: medir.py CARPETA EVENTOS.pkl -> CARPETA/ops.pkl (una fila por regla, clase y día)."""
import re, sys, warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ), str(AQ.parent / "amplitud_gigantes_20261229")]
import bajar as B
from horas import HORAS
warnings.filterwarnings("ignore"); J = {int(h): i for i, h in enumerate(HORAS)}; RAZ = np.array([1.5, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 50])
PRUEBA = re.compile(r"^(Z[A-Z]ZZ|ZTEST|[NCZ]?TEST|CBO$|CBX$|ATEST|ZTST|ZEXIT|ZIEXT|ZBZX|ZXIET)")
VIEJOS = set("QQQQ TVIX XIV UGAZ DGAZ OIH SMH BBH RTH PPH HHH SWH IIH BHH UYG SKF SRS URE DXD QID QLD MDY IWM DIA SPY JNUG JDST NUGT DUST EEM EFA USO UNG UWT DWT UWTI DWTI VXX RSX SVXY FXP DUG DIG DXO TZA TNA FAS FAZ ERX ERY EDC EDZ BGZ BGU HEDJ GDX GDXJ IVV IWF IWD ITOT SDS SSO SH".split())


def abrir(car, y, m, solo_dia=False):
    f = car / f"d_{y}{m:02d}.npz"; f = f if f.exists() else car / f"x_{y}{m:02d}.npz"; z = np.load(f); return {k: z[k] for k in (("X", "tk", "ses") if solo_dia else ("O", "C", "X", "tk", "ses"))}


def salto(rz): return (np.abs(np.log(rz)) > .35) & (np.abs(np.maximum(rz, 1 / rz)[..., None] / RAZ - 1) < .035).any(-1)


def dos_meses(car, y, m):
    """Mes anterior y mes medido pegados, por acción, más la primera sesión del mes siguiente si también es DESC (salida de lo que se compra el último día). `mio`: días del mes medido."""
    p = [abrir(car, *B.anterior(y, m)), abrir(car, y, m)]; sig = (y + 1, 1) if m == 12 else (y, m + 1)
    if sig in B.meses_desc(): z = abrir(car, *sig); p.append({k: (v[:, :1] if k in "OCX" else v[:1] if k == "ses" else v) for k, v in z.items()})
    tk = np.unique(np.concatenate([z["tk"] for z in p])); L = [len(z["ses"]) for z in p]; n = sum(L); E = {}
    for k in ("O", "C", "X"):
        Z = np.full((len(tk), n, p[0][k].shape[2]), np.nan, "f4"); d = 0
        for z, q in zip(p, L): Z[np.searchsorted(tk, z["tk"]), d:d + q] = z[k]; d += q
        E[k] = Z.astype("f8")
    dia = np.arange(n); return E["O"], E["C"], E["X"], tk, np.concatenate([z["ses"] for z in p]), (dia >= L[0]) & (dia < L[0] + L[1])


def largo(car, y, m, desde, quien):
    """Retorno de cada acción desde el cierre del mes `desde` hasta cada cierre del mes (y, m), sin divisiones de acciones. Filas: acción; columnas: sesiones del mes."""
    R = np.zeros(len(quien)); prev = None; a = desde
    while True:
        z = abrir(car, *a, True); so = np.argsort(z["tk"]); i = so[np.minimum(np.searchsorted(z["tk"], quien, sorter=so), len(so) - 1)]; hay = z["tk"][i] == quien; c = np.where(hay[:, None], z["X"][i, :, 2].astype("f8"), np.nan)
        if prev is None: prev = pd.DataFrame(c).ffill(axis=1).to_numpy()[:, -1]; R[~np.isfinite(prev)] = np.nan
        else:
            q = pd.DataFrame(np.c_[prev, c]).ffill(axis=1).to_numpy(); rz = q[:, 1:] / q[:, :-1]; l = np.where(salto(rz), 0, np.log(rz)); A = R[:, None] + np.cumsum(l, 1); R = A[:, -1]; prev = q[:, -1]
            if a == (y, m): return A, z["ses"]
        a = (a[0] + 1, 1) if a[1] == 12 else (a[0], a[1] + 1)


def mes(arg):
    car, y, m, E, SES = arg; O, C, X, tk, ses, mio = dos_meses(car, y, m); F = []; N, nd = len(tk), len(ses); n1 = int(mio.argmax()); ix = {t: i for i, t in enumerate(tk)}; spy = ix["SPY"]
    cl = X[..., 2]; pc = np.c_[np.full(N, np.nan), pd.DataFrame(cl).ffill(axis=1, limit=3).to_numpy()[:, :-1]]; dol = pd.DataFrame(np.nan_to_num(X[..., 3]).T).rolling(20, min_periods=1).mean().shift(1).to_numpy().T; nh = pd.DataFrame(np.isfinite(cl).T).rolling(20, min_periods=1).sum().shift(1).to_numpy().T
    dol = dol * np.minimum(np.arange(nd), 20)[None] / np.maximum(nh, 1); etf = np.array([t in E["etf"] or t in VIEJOS or bool(PRUEBA.match(t)) for t in tk]); sp = salto(O[:, :, 0] / pc); bien = (pc >= 5) & (nh >= 5) & ~etf[:, None] & ~sp; med = bien & (dol >= 5e6)
    tot = np.nansum(X[:, :n1, 3], 1); pre = np.nanmedian(X[:, :n1, 2], 1); orden = [i for i in np.argsort(-tot) if not etf[i] and pre[i] > 5][:200]; top = np.zeros(N, bool); top[orden] = True; top200 = np.array(orden); gr = top[:, None] & np.isfinite(pc) & ~sp
    base = .01 / pc; cos = .007 / pc + np.where(top[:, None], 1, 2) * (np.maximum(base, 1e-4) + 1e-4)
    P = lambda h: np.where(np.isfinite(O[:, :, J[h]]), O[:, :, J[h]], C[:, :, J[h]]); fecha = pd.to_datetime(ses.astype(str)); pos = {int(s): i for i, s in enumerate(ses)}
    def op(regla, clase, i, d, lado, ent, sal, luego=0):
        """i: acciones, d: días (índices). Entra en la apertura de `ent`; si no hubo operaciones en 5 minutos no entra."""
        i, d, g = np.broadcast_arrays(np.atleast_1d(i), np.atleast_1d(d), np.atleast_1d(np.asarray(lado, float))); q = mio[d] & (d + luego < nd) & (g != 0); i, d, g = i[q], d[q], g[q]
        if not len(i): return
        a, b = O[i, d, J[ent]], P(sal)[i, d + luego]; r = b / a - 1; ma = P(sal)[spy, d + luego] / O[spy, d, J[ent]] - 1; tar = b / O[i, d, J.get(ent + 1, J[ent])] - 1; q = np.isfinite(r) & (np.abs(r) < .9) & np.isfinite(cos[i, d])
        F.append(pd.DataFrame(dict(regla=regla, clase=clase, fecha=ses[d[q]], tk=tk[i[q]], lado=g[q], bruto=g[q] * (r - ma)[q], solo=(g * r)[q], tarde=g[q] * (tar - ma)[q], costo=cos[i, d][q], grande=top[i[q]])))
    en = lambda s: pos.get(int(s), -1); corre = lambda s, k: int(SES[j]) if 0 <= (j := s + k) < len(SES) else -1
    def fechas(tks, idx, k):
        """(acción, día) de cada evento, corrido k sesiones; sólo si cae en estos dos meses y la acción se opera bastante."""
        I, Dd = [], []
        for t, s in zip(tks, idx):
            d = en(corre(s, k)); i = ix.get(t, -1)
            if d >= 0 and i >= 0 and mio[d] and med[i, d]: I.append(i); Dd.append(d)
        return np.array(I, int), np.array(Dd, int)
    # A. fecha conocida
    v = E["div"]; q = (v.s >= np.searchsorted(SES, ses[0]) - 12) & (v.s <= np.searchsorted(SES, ses[-1]) + 12); v = v[q]
    for regla, base_k, ctrl_k in (("01 VISPERA_DIVIDENDO", -1, -6), ("02 DIA_SIN_DIVIDENDO", 0, 5)):
        for c, k in ((1, base_k), (0, ctrl_k)): i, d = fechas(v.tk, v.s, k); op(regla, c, i, d, 1, 15, 385)
    I, Dd, Y = [], [], []
    for t, s, mo in zip(v.tk, v.s, v.monto):
        d = en(corre(s, -1)); i = ix.get(t, -1)
        if d >= 0 and i >= 0 and mio[d] and med[i, d]: I.append(i); Dd.append(d); Y.append(mo / pc[i, d])
    I, Dd, Y = np.array(I, int), np.array(Dd, int), np.array(Y)
    if len(I): q = (Y >= .0075) & (Y < .03); op("03 DIVIDENDO_ALTO", 1, I[q], Dd[q], 1, 15, 385); q = Y < .0075; op("03 DIVIDENDO_ALTO", 0, I[q], Dd[q], 1, 15, 385)
    w = E["ipo"]; op("04 FIN_DEL_BLOQUEO", 1, *fechas(w.tk, w.s180, 0), -1, 15, 385); op("04 FIN_DEL_BLOQUEO", 0, *fechas(w.tk, w.s180, -10), -1, 15, 385)
    for k in (1, 2, 3): op("05 BLOQUEO_ANTES", 1, *fechas(w.tk, w.s180, -k), -1, 15, 385); op("05 BLOQUEO_ANTES", 0, *fechas(w.tk, w.s180, -10 - k), -1, 15, 385)
    for k in (1, 2): op("06 FIN_DEL_SILENCIO", 1, *fechas(w.tk, w.s25, -k), 1, 15, 385)
    for k in (10, 11, 12): op("06 FIN_DEL_SILENCIO", 0, *fechas(w.tk, w.s25, k), 1, 15, 385)
    s = E["sp"]; op("07 ENTRA_AL_SP500", 1, *fechas(s.entra, s.vis, 0), 1, 15, 385); op("07 ENTRA_AL_SP500", 0, *fechas(s.entra, s.vis, -10), 1, 15, 385); op("08 YA_ENTRO", 1, *fechas(s.entra, s.vis, 1), -1, 15, 385); op("08 YA_ENTRO", 0, *fechas(s.entra, s.vis, 11), -1, 15, 385)
    op("09a SALE_DEL_SP500", 1, *fechas(s.sale, s.vis, 0), -1, 15, 385); op("09a SALE_DEL_SP500", 0, *fechas(s.sale, s.vis, -10), -1, 15, 385); op("09b YA_SALIO", 1, *fechas(s.sale, s.vis, 1), 1, 15, 385); op("09b YA_SALIO", 0, *fechas(s.sale, s.vis, 11), 1, 15, 385)
    def extremos(x, d, n, g):
        """compra (g=1) las n con x más alto y vende las n más bajas, entre las 200; x por acción."""
        z = np.where(gr[top200, d], x, np.nan); o = np.argsort(np.where(np.isfinite(z), z, np.inf)); k = int(np.isfinite(z).sum())
        return (None, None) if k < 5 * n else (top200[np.r_[o[k - n:k], o[:n]]], g * np.r_[np.ones(n), -np.ones(n)])
    propio = np.flatnonzero(mio)
    def por_ranking(regla, clase, R, sr, dias, n, g):
        for d in dias:
            j = np.flatnonzero(sr < ses[d])
            i, l = extremos(R[:, j[-1]] if len(j) else np.full(len(top200), np.nan), d, n, g)
            if i is not None: op(regla, clase, i, d, l, 15, 385)
    if m in (11, 12, 1):                                                  # ganadoras y perdedoras del año, hasta el cierre de la víspera
        if m in (11, 12) and y >= 2004: R, sr = largo(car, y, m, (y - 1, 12), tk[top200]); dd = [d for d in propio[1:] if (m == 11 or ses[d] % 100 >= 10)]; por_ranking("10 PERDEDORAS_DE_DICIEMBRE", int(m == 12), R, sr, dd, 20, 1)
        elif m == 1 and (y - 2, 12) >= (2003, 9): R, sr = largo(car, y - 1, 12, (y - 2, 12), tk[top200]); por_ranking("11 REBOTE_DE_ENERO", 1, R, sr, propio[:5], 20, -1); por_ranking("11 REBOTE_DE_ENERO", 0, R, sr, propio[10:15], 20, -1)
    a = (y, m)
    for _ in range(3): a = B.anterior(*a)
    if a >= (2003, 9): R, sr = largo(car, y, m, a, tk[top200]); por_ranking("12 VIDRIERA", int(m % 3 == 0), R, sr, propio[-1:], 20, 1)
    # B. hora fija
    f = {}
    for x, u in E["apal"].items():
        if x in ix and u in ix: f[u] = f.get(u, 0) + np.nansum(X[ix[x], :n1, 3]) / n1
    con = np.zeros(N, bool); con[[ix[u] for u, k in f.items() if k >= 5e6]] = True; mv = C[:, :, J[360]] / pc - 1; fin = C[:, :, J[389]] / O[:, :, J[360]] - 1
    if con.any() and (y, m) >= (2022, 8):                                  # antes no existían: el símbolo era de otra empresa
        for c, quien in ((1, con), (0, top & ~con)):
            i, d = np.nonzero(quien[:, None] & bien & (np.abs(mv) >= .02) & mio[None]); op("13 APALANCADO_DE_UNA_ACCION", c, i, d, np.sign(mv[i, d]), 360, 389)
            i, d = np.nonzero(quien[:, None] & bien & (np.abs(mv) >= .02)); q = d + 1 < nd; i, d = i[q], d[q]; q = bien[i, d + 1]; i, d = i[q], d[q]; op("14 APALANCADO_SE_DEVUELVE", c, i, d + 1, -np.sign(np.nan_to_num(fin[i, d])), 0, 60)
    bor = [*range(0, 361, 30), 389]; r = np.stack([P(b)[top200] / O[top200][:, :, J[a]] - 1 for a, b in zip(bor[:-1], bor[1:])], 2); r = r - np.nanmean(r, 0, keepdims=True)
    sg = np.stack([pd.DataFrame(r[:, :, k].T).rolling(20, min_periods=15).mean().shift(1).to_numpy().T for k in range(13)], 2)
    for k in range(13):
        for c, kk in ((1, k), (0, k - 1 if k else 12)):                   # control: el promedio de la media hora vecina
            e = [(d, *extremos(sg[:, d, kk], d, 20, 1)) for d in propio]; e = [(d, i, l) for d, i, l in e if i is not None]
            if not e: continue
            i, l = np.concatenate([x[1] for x in e]), np.concatenate([x[2] for x in e]); d = np.repeat([x[0] for x in e], 40); op("15 MISMA_MEDIA_HORA", c, i, d, l, bor[k], bor[k + 1])
            if k in (0, 12): op("16 PRIMERA_Y_ULTIMA", c, i, d, l, bor[k], bor[k + 1])
    ds = fecha.dayofweek.to_numpy(); p = C[:, :, J[270]]; im = np.round(p / 5) * 5; z = im / p - 1; i, d = np.nonzero(gr & (p >= 50) & (p <= 1000) & (np.abs(z) >= .002) & (np.abs(z) <= .01) & mio[None]); q = ds[d] == 4; op("17 VIERNES_IMAN", 1, i[q], d[q], np.sign(z[i, d])[q], 270, 385); op("17 VIERNES_IMAN", 0, i[~q], d[~q], np.sign(z[i, d])[~q], 270, 385)
    sem = fecha.isocalendar().week.to_numpy()
    for d in propio:
        if ds[d] in (3, 4):
            k = d
            while k > 0 and sem[k - 1] == sem[d]: k -= 1
            if k > 0: x = C[top200, d, J[330]] / cl[top200, k - 1] - 1; x[sp[top200, k:d + 1].any(1)] = np.nan; i, l = extremos(x, d, 10, -1); i is None or op("18 VIERNES_GANADORAS", int(ds[d] == 4), i, d, l, 330, 385)
    ayer_min = np.c_[np.full(N, np.nan), (X[..., 1] / pc)[:, :-1]]; i, d = np.nonzero(bien & (dol >= 1e7) & (ayer_min <= .9) & (ayer_min > .3) & ~np.c_[np.zeros((N, 1), bool), sp[:, :-1]] & mio[None]); op("19 SIN_VENTA_CORTA", int((y, m) >= (2011, 3)), i, d, 1, 15, 385)
    reb = {int(ses[d]) for d in propio if (fecha[d].dayofweek == 4 and fecha[d].month % 3 == 0 and 15 <= fecha[d].day <= 21) or (fecha[d].month == 6 and fecha[d].dayofweek == 4 and fecha[d].day >= 24) or d == propio[-1]}
    for d in propio[propio + 1 < nd]:
        for c, (h0, h1) in ((1, (380, 389)), (0, (270, 279))):
            x = C[top200, d, J[h1]] / O[top200, d, J[h0]] - 1; x[sp[top200, d + 1]] = np.nan; i, l = extremos(x, d, 20, -1)
            if i is None: continue
            op("20 ULTIMOS_DIEZ_MINUTOS", c, i, d, l, 389, 15, 1)
            if c: op("21 ULTIMOS_DIEZ_EN_FECHA", int(int(ses[d]) in reb), i, d, l, 389, 15, 1)
    return pd.concat(F, ignore_index=True)


def eventos(ruta):
    E = pd.read_pickle(ruta); SES = np.unique(pd.read_csv(AQ / "SESIONES.csv").sesion.to_numpy()); n = lambda f: np.searchsorted(SES, pd.to_datetime(f).dt.strftime("%Y%m%d").astype(int))
    for k in ("div", "ipo", "sp"): E[k] = E[k].copy()
    E["div"]["s"] = n(E["div"].fecha); w = E["ipo"]; w["tk"] = w.tk.astype(str).str.strip(); w["s180"] = n(w.fecha + pd.Timedelta(days=180)); w["s25"] = n(w.fecha + pd.Timedelta(days=25)); s = E["sp"]; tv = (s.fecha.dt.dayofweek == 4) & (s.fecha.dt.month % 3 == 0) & s.fecha.dt.day.between(15, 21); s["vis"] = n(s.fecha) - (~tv).astype(int)
    return E, SES


def main():
    car = Path(sys.argv[1]); E, SES = eventos(sys.argv[2]); (car / "ops.pkl").unlink(missing_ok=True)              # si falla, la tabla no puede leer una corrida vieja
    M = [x for x in B.meses_desc() if (car / f"d_{x[0]}{x[1]:02d}.npz").exists() and (car / f"d_{B.anterior(*x)[0]}{B.anterior(*x)[1]:02d}.npz").exists()]
    if len(sys.argv) > 3: M = M[:: int(sys.argv[3])]
    with ProcessPoolExecutor(3) as p: T = pd.concat(p.map(mes, [(car, y, m, E, SES) for y, m in M]), ignore_index=True)
    assert len(sys.argv) > 3 or len(np.unique(T.fecha // 100)) == len(B.meses_desc()), "faltan meses"; T.to_pickle(car / "ops.pkl"); print(len(M), "meses", len(T), "operaciones")


if __name__ == "__main__": main()
