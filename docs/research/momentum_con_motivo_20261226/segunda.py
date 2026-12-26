"""Segunda vuelta de IDEAS.md: las reglas que resistieron más nuevas, todas con «movimiento fresco». Uso: segunda.py MATRICES SALIDA.pkl"""
# K68: ajusta — trabaja sobre las matrices de base.py, sin escalones de contrato; las de varios días usan esas mismas series.
import itertools, pickle, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import base as B, contextos as X, reglas as R
from base import m, M0
from edgelab.holdout import a5_bloque


def ayer(M): c = M.p(960); return (M.ayer(c) - M.ayer(c, 2)) / M.u


def rotular(M, T, pred):
    """Vuelve a poner la clase: 1 si cumple `pred`, 0 si no. `T` trae sólo operaciones con el motivo base."""
    T = T[T.clase == 1].reset_index(drop=True); i = np.searchsorted(M.ses, T.fecha.to_numpy()); f = T.lado.to_numpy() * ayer(M)[i]; return T.assign(clase=np.where(np.isfinite(f), pred(f, T, i).astype(int), -1)).query("clase>=0")


def fresca(regla, tope=0.3, **k):
    def f(M, tope=tope, **o): return rotular(M, R.REGLAS[regla][0](M, **{**k, **o}), lambda f, T, i: f <= tope)
    return f


def cierre_confirmado(M, vix=0.7, ent="14:30", corte=0.5, pares=True):
    T = R.cierre_apalancados(M, ent=ent, corte=corte); T = T[T.clase == 1].reset_index(drop=True); i = np.searchsorted(M.ses, T.fecha.to_numpy()); Z = X.razones(M.sym, i, T.ent.to_numpy(int), T.lado.to_numpy())
    v = X.Q._cboe().vix_close; alto = X._vispera(M, v.rolling(250, min_periods=120).rank(pct=True))[i] > vix; return T.assign(clase=(alto & (Z.pares_confirman.to_numpy() | (not pares))).astype(int))


def envolvente(M, mov=0.5, hasta="14:00", stop=0.5):
    d = ayer(M); hi, lo = M.rango(M0, m("16:59")); S = []
    for g in (1, -1):
        niv = M.ayer(hi if g > 0 else lo); t = R.cruce(M, niv, g, R.abre(M), m(hasta)); S.append(R.armar(M, (t > -9999) & (-g * d >= mov), (t > -9999) & (np.abs(d) < 0.2), np.full(len(t), g), t + 1, R.FIN, stop))
    return pd.concat(S)


def iman(M, cerca=0.3, edad=5, hora=("10:00", "11:00", "12:30"), stop=0.5, tope=0.3):
    S = []; hechas = np.zeros(len(M.ses), bool); d = ayer(M)
    for h in hora:
        a = m(h); p = M.p(a); hh, ll = M.rango(M0, a); mov = (p - M.ayer(M.p(960))) / M.u
        for g in (1, -1):
            niv, ed, _ = R._extremo(M, 20, g); f = g * (niv - p) / M.u; q = (g * mov >= 0.2) & ((p - ll if g > 0 else hh - p) / (hh - ll) > 0.8) & (g * d <= tope) & ~hechas; act = q & (f > 0) & (f < cerca) & (ed >= edad); S.append(R.armar(M, act, q & (f > 0.6), np.full(len(p), g), a, R.FIN, stop)); hechas |= act
    return pd.concat(S)


def rebote_fallido(M, caida=0.5, rango=30, hasta="13:00", stop=0.5):
    d = ayer(M); a = 570 + rango; hi, lo = M.rango(570, a); sube = (M.p(a) - M.F[:, 570 - M0]) > 0; S = []
    for g in (-1, 1):
        w = np.asarray((M.H if g > 0 else M.L)[:, a - M0:m(hasta) - M0], float); n = hi if g > 0 else lo; T = g * (w - n[:, None]) > 0; t = np.where(T.any(1), a + T.argmax(1), -9999); q = (t > 0) & (sube if g < 0 else ~sube)
        S.append(R.armar(M, q & (g * d >= caida), q & (np.abs(d) < 0.2), np.full(len(t), g), t + 1, R.FIN, stop))
    return pd.concat(S)


