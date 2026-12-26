"""Tercera vuelta de IDEAS.md: siete trampas y un desapalancamiento. Uso: tercera.py MATRICES SALIDA.pkl"""
# K68: ajusta — trabaja sobre las matrices de base.py, sin escalones de contrato ni sesiones de empalme.
import itertools, pickle, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import base as B, reglas as R, segunda as S
from base import m, M0


def trampa(M, p0, d, minimo, b, hasta, sal=R.FIN, stop=0.5, tope=0.3, chico=0.15, espera=0):
    """`d` = lo que corrió (ATR) desde `p0` hasta el minuto b. Desde b, primer cruce de `p0` en contra de `d`: se sigue. Exige que en b el precio siga del lado de `d`."""
    ay = S.ayer(M); L = []; pb = M.p(b)
    for g in (1, -1):
        w = np.asarray((M.H if g > 0 else M.L)[:, b - M0:hasta - M0], float); T = g * (w - p0[:, None]) > 0; t = np.where(T.any(1), b + T.argmax(1), -9999); q = (t >= b) & (g * (pb - p0) < 0) & (g * ay <= tope); x = -g * d
        L.append(R.armar(M, q & (x >= minimo), q & (x > 0.03) & (x < min(chico, minimo * 0.6)), np.full(len(t), g), t + 1 + espera, sal, stop))
    return pd.concat(L)


def tarde(M, minimo=0.4, b="11:30", hasta="14:30", tope=0.3, stop=0.5): p0 = np.asarray(M.F[:, 570 - M0], float); return trampa(M, p0, (M.p(m(b)) - p0) / M.u, minimo, m(b), m(hasta), stop=stop, tope=tope)
def europa(M, minimo=0.25, desde="03:00", hasta="12:00", tope=0.3, stop=0.5): p0 = M.p(m(desde)); return trampa(M, p0, (M.p(570) - p0) / M.u, minimo, 570, m(hasta), stop=stop, tope=tope)
def asia(M, minimo=0.2, b="03:00", hasta="06:00", sal="11:00", tope=0.3, stop=0.5): p0 = M.p(m("18:06")); return trampa(M, p0, (M.p(m(b)) - p0) / M.u, minimo, m(b), m(hasta), m(sal), stop, tope)
def cierre(M, minimo=0.2, desde="15:00", hasta="12:00", tope=0.3, stop=0.5): p0 = M.ayer(M.p(m(desde))); return trampa(M, p0, (M.ayer(M.p(960)) - p0) / M.u, minimo, 570, m(hasta), stop=stop, tope=tope)


def semana(M, minimo=1.0, hasta="14:00", tope=0.3, stop=0.5):
    """Apertura y extremos de la semana hasta ayer; se opera desde la segunda sesión."""
    hi, lo = M.rango(M0, m("16:59")); ab = M.p(m("18:06")); ab = np.where(np.isfinite(ab), ab, np.asarray(M.F[:, 570 - M0], float)); w = M.fecha.isocalendar(); k = (w.year * 100 + w.week).to_numpy(); d = pd.DataFrame(dict(k=k, ab=ab, hi=hi, lo=lo)); g = d.groupby("k")
    p0 = g.ab.transform("first").to_numpy(); n = g.cumcount().to_numpy(); H, L = (g[c].transform(lambda x: getattr(x, f)().shift(1)).to_numpy() for c, f in (("hi", "cummax"), ("lo", "cummin"))); b = R.abre(M) - 1; p = M.p(b); x = np.where(p > p0, (H - p0) / M.u, (L - p0) / M.u)
    return trampa(M, np.where(n >= 1, p0, np.nan), x, minimo, b, m(hasta), stop=stop, tope=tope, chico=0.6)


def dato(M, veces=3.0, golpe=0.1, hasta="10:30", sal="15:55", tope=0.3, stop=0.5):
    a = m("08:30"); hi, lo = M.rango(a, a + 5); r = hi - lo; hab = M.ventana(r, 20, "median", 10); p0 = M.p(a); d = (M.p(a + 5) - p0) / M.u; hubo = r >= veces * hab
    T = trampa(M, np.where(np.abs(d) >= golpe, p0, np.nan), d, golpe, a + 5, m(hasta), m(sal), stop, tope); i = np.searchsorted(M.ses, T.fecha.to_numpy()); return T.assign(clase=np.where(hubo[i], 1, 0))


