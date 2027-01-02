"""IBS_CON_MIEDO y NOCHE_ARRIBA a fondo: señal, salida, entrada, stop, contextos y otros mercados. Sólo DESC.
Los otros bloques entran como pasado; una operación se admite por calendario (tiene que caber entera). Uso: medir.py <carpeta de trabajo>.
K68: excluye — no se opera si dentro del tope cae un cambio de contrato."""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT))
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

IDX = ("ES", "NQ", "YM", "RTY", "EMD"); OTROS = ("GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B")
BASE = {"IBS": dict(thr=.5, tope=5), "NOCHE": dict(thr=.7, tope=5)}; ENTRA = {"IBS": (976, 990), "NOCHE": (956, 976, 990)}
HORAS = (-355, -330, -300, -180, 0, 120, 180, 300, 480, 520, 571, 585, 600, 630, 720, 840)


class Mdo:
    def __init__(self, sym):
        M = self.M = S.cargar_con_pasado(sym); self.n = n = len(M.ses); self.sal = M.primera(M.O, 955, 3); self.x = S.ibs_al(M, 955, "dia"); self.ent = M.primera(M.O, -355, 3)
        self.u = {"IBS": S.ancho_sesion(M), "NOCHE": M.S.atr.to_numpy(float)}; c = S.MICRO.get(sym, sym); self.c = float(F.costo_puntos(c, "base"))
        self.corta = np.cumsum(~M.contigua | M.empalme); self.otro = np.cumsum(np.r_[False, M.bloque[1:] != M.bloque[:-1]]); self.desc = M.bloque == "DESC"
        v = S._cboe(); f = pd.to_datetime(M.ses.astype(str)); self.vol = {}
        for k in ("vix", "vxn", "vxd", "rvx", "gvz"): z = v[f"{k}_close"].dropna(); self.vol[k] = (z / z.rolling(10, min_periods=6).mean()).reindex(f).to_numpy()
        self.vix = v.vix_close.dropna().reindex(f).to_numpy(); z = v.vix_close.dropna(); self.vixc = (z / z.shift(1) - 1).reindex(f).to_numpy()
        a, o, c0 = M.primera(M.O, -355, 5), M.primera(M.O, 570, 5), M.ultimo(955, 570); self.noche, self.dia = (o - a) / self.u["NOCHE"], (c0 - o) / self.u["NOCHE"]

    def cabe(self, tope):
        fin = np.arange(self.n) + tope; e = np.minimum(fin, self.n - 1); return (fin < self.n) & (self.corta[e] == self.corta) & (self.otro[e] == self.otro) & self.desc & ~self.M.empalme, (fin < self.n) & (self.corta[e] == self.corta)

    def salidas(self, thr, tope):
        """Sesión de salida de cada día de señal: el primer cierre con IBS mayor que `thr`, o el tope."""
        s = np.full(self.n, -1)
        for j in range(1, 2 * tope + 1):
            i = np.arange(self.n - j); ok = (s[i] < 0) & np.isfinite(self.sal[i + j]) & ((self.x[i + j] > thr) | (j >= tope)); s[i[ok]] = i[ok] + j
        return s

    def elegir(self, act, thr, tope):
        """Operaciones sin encimar: días de señal y su salida; los que no caben se saltean y los de otro bloque ocupan lugar pero no se devuelven."""
        s = self.salidas(thr, tope); mio, hay = self.cabe(tope); libre = 0; out = []
        for d in np.flatnonzero(act & hay & (s >= 0) & np.isfinite(self.ent[np.minimum(np.arange(self.n) + 1, self.n - 1)])):
            if d < libre or self.M.empalme[d]: continue
            libre = s[d] + 1
            if mio[d] and self.desc[s[d]]: out.append((d, s[d]))
        return np.array(out, int).reshape(-1, 2)

    def fila(self, regla, var, d, s, pe, ps, u, **k):
        g = (ps - pe) / u; return pd.DataFrame(dict(regla=regla, var=var, mercado=self.M.sym, senal=self.M.ses[d], fecha=self.M.ses[np.minimum(d + 1, self.n - 1)], bruto=g, costo=self.c / u, R=g - self.c / u, dias=s - d, **k))


def _camino(m, d, s, a, pe, sp, tp, sig=1):
    """Recorre las velas desde la entrada (sesión d+sig, minuto a) hasta la salida: precio con stop `sp` y objetivo `tp`; con hueco, el stop sale en la apertura y si toca los dos en la misma vela cuenta el stop."""
    M = m.M; k = d + sig; j0 = a - S.M0
    for q in range(k, s + 1):
        i, f = (j0 if q == k else 0), (955 - S.M0 if q == s else S.COLUMNAS_MIN); L, H, O = M.L[q, i:f], M.H[q, i:f], M.O[q, i:f]
        A = np.flatnonzero(L <= sp + 1e-9); B = np.flatnonzero(H >= tp - 1e-9) if np.isfinite(tp) else np.zeros(0, int); ia, ib = (A[0] if len(A) else 10**6), (B[0] if len(B) else 10**6)
        if ia < 10**6 and ia <= ib: return min(sp, O[ia]) if (q, ia) != (k, 0) else sp
        if ib < 10**6: return max(tp, O[ib]) if (q, ib) != (k, 0) else tp
    return m.sal[s]