def atrapada_materias(M, noche=0.3, hasta="11:00", tope=0.3, stop=0.5):
    a = m("08:20"); d = (M.p(a) - M.ayer(M.p(960))) / M.u; niv = M.p(m("18:06")); S = []
    for g in (1, -1):
        w = np.asarray((M.H if g > 0 else M.L)[:, a - M0:m(hasta) - M0], float); T = g * (w - niv[:, None]) > 0; t = np.where(T.any(1), a + T.argmax(1), -9999); q = t > a; S.append(R.armar(M, q & (-g * d >= noche), np.zeros(len(t), bool), np.full(len(t), g), t + 1, R.FIN, stop))
    return rotular(M, pd.concat(S), lambda f, T, i: f <= tope)


def varios_dias(M, dias=2, edad=5, tope=0.3, stop=1.0, viejas=5):
    """Entra igual que STOPS y sale a las 15:55 de `dias` sesiones después; stop revisado vela a vela; todo dentro de un tramo DESC sin empalme raro."""
    T = pd.concat([R.stops_viejos(M, 20, edad)]).reset_index(drop=True); i = np.searchsorted(M.ses, T.fecha.to_numpy()); f = T.lado.to_numpy() * ayer(M)[i]; T["clase"] = np.where(T.clase == 1, np.where(f <= tope, 1, -1), 0); br, ok, sal = np.full(len(T), np.nan), np.zeros(len(T), bool), np.zeros(len(T))
    for k, (r, c, g, e, pe, u) in enumerate(zip(i, T.clase, T.lado, T.ent.astype(int), T.pe, T.u)):
        if c < 0 or r + dias >= len(M.ses) or not M.cont[r + 1:r + dias + 1].all() or any(a5_bloque(int(x)) != "DESC" for x in M.ses[r:r + dias + 1]): continue
        st = pe - g * stop * u; px = np.nan
        for j in range(dias + 1):
            a, b = (e - M0) if j == 0 else 0, (955 - M0) if j == dias else B.Q.COLUMNAS_MIN; o, x = np.asarray(M.O[r + j, a:b], float), np.asarray((M.L if g > 0 else M.H)[r + j, a:b], float); q = g * (x - st) <= 0
            if q.any(): z = q.argmax(); px = st if g * (o[z] - st) > 0 or (j == 0 and z == 0) else o[z]; break
        if not np.isfinite(px): px = M.p(955)[r + dias] if j == dias else np.nan
        br[k] = g * (px - pe) / u; ok[k] = np.isfinite(px)
    return T.assign(bruto=br)[ok & (T.clase >= 0)]