def sin_respiro(M, mov=0.5, hora="13:30", dev=0.2, tope=0.3, stop=0.5):
    a = m(hora); w = slice(570 - M0, a - M0); H, L = (pd.DataFrame(np.asarray(x[:, w], float)).ffill(axis=1).to_numpy() for x in (M.H, M.L)); p0 = np.asarray(M.F[:, 570 - M0], float); d = (M.p(a) - p0) / M.u; ay = S.ayer(M); j = 30          # el retroceso se mide desde las 10:00
    with np.errstate(all="ignore"): sube = np.nanmax((np.fmax.accumulate(H, 1) - L)[:, j:], 1) / M.u; baja = np.nanmax((H - np.fmin.accumulate(L, 1))[:, j:], 1) / M.u
    g = np.sign(d); q = (np.abs(d) >= mov) & (g * ay <= tope); x = np.where(g > 0, sube, baja); return R.armar(M, q & (x <= dev), q & (x > 0.35), g, a, R.FIN, stop)


def desapalanca(M, calma=0.3, caida=0.5, hora="11:00", tope=9.0, stop=0.5):
    c = M.p(960); v = pd.Series(np.log(c / M.ayer(c))).rolling(20, min_periods=12).std(); r = v.rolling(250, min_periods=120).rank(pct=True).shift(1).to_numpy(); d = (M.p(m(hora)) - M.ayer(c)) / M.u; q = (d <= -caida) & (-S.ayer(M) <= tope); return R.armar(M, q & (r <= calma), q & (r >= 0.6), np.full(len(d), -1.0), m(hora), R.FIN, stop)


G = dict(tope=(0.0, 0.3, 0.6)); I = B.INDICES
V3 = dict(TARDE_ATRAPADA=(tarde, I, dict(**G, minimo=(0.3, 0.4, 0.55), b=("11:00", "11:30", "12:30"))),
          EUROPA_ATRAPADA=(europa, I, dict(**G, minimo=(0.15, 0.25, 0.4), desde=("02:00", "03:00", "04:00"))),
          ASIA_ATRAPADA=(asia, ("6E", "6B", "6J", "GC", "SI"), dict(**G, minimo=(0.15, 0.2, 0.3), sal=("08:20", "11:00", "15:55"))),
          CIERRE_ATRAPADO=(cierre, I, dict(**G, minimo=(0.12, 0.2, 0.3), desde=("14:30", "15:00", "15:30"))),
          SEMANA_ATRAPADA=(semana, B.TODOS, dict(**G, minimo=(0.7, 1.0, 1.5), hasta=("11:00", "14:00", "15:00"))),
          DATO_ATRAPADO=(dato, (*I, *B.BONOS, *B.DIVISAS, "GC", "SI"), dict(golpe=(0.07, 0.1, 0.15), veces=(2.0, 3.0, 5.0), hasta=("09:30", "10:30", "12:00"))),
          SIN_RESPIRO=(sin_respiro, I, dict(**G, mov=(0.4, 0.5, 0.7), hora=("12:30", "13:30", "14:30"), dev=(0.15, 0.2, 0.3))),
          DESAPALANCAMIENTO=(desapalanca, I, dict(calma=(0.2, 0.3, 0.4), caida=(0.35, 0.5, 0.7), hora=("10:30", "11:00", "13:00"))))


def celdas(n): g = V3[n][2]; return [{}] + [dict(zip(g, v)) for v in itertools.product(*g.values())]


def tarea(x):
    s, L = x; M = R.mk(s); return [(n, pd.concat([V3[n][0](M, **c).assign(celda=k) for k, c in enumerate(celdas(n))])) for n in L]


if __name__ == "__main__":
    A = {n: [] for n in V3}
    with Pool(4) as p:
        for r in p.imap_unordered(tarea, [(s, [n for n in V3 if s in V3[n][1]]) for s in B.TODOS if s != "EMD"], chunksize=1):
            for n, T in r: A[n].append(T)
    A = {n: pd.concat(L, ignore_index=True) for n, L in A.items()}
    for T in A.values(): T["hoy"] = T.sym.map(T[T.fecha >= 20230101].groupby("sym").costo.median()).fillna(T.costo)
    pickle.dump(A, open(sys.argv[2], "wb")); pd.set_option("display.width", 330); print(B.tabla([dict(regla=n, **S.fila(T[T.celda == 0])) for n, T in A.items()])); F = []
    for n, T in A.items():
        k = pd.DataFrame([dict(c=str(list(c.values())), **S.fila(T[T.celda == j])) if j else {} for j, c in enumerate(celdas(n))]).iloc[1:]; k = k[k.n >= 60]
        if len(k): F.append(dict(regla=n, celdas=len(celdas(n)) - 1, medidas=len(k), bruto_pos=(k.bruto > 0).mean(), med_bruto=k.bruto.median(), gana_ctrl=(k.t_dif > 0).mean(), neto_pos=(k.neto > 0).mean(), med_neto=k.neto.median(), med_hoy=k.hoy.median(), dos_mitades=((k.impar > 0) & (k.par > 0)).mean(), mejor=k.sort_values("neto").c.iloc[-1], mejor_neto=k.neto.max(), mejor_t=k.t_b.max()))
    print("\nVecinas"); print(B.tabla(F))
