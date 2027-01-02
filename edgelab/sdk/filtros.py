"""Los indicadores de Nico como filtro: qué había alrededor del precio, y de qué lado, en el instante de entrar.

`rasgos(M, T)` agrega a una tabla de operaciones (ses, m_ent, p_ent, lado, u) una columna por indicador y lógica. Nada usa velas desde la de entrada en
adelante (`tests/test_filtros.py`). Todo se mide a favor de la operación y en unidades `u` (rango medio de sesión). Nombres: `CONJUNTO:lógica`.
Las zonas hechas con ticks salen de `data/zonas_ticks` (NQ, ES y YM, desde agosto de 2025); si faltan, sus columnas no aparecen.
`falsas`: las mismas lógicas de zonas miradas desde otro precio; un filtro de zonas que no les gane no usa la zona.
`examinar(X, y, dia)`: t por día de cada columna y el máximo que da el azar al mirar tantas. `comparar_filtros`: la tabla completa por grupo de reglas.
Por consola: `python -m edgelab filtros ID`, para cualquier estrategia con operaciones de referencia en `docs/estrategias`."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

from edgelab.sdk.datos import raiz_datos
from edgelab.sdk.senales import M0, Mercado, _cboe, _de_la_vispera, ancho_sesion

VIDA = 4140                                                                   # velas de un minuto: tres sesiones
CORRIDAS = (-0.61, -0.37, 0.37, 0.61)                                         # en unidades: desde dónde miran las zonas falsas
LOGICAS = ("libre", "libre_contra", "apoyo", "apoyo_favor", "cuantas_adelante", "cuantas_atras", "balance", "nacidas_60", "sesgo_120", "adentro")


# ---------------------------------------------------------------------------------------------------------------- velas en fila y zonas
class Fila:
    """Las velas de un minuto con precio, una atrás de otra; `tramo` cambia donde falta una sesión o cambia el contrato."""
    def __init__(self, M: Mercado):
        ok = np.isfinite(M.C); self.i, self.j = np.nonzero(ok); self.O, self.H, self.L, self.C = (X[ok] for X in (M.O, M.H, M.L, M.C)); self.V = np.nan_to_num(M.V[ok]) if M.V is not None else np.zeros(ok.sum())
        self.pos = np.full(M.C.shape, -1, np.int64); self.pos[ok] = np.arange(ok.sum()); self.tramo = np.cumsum(~M.contigua | M.empalme)[self.i]

    def juntar(self, n: int):
        """Velas de `n` minutos (o, h, l, c, tramo) y la posición de su último minuto: recién ahí se conocen."""
        k = self.i * 10000 + self.j // n; a = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); b = np.r_[a[1:], len(k)] - 1
        return self.O[a], np.maximum.reduceat(self.H, a), np.minimum.reduceat(self.L, a), self.C[b], self.tramo[a], b


def lux(o, h, l, c, tramo, fin, fvg: bool = False):
    """Zonas OG y VI de LUX-IMB (como `areas_expansion.detect`), o los huecos de tres velas: (nace, piso, techo, lado)."""
    p = lambda x, k=1: np.r_[np.full(k, np.nan), x[:-k]]; mismo = p(tramo, 2 if fvg else 1) == tramo; out = []
    with np.errstate(invalid="ignore"):
        if fvg: casos = [(l > p(h, 2), p(h, 2), l, 1), (h < p(l, 2), h, p(l, 2), -1)]
        else:
            o1, h1, l1, c1 = p(o), p(h), p(l), p(c); a, b = np.minimum(c, o), np.maximum(c1, o1); d, e = np.minimum(c1, o1), np.maximum(c, o)
            casos = [((o > c1) & (h1 > l) & (c > c1) & (o > o1) & (h1 < a), b, a, 1), ((o < c1) & (l1 < h) & (c < c1) & (o < o1) & (l1 > e), e, d, -1), (l > h1, np.minimum(a, b), np.maximum(a, b), 1), (h < l1, np.minimum(d, e), np.maximum(d, e), -1)]
        for si, lo, hi, s in casos: k = np.flatnonzero(si & mismo); out.append(np.c_[fin[k], np.minimum(lo[k], hi[k]), np.maximum(lo[k], hi[k]), np.full(len(k), s)])
    return np.concatenate(out)


@njit(cache=True)
def _pivotes(h, l, tramo, fin, izq, der, tol, iguales):
    """Máximos y mínimos locales, conocidos `der` velas después. `iguales`: sólo dos seguidos del mismo tipo a menos de `tol` (EQH y EQL)."""
    out = []; ult = [-1, -1]; px = [0.0, 0.0]
    for i in range(izq, len(h) - der):
        if tramo[i - izq] != tramo[i + der]: continue
        for t in range(2):
            x = h if t == 0 else l; s = 1.0 if t == 0 else -1.0; ok = True
            for d in range(1, izq + 1):
                if s * x[i] < s * x[i - d]: ok = False; break
            if ok:
                for d in range(1, der + 1):
                    if s * x[i] <= s * x[i + d]: ok = False; break
            if not ok: continue
            if not iguales: out.append((float(fin[i + der]), x[i], x[i], -s))
            elif ult[t] >= 0 and i - ult[t] <= 200 and tramo[ult[t]] == tramo[i] and abs(x[i] - px[t]) <= tol[i]: out.append((float(fin[i + der]), min(x[i], px[t]), max(x[i], px[t]), -s))
            ult[t] = i; px[t] = x[i]
    return out


@njit(cache=True)
def _muere(nace, lo, hi, lado, H, L, tramo, modo, vida):
    """Vela en que termina la zona. Modo 0: la toca el precio; 1: el precio pasa su borde lejano (barrida); 2: sólo por edad."""
    n = len(H); f = np.empty(len(nace), np.int64)
    for z in range(len(nace)):
        k = nace[z] + 1; tope = min(n, nace[z] + vida)
        while k < tope and tramo[k] == tramo[nace[z]]:
            if modo == 0 and L[k] <= hi[z] and H[k] >= lo[z]: break
            if modo == 1 and (H[k] > hi[z] if lado[z] < 0 else L[k] < lo[z]): break
            k += 1
        f[z] = k
    return f


@njit(cache=True)
def _mirar(e, s, p, u, nace, muere, lo, hi, lado, tramo, vida):
    """Las diez lógicas para cada operación: sólo cuentan las zonas nacidas antes de la vela de entrada y vivas hasta la anterior."""
    R = np.full((len(e), 10), np.nan)
    for t in range(len(e)):
        a = np.searchsorted(nace, e[t] - vida); b = np.searchsorted(nace, e[t]); lib = lic = apo = apf = 2.0; na = nb = n60 = 0; fav = con = 0; den = 0.0
        for z in range(a, b):
            if tramo[nace[z]] != tramo[e[t]]: continue
            g = lado[z] * s[t]
            if nace[z] >= e[t] - 60: n60 += 1
            if nace[z] >= e[t] - 120: fav += g > 0; con += g < 0
            if muere[z] < e[t]: continue
            cerca, lejos = ((lo[z] - p[t]), (p[t] - hi[z])) if s[t] > 0 else ((p[t] - hi[z]), (lo[z] - p[t])); cerca /= u[t]; lejos /= u[t]
            if cerca > 0:
                lib = min(lib, cerca); na += cerca <= 0.5
                if g < 0: lic = min(lic, cerca)
            elif lejos > 0:
                apo = min(apo, lejos); nb += lejos <= 0.5
                if g > 0: apf = min(apf, lejos)
            else: den = 1.0
        for k, x in enumerate((lib, lic, apo, apf, float(na), float(nb), (nb - na) / (nb + na + 1.0), float(n60), (fav - con) / (fav + con + 1.0), den)): R[t, k] = x
    return R


def conjuntos(M: Mercado, F: Fila, u: np.ndarray) -> dict[str, tuple[np.ndarray, int]]:
    """Todas las zonas del mercado: nombre -> (nace, piso, techo, lado) y cómo mueren."""
    out: dict[str, tuple[np.ndarray, int]] = {}
    for n in (1, 5, 15, 60):
        B = F.juntar(n); out[f"LUX_M{n}"] = (lux(*B), 0)
        if n > 1: out[f"FVG_M{n}"] = (lux(*B, fvg=True), 0)
    for n, eq, nom in ((5, True, "IGUALES_M5"), (15, True, "IGUALES_M15"), (15, False, "PIVOTES_M15"), (60, False, "PIVOTES_M60")):
        o, h, l, c, tr, fin = F.juntar(n); z = _pivotes(h, l, tr, fin, 3, 3, 0.03 * np.nan_to_num(u[F.i[fin]]), eq); out[nom] = (np.array(z).reshape(-1, 4), 1)
    base = raiz_datos() / "zonas_ticks"; t0 = None
    for nom, modo in (("BT2", 0), ("AVCL", 0), ("AVZP2", 0), ("AVZRG", 0), ("HFTNQ", 0), ("HFT2", 0), ("HFT2_TODAS", 2)):
        f = sorted(base.glob(f"ZONAS_{nom.split('_')[0]}_{M.sym}*.parquet"))
        if not f: continue
        Z = pd.concat([pd.read_parquet(x) for x in f]); t = Z.t_ns.to_numpy(np.int64)
        if "t_decidida_ns" in Z: t = np.maximum(t, Z.t_decidida_ns.to_numpy(np.int64)); Z, t = Z[Z.t_decidida_ns > 0], t[Z.t_decidida_ns.to_numpy() > 0]
        k = _posicion(M, F, t); ok = k >= 0; lado = Z.lado.to_numpy(float) if "lado" in Z else np.zeros(len(Z)); out[nom] = (np.c_[k, Z.lo, Z.hi, lado][ok], modo)
    return out


def _celda(M: Mercado, t_ns: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Fila y columna de cada instante UTC en la grilla del mercado; −1 si esa sesión no está cargada."""
    x = pd.DatetimeIndex(pd.to_datetime(t_ns, utc=True)).tz_convert("America/New_York").tz_localize(None) - pd.Timedelta(minutes=M0); s = (x.year * 10000 + x.month * 100 + x.day).to_numpy(); j = (x.hour * 60 + x.minute).to_numpy()
    i = np.minimum(np.searchsorted(M.ses, s), len(M.ses) - 1); return np.where((M.ses[i] == s) & (j < M.C.shape[1]), i, -1), j