GRANDES = tuple(s for s in B.TODOS if s != "NKD"); G = dict(tope=(0.0, 0.3, 0.6))
V2 = dict(STOPS_FRESCOS=(fresca("STOPS_VIEJOS", n=20, edad=5), B.TODOS, dict(**G, edad=(3, 5, 10), n=(15, 20, 30))),
          ACUERDO_FRESCO=(fresca("ACUERDO_DE_CLASES", minimo=0.4, votos=2), B.INDICES, dict(**G, minimo=(0.3, 0.4, 0.5), hora=("09:45", "10:00", "10:30"))),
          NOCHE_ATRAPADA_FRESCA=(fresca("NOCHE_ATRAPADA", noche=0.3, nivel="apertura"), B.INDICES, dict(**G, noche=(0.2, 0.3, 0.45), hasta=("10:30", "12:00", "14:00"))),
          CIERRE_CONFIRMADO=(cierre_confirmado, B.INDICES, dict(vix=(0.5, 0.7, 0.8), ent=("14:30", "15:00", "15:30"), corte=(0.33, 0.5, 0.67))),
          COBERTURA_FRESCA=(fresca("COBERTURA_DIARIA", ent="08:00"), B.DIVISAS, dict(**G, minimo=(0.3, 0.5, 0.8), sal=("10:30", "11:00", "12:00"))),
          SQUEEZE_FRESCO=(fresca("SQUEEZE_COT", n=20, corte=0.2), R.COTM, dict(**G, n=(10, 20, 30), corte=(0.1, 0.2, 0.3))),
          ENVOLVENTE=(envolvente, B.TODOS, dict(mov=(0.3, 0.5, 0.8), hasta=("11:00", "14:00"), stop=(0.3, 0.5, 0.8))),
          IMAN_DE_STOPS=(iman, B.TODOS, dict(cerca=(0.2, 0.3, 0.45), edad=(3, 5, 10), tope=(0.0, 0.3, 0.6))),
          REBOTE_FALLIDO=(rebote_fallido, B.INDICES, dict(caida=(0.3, 0.5, 0.8), rango=(15, 30, 60), hasta=("11:00", "13:00"))),
          ATRAPADA_MATERIAS=(atrapada_materias, (*B.METALES, *B.ENERGIA, *B.BONOS, *B.DIVISAS), dict(**G, noche=(0.2, 0.3, 0.45), hasta=("10:00", "11:00", "13:00"))),
          STOPS_VARIOS_DIAS=(varios_dias, B.TODOS, dict(dias=(1, 2, 3, 5), stop=(0.7, 1.0, 1.5))))


def tarea(x):
    n, s = x; f, _, g = V2[n]; M = R.mk(s); C = [{}] + [dict(zip(g, v)) for v in itertools.product(*g.values())]; return n, [f(M, **c).assign(celda=k) for k, c in enumerate(C)]


def fila(T):
    r = B.medir(T); E = T[T.clase == 1]; r["hoy"] = (E.bruto - E.hoy).mean(); q = E.fecha >= 20180000; r["hoy18"] = (E.bruto - E.hoy)[q].mean(); r["t_b18"] = B.t_dia(E.bruto[q], E.fecha[q]); return r


if __name__ == "__main__":
    A = {n: [] for n in V2}
    with Pool(4) as p:
        for n, L in p.imap_unordered(tarea, sorted([(n, s) for n in V2 for s in V2[n][1]], key=lambda t: (t[0] != "STOPS_VARIOS_DIAS", t[1])), chunksize=1): A[n] += L
    A = {n: pd.concat(L, ignore_index=True) for n, L in A.items()}
    for n in A: A[n]["hoy"] = X.costo_hoy(A[n][A[n].celda == 0]).reindex(A[n].index) if False else A[n].sym.map(A[n][A[n].fecha >= 20230101].groupby("sym").costo.median()).fillna(A[n].costo)
    pickle.dump(A, open(sys.argv[2], "wb")); pd.set_option("display.width", 330); print(B.tabla([dict(regla=n, **fila(T[T.celda == 0])) for n, T in A.items()])); F = []
    for n, T in A.items():
        g = V2[n][2]; C = [dict(zip(g, v)) for v in itertools.product(*g.values())]; k = pd.DataFrame([dict(c=str(list(c.values())), **fila(T[T.celda == j + 1])) for j, c in enumerate(C)]); k = k[k.get("bruto").notna()]
        F.append(dict(regla=n, celdas=len(C), bruto_pos=(k.bruto > 0).mean(), med_bruto=k.bruto.median(), gana_ctrl=(k.t_dif > 0).mean(), neto_pos=(k.neto > 0).mean(), med_neto=k.neto.median(), hoy_pos=(k.hoy > 0).mean(), med_hoy=k.hoy.median(), med_hoy18=k.hoy18.median(), dos_mitades=((k.impar > 0) & (k.par > 0)).mean(), mejor=k.sort_values("neto").c.iloc[-1], mejor_neto=k.neto.max()))
    print("\nVecinas"); print(B.tabla(F))