def senal(m, regla, vol="vix", ibs=.3, veces=1.1, noche=.3, dia=.3):
    if regla == "IBS": v = m.vol[vol]; return (m.x_hoy < ibs) & (v >= veces) & np.isfinite(m.u["IBS"])
    return (m.noche > noche) & (m.dia < -dia) & np.isfinite(m.u["NOCHE"])


def contextos(m, d, regla):
    M = m.M; h, l = M.rango(570, 956); c = M.ultimo(955, 570); cs = m.M.S.c.to_numpy(float); ma = pd.Series(cs); mm = lambda n: ((ma - ma.rolling(n, min_periods=n // 2).mean()) / m.u["NOCHE"]).to_numpy()
    t = pd.to_datetime(M.ses.astype(str)); p = M.primera(M.O, 840, 5); hh, ll = M.rango(S.M0, 1019); v = np.nansum(M.V[:, 570 - S.M0:955 - S.M0], 1) if M.V is not None else np.full(m.n, np.nan); rv = v / pd.Series(v).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    X = dict(rango_dia=(h - l) / m.u["NOCHE"], caida_dia=m.dia, noche=m.noche, ibs=m.x_hoy, vix=m.vix, vix_sobre_media=m.vol["vix"], vix_cambio=m.vixc, sobre_mm200=mm(200), sobre_mm20=mm(20), ret5=(ma - ma.shift(5)).to_numpy() / m.u["NOCHE"], tarde=(c - p) / m.u["NOCHE"],
             tras_cierre=(M.ultimo(1019, 570) - c) / m.u["NOCHE"], volumen=rv, dia_semana=t.dayofweek.to_numpy(float), dia_mes=t.day.to_numpy(float), bajo_minimo_ayer=(c - np.r_[np.nan, ll[:-1]]) / m.u["NOCHE"], costo_u=m.c / m.u[regla])
    return {f"X_{k}": np.asarray(z, float)[d] for k, z in X.items()}


def uno(sym):
    m = Mdo(sym); M = m.M; m.x_hoy = S.ibs_al(M, 955); out = []; ctrl = []
    es = sym in IDX
    for r in ("IBS", "NOCHE"):
        u = m.u[r]; B = BASE[r]; act = senal(m, r); T = m.elegir(act, **B); d, s = T.T
        if es:      # control: igual al motor
            f = dict(id="x", senal={"IBS": "IBS_CON_MIEDO", "NOCHE": "NOCHE_ARRIBA"}[r], mercados=[sym], ventana=["18:05", "15:55"], unidad={"IBS": "sesion20", "NOCHE": "tr20"}[r], salida_dias=dict(ibs=B["thr"], tope=5, rango="dia"))
            if sym == "EMD": f["mercados"] = ["EMD"]
            o = F.operar(M, f, detalle=True); o = o[o.clase == "EVENTO"]; mio = m.fila(r, "BASE", d, s, m.ent[d + 1], m.sal[s], u[d]); ctrl.append((r, sym, len(o), len(mio), float(np.abs(np.sort(o.R) - np.sort(mio.R)).max()) if len(o) == len(mio) else None))
        out.append(m.fila(r, "BASE", d, s, m.ent[d + 1], m.sal[s], u[d], **contextos(m, d, r)))
        # 1. señal y vol propia
        G = [dict(ibs=i, veces=v) for i in (.1, .2, .3, .4, .5, 1.01) for v in (0, 1.0, 1.05, 1.1, 1.15, 1.2, 1.3)] if r == "IBS" else [dict(noche=a, dia=b) for a in (0, .1, .2, .3, .4, .5, .7) for b in (0, .1, .2, .3, .4, .5, .7)]
        for g in G: t = m.elegir(senal(m, r, **g), **B); out.append(m.fila(r, "SENAL " + " ".join(f"{k}={v}" for k, v in g.items()), t[:, 0], t[:, 1], m.ent[t[:, 0] + 1], m.sal[t[:, 1]], u[t[:, 0]]))
        prop = {"NQ": "vxn", "YM": "vxd", "RTY": "rvx", "GC": "gvz", "SI": "gvz"}.get(sym)
        if r == "IBS" and prop:
            for v in (1.05, 1.1, 1.15): t = m.elegir(senal(m, r, vol=prop, veces=v), **B); out.append(m.fila(r, f"VOLPROPIA {v}", t[:, 0], t[:, 1], m.ent[t[:, 0] + 1], m.sal[t[:, 1]], u[t[:, 0]]))
        # 2. salida
        for thr in (.3, .5, .6, .7, .8, .9, 9):
            for tope in (1, 2, 3, 5, 8): t = m.elegir(act, thr, tope); out.append(m.fila(r, f"SALIDA ibs>{thr} tope={tope}", t[:, 0], t[:, 1], m.ent[t[:, 0] + 1], m.sal[t[:, 1]], u[t[:, 0]]))
        if not es: continue
        # 3. entrada, mismas operaciones de la base: la que no entra vale cero
        nada = lambda v, p, ok, **k: out.append(m.fila(r, v, d, s, np.where(ok, p, 0), np.where(ok, m.sal[s], 0), u[d], entro=ok).assign(costo=lambda q: q.costo * ok, R=lambda q: q.bruto - q.costo))
        e0 = m.ent[d + 1]
        for a in ENTRA[r]: p = M.primera(M.O, a, 3)[d]; nada(f"ENTRADA mismo dia {a // 60}:{a % 60:02d}", p, np.isfinite(p))
        for a in HORAS:
            p = M.primera(M.O, a, 3)[d + 1]; ok = np.isfinite(p); n = f"{a % 1440 // 60:02d}:{a % 60:02d}"; nada(f"ENTRADA {n}", p, ok)
            if a in (120, 180, 571, 600): nada(f"ENTRADA {n} si viene abajo", p, ok & (p < e0)); nada(f"ENTRADA {n} si viene arriba", p, ok & (p > e0))
        for q in (.05, .1, .15, .2, .3, .5):
            for fin, nf in ((180, "03:00"), (570, "09:30"), (955, "15:55")):
                lim = e0 - q * u[d]; Lw = M.L[d + 1][:, -355 - S.M0:fin - S.M0]; ok = (np.nan_to_num(Lw, nan=1e18) < (lim - 1e-9)[:, None]).any(1); nada(f"LIMITE {q} hasta {nf}", lim, ok)
                p = M.primera(M.O, min(fin + 1, 945), 5)[d + 1]; nada(f"LIMITE {q} o mercado {nf}", np.where(ok, lim, p), ok | np.isfinite(p))
        for q in (.1, .2, .3):      # mitad ya y mitad más abajo
            lim = e0 - q * u[d]; ok = (np.nan_to_num(M.L[d + 1][:, -355 - S.M0:955 - S.M0], nan=1e18) < (lim - 1e-9)[:, None]).any(1); g = .5 * (m.sal[s] - e0) / u[d] + .5 * ok * (m.sal[s] - lim) / u[d]; k = m.c / u[d] * (.5 + .5 * ok)
            out.append(m.fila(r, f"MITAD y mitad {q} abajo", d, s, e0, m.sal[s], u[d]).assign(bruto=g, costo=k, R=g - k))
        # 4. stop y objetivo
        for sp in (.5, .75, 1, 1.5, 2, 3): out.append(m.fila(r, f"STOP {sp}", d, s, e0, np.array([_camino(m, a, b, -355, e, e - sp * w, np.inf) for a, b, e, w in zip(d, s, e0, u[d])]), u[d]))
        for tp in (.5, 1, 1.5, 2, 3): out.append(m.fila(r, f"OBJETIVO {tp}", d, s, e0, np.array([_camino(m, a, b, -355, e, -np.inf, e + tp * w) for a, b, e, w in zip(d, s, e0, u[d])]), u[d]))
    # 5. espejo: vender noche abajo y dia arriba; vender IBS alto con calma
    esp = m.x.copy(); m.x = 1 - m.x
    for r, a in (("NOCHE", (m.noche < -.3) & (m.dia > .3) & np.isfinite(m.u["NOCHE"])), ("IBS", (m.x_hoy > .7) & (m.vol["vix"] <= .9) & np.isfinite(m.u["IBS"]))):
        t = m.elegir(a, **BASE[r]); d, s = t.T; q = m.fila(r, "ESPEJO vende", d, s, m.sal[s], m.ent[d + 1], m.u[r][d]); out.append(q)
    m.x = esp
    if es:      # placebo: la misma operación todos los días sin señal
        for r in ("IBS", "NOCHE"):
            s = m.salidas(**BASE[r]); mio, _ = m.cabe(5); d = np.flatnonzero(mio & ~senal(m, r) & np.isfinite(m.u[r]) & (s >= 0)); d = d[(d + 1 < m.n)]; d = d[m.desc[s[d]] & np.isfinite(m.ent[d + 1])]; out.append(m.fila(r, "SIN SENAL", d, s[d], m.ent[d + 1], m.sal[s[d]], m.u[r][d], **contextos(m, d, r)))
    return pd.concat(out, ignore_index=True), ctrl


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: Z = list(ex.map(uno, IDX + OTROS))
    print("control (regla, mercado, ops motor, ops acá, diferencia máxima)"); [print(c) for z in Z for c in z[1]]
    T = pd.concat([z[0] for z in Z], ignore_index=True); T.to_pickle(Path(sys.argv[1]) / "im.pkl"); print(len(T), T["var"].nunique(), "variantes")