def _posicion(M: Mercado, F: Fila, t_ns: np.ndarray) -> np.ndarray:
    """Última vela con precio que empezó antes o en el minuto del instante; la zona sirve recién para entrar en una vela posterior."""
    i, j = _celda(M, t_ns); ult = np.maximum.accumulate(F.pos, axis=1); return np.where(i >= 0, ult[i, np.minimum(j, F.pos.shape[1] - 1)], -1)


# ---------------------------------------------------------------------------------------------------------------- lo que no son zonas
def _acum(X: np.ndarray) -> np.ndarray: return np.c_[np.zeros(len(X)), np.nancumsum(np.nan_to_num(X), 1)]


def _habitual(X: np.ndarray, n: int = 20) -> np.ndarray: return pd.DataFrame(X).rolling(n, min_periods=10).mean().shift(1).to_numpy()


def corrimiento(M: Mercado) -> np.ndarray:
    """Salto acumulado por cambios de contrato: `precio − corrimiento` es una serie sin escalones (K68: ajusta). Sale de `c_crudo − c` de la tabla de sesiones; si no está, toma el hueco entre
    el último precio de la sesión anterior y la primera vela del contrato nuevo, a la hora que sea."""
    if {"c", "c_crudo"} <= set(M.S.columns): return (M.S.c_crudo - M.S.c).to_numpy(float)
    ok = np.isfinite(M.O); a = np.where(ok.any(1), M.O[np.arange(len(ok)), ok.argmax(1)], np.nan); return np.cumsum(np.where(M.empalme, np.nan_to_num(a - M.previo(M.ultimo(1019))), 0.0))


def _flujo(M: Mercado, i, j, s, u, p) -> dict[str, np.ndarray]:
    """VWAP, impulso, volumen, compresión, perfil de ayer y contexto. `j` es la columna de la vela de entrada y `p` el precio de entrada: de las velas se usa hasta `j − 1`."""
    C = pd.DataFrame(M.C).ffill(axis=1).to_numpy(); V = np.nan_to_num(M.V) if M.V is not None else np.zeros(C.shape); aV = _acum(V); tp = (M.H + M.L + M.C) / 3; aP = _acum(tp * V); nueva = j < 1; k = np.maximum(j - 1, 0); R = {}      # en la primera vela de la sesión no hay anterior: lo que la necesita queda vacío
    atras = lambda n: C[i, np.maximum(k - n, 0)]; hi, lo = (np.nan_to_num(f.accumulate(np.where(np.isfinite(X), X, z), axis=1), posinf=np.nan, neginf=np.nan)[i, k] for f, X, z in ((np.maximum, M.H, -np.inf), (np.minimum, M.L, np.inf)))
    ayer = lambda x: np.where(M.empalme, np.nan, M.previo(x))                                        # K68: en la sesión del empalme ayer es otro contrato
    with np.errstate(invalid="ignore", divide="ignore"):
        R["PRECIO:vwap"] = s * (p - aP[i, j] / aV[i, j]) / u; r0 = 570 - M0; dia = j > r0 + 5
        R["PRECIO:vwap_contado"] = np.where(dia, s * (p - (aP[i, j] - aP[i, r0]) / (aV[i, j] - aV[i, r0])) / u, np.nan)
        for n in (5, 15, 60, 180): R[f"PRECIO:impulso_{n}"] = np.where(k >= n, s * (p - atras(n)) / u, np.nan)
        R["PRECIO:lugar_en_el_rango"] = s * ((p - lo) / (hi - lo) - 0.5); R["PRECIO:rango_gastado"] = (hi - lo) / u; R["PRECIO:falta_al_extremo"] = np.where(s > 0, hi - p, p - lo) / u
        d = _acum(np.abs(np.diff(C, axis=1, prepend=np.nan)))
        for n in (30, 120): R[f"IMPULSO_LIMPIO:eficiencia_{n}"] = np.where(k >= n, s * (p - atras(n)) / (d[i, j] - d[i, j - n]), np.nan)
        v30 = aV[:, 30:] - aV[:, :-30]; v30 = np.c_[np.full((len(C), 29), np.nan), v30]; med = _habitual(v30)                 # v30[:, k] = volumen de las 30 velas hasta k
        R["VOLUMEN:relativo_30"] = np.log(v30[i, k] / med[i, k]); dv = _habitual(aV); R["VOLUMEN:relativo_sesion"] = np.log(aV[i, j] / dv[i, j])
        hh, ll = (pd.DataFrame(X).T.rolling(30, min_periods=5).agg(f).T.to_numpy() for X, f in ((M.H, "max"), (M.L, "min"))); a30 = hh - ll; ra = a30[i, k] / _habitual(a30)[i, k]
        R["PRECIO:compresion_30"] = np.log(ra); R["VOLUMEN:esfuerzo_sin_avance"] = R["VOLUMEN:relativo_30"] - np.log(ra); R["VOLUMEN:esfuerzo_a_favor"] = R["VOLUMEN:esfuerzo_sin_avance"] * np.sign(R["PRECIO:impulso_15"])
        v5 = np.stack([V[i, np.maximum(k - q, 0)] for q in range(5)]).max(0); R["VOLUMEN:climax_5"] = np.log1p(v5 / np.maximum((aV[i, j] - aV[i, np.maximum(j - 60, 0)]) / 60, 1))
        ap, ci = M.primera(M.O, 571, 5), M.ultimo(955); H, L = M.rango(M0, 1019); PH, PL, PC = (ayer(x) for x in (H, L, ci)); a0 = M.primera(M.O, M0, 30)
        R["AYER:hueco_sesion"] = s * (a0 - PC)[i] / u; R["AYER:falta_al_extremo_de_ayer"] = np.where(s > 0, PH[i] - p, p - PL[i]) / u; R["AYER:lugar_en_ayer"] = s * ((p - PL[i]) / (PH - PL)[i] - 0.5); R["AYER:retorno"] = s * ayer(ci - ap)[i] / u
        R["AYER:cierre_en_el_rango"] = s * (ayer((ci - L) / (H - L))[i] - 0.5); poc, vl, vh = _perfil(M, V); poc, vl, vh = ayer(poc), ayer(vl), ayer(vh)
        R["PERFIL:poc_de_ayer"] = s * (p - poc[i]) / u; R["PERFIL:falta_al_borde_del_area"] = np.where(s > 0, vh[i] - p, p - vl[i]) / u; R["PERFIL:fuera_del_area"] = np.where(p > vh[i], s, np.where(p < vl[i], -s, 0.0)) + 0 * poc[i]
        x = pd.Series(ci - corrimiento(M)); m = x.rolling(20, min_periods=15).mean().to_numpy(); R["CONTEXTO:tendencia_20"] = s * M.previo(x.to_numpy() - m)[i] / u; w = pd.Series(ancho_sesion(M) / M.previo(ci)); R["CONTEXTO:volatilidad_propia"] = w.rolling(250, min_periods=100).rank(pct=True).to_numpy()[i]
        q = _cboe().vix_close; R["CONTEXTO:vix"] = _de_la_vispera(M, q)[i]; R["CONTEXTO:salto_del_vix"] = np.log(_de_la_vispera(M, q) / _de_la_vispera(M, q.rolling(10).mean()))[i]
        R["HORA:minuto"] = (j + M0).astype(float)
    return {n: x if n.split(":")[0] in ("AYER", "PERFIL", "CONTEXTO", "HORA") else np.where(nueva, np.nan, x) for n, x in R.items()}


def _perfil(M: Mercado, V: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Precio más operado y área del 70 % de cada sesión, con cincuenta escalones por rango."""
    n = len(M.C); P = np.full((3, n), np.nan)
    for i in range(n):
        ok = np.isfinite(M.C[i]); x, v = M.C[i][ok], V[i][ok]
        if len(x) < 300 or x.max() <= x.min() or v.sum() <= 0: continue
        h, b = np.histogram(x, 50, weights=v); c = (b[1:] + b[:-1]) / 2; k = int(h.argmax()); a = z = k; s = h[k]
        while s < 0.7 * h.sum():
            ab, ar = h[a - 1] if a else -1.0, h[z + 1] if z < 49 else -1.0
            if ar >= ab: z += 1; s += ar
            else: a -= 1; s += ab
        P[:, i] = c[k], b[a], b[z + 1]
    return P[0], P[1], P[2]


def _delta(M: Mercado, i, j, s, u) -> dict[str, np.ndarray]:
    """Compras menos ventas agresivas por minuto y absorciones de BigTrap2, si están los agregados de ticks."""
    base = raiz_datos() / "zonas_ticks"; f = base / f"{M.sym}__60s.parquet"; R: dict[str, np.ndarray] = {}
    if not f.exists(): return R
    d = pd.read_parquet(f, columns=["bucket_utc_ns", "volume", "trades", "signed_volume"]); a, b = _celda(M, d.bucket_utc_ns.to_numpy()); ok = a >= 0; X = {c: np.full(M.C.shape, np.nan) for c in ("volume", "trades", "signed_volume")}
    for c in X: X[c][a[ok], b[ok]] = d[c].to_numpy(float)[ok]
    hay = np.isfinite(X["volume"]).sum(1) > 300; v, n, g = (_acum(X[c]) for c in ("volume", "trades", "signed_volume")); C = pd.DataFrame(M.C).ffill(axis=1).to_numpy(); q = lambda A, m: A[i, j] - A[i, np.maximum(j - m, 0)]; vacio = ~hay[i]
    with np.errstate(invalid="ignore", divide="ignore"):
        for m in (5, 15, 60, 1380): R[f"DELTA:{'sesion' if m == 1380 else m}"] = s * q(g, m) / q(v, m)
        for m in (15, 60): mov = s * (C[i, j - 1] - C[i, np.maximum(j - 1 - m, 0)]) / u; R[f"DELTA:divergencia_{m}"] = R[f"DELTA:{m}"] / 0.05 - mov / 0.18; R[f"DELTA:absorcion_en_contra_{m}"] = np.where(R[f"DELTA:{m}"] < 0, -R[f"DELTA:{m}"], 0) / (0.05 + np.abs(mov))
        t30 = q(v, 30) / q(n, 30); R["DELTA:tamano_30"] = np.log(t30 / (v[i, j] / n[i, j]))
    e = base / "bt2a_nq_creation_events.parquet"
    if M.sym == "NQ" and e.exists():
        z = pd.read_parquet(e, columns=["event_time_ns", "direction"]).drop_duplicates(); a, b = _celda(M, z.event_time_ns.to_numpy(np.int64)); ok = a >= 0; Y = np.zeros(M.C.shape); N = np.zeros(M.C.shape); np.add.at(Y, (a[ok], b[ok]), z.direction.to_numpy(float)[ok]); np.add.at(N, (a[ok], b[ok]), 1.0); y, k = _acum(Y), _acum(N)
        for m in (30, 120): R[f"BT2_ABSORCION:sesgo_{m}"] = s * q(y, m) / (q(k, m) + 1); R[f"BT2_ABSORCION:cuantas_{m}"] = np.where(N.sum(1)[i] > 0, q(k, m), np.nan)
    return {k: np.where(vacio | (j < 1), np.nan, x) for k, x in R.items()}


# ---------------------------------------------------------------------------------------------------------------- de a una tabla
def rasgos(M: Mercado, T: pd.DataFrame) -> tuple[pd.DataFrame, list[pd.DataFrame]]:
    """(rasgos, los mismos rasgos de zonas mirados desde cada precio de `CORRIDAS`), alineados con las filas de `T`."""
    F = Fila(M); uu = ancho_sesion(M); i = np.searchsorted(M.ses, T.ses.to_numpy()); j = T.m_ent.to_numpy(int) - M0; s, p, u = (T[c].to_numpy(float) for c in ("lado", "p_ent", "u"))
    if (M.ses[np.minimum(i, len(M.ses) - 1)] != T.ses.to_numpy()).any() or (F.pos[i, j] < 0).any(): raise ValueError(f"{M.sym}: hay entradas en velas que no existen")
    e = F.pos[i, j]; real, falsas = {}, [{} for _ in CORRIDAS]
    for nom, (Z, modo) in conjuntos(M, F, uu).items():
        if len(Z) < 50: continue
        Z = Z[np.argsort(Z[:, 0], kind="stable")]; nace = Z[:, 0].astype(np.int64); vida = 500 if modo == 2 else VIDA; fin = _muere(nace, Z[:, 1], Z[:, 2], Z[:, 3], F.H, F.L, F.tramo, modo, vida)
        ticks = nom.split("_")[0] in ("BT2", "AVCL", "AVZP2", "AVZRG", "HFTNQ", "HFT2"); hay = (e > nace[0] + VIDA) if ticks else np.ones(len(e), bool); usa = [k for k in range(10) if (Z[:, 3] != 0).any() or LOGICAS[k] not in ("libre_contra", "apoyo_favor", "sesgo_120")]
        for D, x in ((real, 0.0), *zip(falsas, CORRIDAS)):
            R = _mirar(e, s, p + x * u, u, nace, fin, Z[:, 1], Z[:, 2], Z[:, 3], F.tramo, vida)
            for k in usa: D[f"{nom}:{LOGICAS[k]}"] = np.where(hay, R[:, k], np.nan)
    real.update(_flujo(M, i, j, s, u, p)); real.update(_delta(M, i, j, s, u)); f32 = lambda D: pd.DataFrame(D, index=T.index).astype(np.float32); return f32(real), [f32(D) for D in falsas]


def puestos(X: pd.DataFrame, grupo: pd.Series) -> np.ndarray:
    """Puesto de cada valor dentro de su grupo, de −1 a 1; vacío = 0."""
    r = X.groupby(grupo.to_numpy()).rank(pct=True); n = X.notna().groupby(grupo.to_numpy()).transform("sum"); return np.nan_to_num((2 * r - 1 - 1 / n).to_numpy(np.float32))


def examinar(X: np.ndarray, y: np.ndarray, dia: np.ndarray, corridas: int = 60, semilla: int = 1) -> tuple[np.ndarray, np.ndarray]:
    """t por día de cada columna de puestos contra `y` (ya sin la media de su grupo), y el mayor |t| de cada corrida con `y` corrido en el tiempo por días enteros."""
    _, d = np.unique(dia, return_inverse=True); o = np.argsort(d, kind="stable"); X, y, d = X[o], y[o].astype(np.float32), d[o]; ini = np.flatnonzero(np.r_[True, d[1:] != d[:-1]])
    def t(v): S = np.add.reduceat(X * v[:, None], ini, axis=0); return S.sum(0) / np.sqrt((S ** 2).sum(0) + 1e-12)
    r = np.random.default_rng(semilla); return t(y), np.array([np.abs(t(np.roll(y, int(ini[r.integers(len(ini) // 10, 9 * len(ini) // 10)])))).max() for _ in range(corridas)]) if len(ini) > 20 else np.empty(0)


def comparar_filtros(T: pd.DataFrame, X: pd.DataFrame, falsas: list[pd.DataFrame], grupos: dict[str, np.ndarray], corridas: int = 40) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Una fila por grupo de reglas y rasgo. `queda`: parte de las operaciones que pasa; `efecto`: cuánto sube su bruto medio; `limite_azar`: t que da mirar tantos rasgos sin que haya nada."""
    filas, azar = [], []
    for g, m in grupos.items():
        t = T[m]; gr = t.regla + t.mercado; y = t.bruto.clip(-2, 2); y = (y - y.groupby(gr).transform("mean")).to_numpy(); dia = t.ses.to_numpy(); x = X[m]; x = x.loc[:, (x.notna().mean() > 0.6) & (x.nunique() > 1)]; P = puestos(x, gr)
        tt, nulo = examinar(P, y, dia, corridas); azar.append((g, np.quantile(nulo, 0.95) if len(nulo) else np.nan, np.abs(tt).max(), np.abs(tt).mean(), len(tt)))
        F = [examinar(puestos(f[m].reindex(columns=x.columns), gr), y, dia, 0)[0] for f in falsas]; F = np.array(F); año = dia // 10000; mitad = dia >= np.median(np.unique(dia)); impar = año % 2 == 1; A, B = (examinar(P[q], y[q], dia[q], 0)[0] for q in (~mitad, mitad)); im, pa = (examinar(P[q], y[q], dia[q], 0)[0] for q in (impar, ~impar)) if len(np.unique(año)) > 3 else (A, B)
        s = np.sign(tt); K = P * s > 0; ef = np.array([y[K[:, k]].mean() if K[:, k].any() else np.nan for k in range(P.shape[1])]); b = t.bruto.to_numpy(); c = t.costo.to_numpy(); neto = np.array([(b - c)[K[:, k]].mean() if K[:, k].any() else np.nan for k in range(P.shape[1])]); mer = t.mercado.to_numpy(); us = [q for q in np.unique(mer) if (mer == q).sum() >= 60]
        cons = np.array([np.mean([(P[mer == q, k] * y[mer == q]).sum() * s[k] > 0 for q in us]) if us else np.nan for k in range(P.shape[1])])
        fuera = np.nanmean([[y[q][(P[q, k] * np.sign(z[k])) > 0].mean() - y[q].mean() if ((P[q, k] * np.sign(z[k])) > 0).any() else np.nan for k in range(P.shape[1])] for z, q in ((A, mitad), (B, ~mitad))], axis=0)
        zona = np.array([c_ in falsas[0].columns for c_ in x.columns]); tf = np.where(zona, np.nanmax(np.where(np.isfinite(F), F * s, -9), 0) if zona.any() else np.nan, np.nan)
        filas.append(pd.DataFrame(dict(grupo=g, rasgo=x.columns, conviene=np.where(s > 0, "alto", "bajo"), n=(P != 0).sum(0), queda=K.mean(0), dias=len(np.unique(dia)), t=np.abs(tt), t_mejor_falsa=tf, t_mitad1=A * s, t_mitad2=B * s, t_impar=im * s, t_par=pa * s, mercados_a_favor=cons, efecto=ef, efecto_fuera=fuera, base_bruto=b.mean(), costo=c.mean(), neto_filtrado=neto, limite_azar=azar[-1][1])))
    return pd.concat(filas, ignore_index=True), pd.DataFrame(azar, columns=["grupo", "limite_azar_95", "t_max", "t_medio", "rasgos"])


def operaciones(d: pd.DataFrame, M: Mercado, regla: str) -> pd.DataFrame:
    """Pasa las operaciones de referencia de una estrategia (`docs/estrategias/<ID>.csv.gz`) a la tabla que pide `rasgos`."""
    d = d[d.mercado == M.sym]; t = pd.to_datetime(d.entra_ny); x = t - pd.Timedelta(minutes=M0); s = d.lado.eq("COMPRA") * 2.0 - 1; T = pd.DataFrame(dict(regla=regla, mercado=M.sym, ses=x.dt.strftime("%Y%m%d").astype(int), m_ent=x.dt.hour * 60 + x.dt.minute + M0, p_ent=d.precio_entrada, lado=s, puntos=s * (d.precio_salida - d.precio_entrada)))
    i = np.minimum(np.searchsorted(M.ses, T.ses), len(M.ses) - 1); j = T.m_ent.to_numpy(int) - M0; u = ancho_sesion(M)[i]; ok = (M.ses[i] == T.ses.to_numpy()) & np.isfinite(u) & (M.bloque[i] == "DESC") & np.isfinite(M.C[i, np.minimum(j, M.C.shape[1] - 1)]); T["u"] = u; T["bruto"] = T.puntos / u; return T[ok].reset_index(drop=True)
