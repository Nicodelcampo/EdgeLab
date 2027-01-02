"""Carga, lista de cada día, retornos hacia adelante y estadística por día. Todo en UTC.

Índice i = vela donde se ENTRA (a su apertura). Toda señal en i usa velas hasta i-1 (ya cerradas).
"""
import datetime as dt
import sys
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/EdgeLab")
from edgelab.cripto_builder_v2 import TRADFI_EXCLUDE  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

AQUI = Path("/home/user/EdgeLab/docs/research/criptos_en_juego_intradia_20261225")
TMP = Path("/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad/n2")
DESDE, PISO = "202008", 5e6                       # primer mes de la muestra y volumen diario mínimo en USDT
RECIENTE = {"202511", "202602", "202603", "202605", "202607"}
OTROS = {"BTCDOMUSDT", "DEFIUSDT", "BLUEBIRDUSDT", "FOOTBALLUSDT", "USDEUSDT", "USD1USDT", "BTCSTUSDT"}


def grupos():
    m = sorted(p.stem[4:] for p in TMP.glob("v15_*.npz"))
    norm = [x for x in m if x not in RECIENTE and x >= DESDE]
    g = {x: "RECIENTE" for x in RECIENTE}
    g.update({x: ("ELEGIR" if k % 2 == 0 else "PROBAR") for k, x in enumerate(norm)})
    return g


def diario():
    """Volumen, recorrido (desvío del día) y cierre por moneda y día; clasifica lo que no es cripto."""
    sal = TMP / "diario.parquet"
    if sal.exists():
        return pd.read_parquet(sal)
    out = []
    for p in sorted(TMP.glob("v15_*.npz")):
        z = np.load(p, allow_pickle=False)
        x, t, s = z["x"], z["t"], z["sim"]
        dia = t // 86400
        for d in np.unique(dia):
            k = dia == d
            y = x[k]
            n = np.isfinite(y[:, :, 3]).sum(0)
            with np.errstate(all="ignore"):
                r = np.diff(np.log(y[:, :, 3]), axis=0)
                out.append(pd.DataFrame(dict(s=s, d=d, n=n, qv=np.nansum(y[:, :, 4], 0), rv=np.sqrt(np.nansum(r * r, 0)))))
    q = pd.concat(out)
    q = q[q.n > 0].reset_index(drop=True)
    q["finde"] = ((q.d + 3) % 7) >= 5
    a = q.groupby(["s", "finde"]).agg(rv=("rv", "median"), qv=("qv", "median"), n=("rv", "size")).unstack()
    raro = a[(a["rv"][True] / a["rv"][False] < 0.35) & (a["n"][False] >= 5)].index
    q["fuera"] = q.s.isin(set(raro) | TRADFI_EXCLUDE | OTROS) | ~q.s.map(str.isascii)
    # lista del día con datos hasta ayer: 10 días DESC anteriores en que cotizó (mínimo 5)
    q = q.sort_values(["s", "d"])
    g = q.groupby("s")
    q["vb"] = g.qv.transform(lambda v: v.shift(1).rolling(10, min_periods=5).median())
    q["sb"] = g.rv.transform(lambda v: v.shift(1).rolling(10, min_periods=5).median())
    q["edad"] = g.cumcount()
    ok = ~q.fuera & (q.vb >= PISO) & (q.sb > 0)
    q["rk"] = q.vb.where(ok).groupby(q.d).rank(ascending=False)
    q["s"] = q.s.astype("category")
    q.to_parquet(sal)
    return q


class Bloque:
    pass


def bloques(solo=None):
    """Tramos de días DESC seguidos. Une meses pegados; corta donde falta un día."""
    q = diario()
    fu = pd.read_parquet(TMP / "funding.parquet")
    g = grupos()
    arch = sorted(TMP.glob("v15_*.npz"))
    arch = [p for p in arch if p.stem[4:] >= DESDE]
    grupo, prev = [], None
    for p in arch:
        a, m = int(p.stem[4:8]), int(p.stem[8:])
        k = a * 12 + m
        if prev is None or k != prev + 1:
            grupo.append([])
        grupo[-1].append(p)
        prev = k
    for ps in grupo:
        if solo and not any(g[p.stem[4:]] in solo for p in ps):
            continue
        zs = [np.load(p, allow_pickle=False) for p in ps]
        t = np.concatenate([z["t"] for z in zs])
        dias = np.unique(t // 86400)
        qq = q[q.d.isin(dias) & (q.rk <= 200)]
        sim = np.array(sorted(set(qq.s.astype(str)) | {"BTCUSDT", "ETHUSDT"}))
        X = np.full((len(t), len(sim), 6), np.nan, np.float32)
        a = 0
        for z in zs:
            x, s = z["x"], list(z["sim"])
            pos = {v: k for k, v in enumerate(s)}
            ii = [(k, pos[v]) for k, v in enumerate(sim) if v in pos]
            X[a:a + len(x), [k for k, _ in ii]] = x[:, [j for _, j in ii]]
            a += len(x)
        cortes = np.r_[0, np.flatnonzero(np.diff(t) != 900) + 1, len(t)]
        for c0, c1 in zip(cortes[:-1], cortes[1:]):
            if c1 - c0 < 96:
                continue
            b = Bloque()
            b.t = t[c0:c1]
            b.sim = sim
            b.dia = b.t // 86400
            x = X[c0:c1].astype(np.float64)
            b.O, b.H, b.L, b.C, b.Q, b.T = (x[:, :, k] for k in range(6))
            b.Cf = pd.DataFrame(b.C).ffill().values
            b.Of = np.where(np.isfinite(b.O), b.O, np.vstack([b.C[:1], b.Cf[:-1]]))
            u = np.unique(b.dia)
            w = qq[qq.d.isin(u)].assign(s=lambda v: v.s.astype(str))
            f = lambda col: w.pivot(index="d", columns="s", values=col).reindex(index=u, columns=sim).values[np.searchsorted(u, b.dia)]
            b.rk, b.vb, b.sb = f("rk"), f("vb"), f("sb")
            fx = fu[(fu.t >= b.t[0]) & (fu.t <= b.t[-1]) & fu.s.isin(sim)]
            F = np.zeros_like(b.O)
            F[(fx.t.values - b.t[0]) // 900, np.searchsorted(sim, fx.s.values)] = fx.f.values
            b.F, b.FC = F, np.cumsum(F, 0)
            b.mes = np.array([dt.datetime.fromtimestamp(int(v) * 86400, dt.UTC).strftime("%Y%m") for v in u])[np.searchsorted(u, b.dia)]
            b.g = np.array([g[v] for v in b.mes])
            assert all(a5_bloque(int(dt.datetime.fromtimestamp(int(v) * 86400, dt.UTC).strftime("%Y%m%d"))) == "DESC" for v in u)
            b.hora = (b.t % 86400) / 3600
            b.btc = int(np.searchsorted(sim, "BTCUSDT"))
            b.N = len(b.t)
            yield b


def atras(b, k):
    """Retorno de las k velas cerradas antes de entrar en i."""
    r = np.full_like(b.C, np.nan)
    r[k + 1:] = b.Cf[k:-1] / b.Cf[:-k - 1] - 1
    return r


def suma(x, k):
    """Suma de x en las k velas cerradas antes de i."""
    c = np.vstack([np.zeros((1, x.shape[1])), np.cumsum(np.nan_to_num(x), 0)])
    r = np.full_like(x, np.nan)
    r[k:] = c[k:-1] - c[:-k - 1]
    return r


def adelante(b, h, demora=0):
    """Retorno de entrar en la apertura de i(+demora) y salir en la apertura de i+h(+demora)."""
    r = np.full_like(b.O, np.nan)
    a = b.O[demora:b.N - h] if demora else b.O[:b.N - h]
    r[:b.N - h - demora] = b.Of[h + demora:] / a[:b.N - h - demora] - 1
    f = np.full_like(b.O, np.nan)
    f[:b.N - h - demora] = b.FC[h + demora:] - b.FC[demora:b.N - h]
    return r, f


@nb.njit
def sin_solapar(ii, jj, h, n):
    """Una posición por moneda a la vez (ii ordenado por tiempo)."""
    libre = np.zeros(n, np.int64)
    ok = np.zeros(len(ii), np.bool_)
    for k in range(len(ii)):
        if ii[k] >= libre[jj[k]]:
            ok[k] = True
            libre[jj[k]] = ii[k] + h
    return ok


class Libro:
    """Junta las operaciones de cada variante."""

    def __init__(self, solo):
        self.solo, self.d = solo, {}

    def agrega(self, b, nombre, señal, h, tope=150, demora=0, solapa=False, lado=None):
        """señal: matriz T x N con -1/0/1 (lado). h: velas."""
        r, f = adelante(b, h, demora)
        uni = (b.rk <= 100) & np.isfinite(r)
        with np.errstate(all="ignore"):
            med = np.where(uni, r, 0).sum(1) / np.maximum(uni.sum(1), 1)
        s = np.where(b.rk <= tope, np.nan_to_num(señal), 0)
        s = np.where(np.isfinite(r), s, 0)
        i, j = np.nonzero(s)
        fin = np.minimum(i + h + demora, b.N - 1)
        k = np.isin(b.g[i], self.solo) & (b.g[fin] == b.g[i])
        i, j = i[k], j[k]
        if not solapa and len(i):
            k = sin_solapar(i, j, h, s.shape[1])
            i, j = i[k], j[k]
        l = np.sign(s[i, j])
        self.d.setdefault(nombre, []).append(pd.DataFrame(dict(
            t=b.t[i], s=b.sim[j], l=l, w=np.abs(s[i, j]), r=l * r[i, j], f=-l * f[i, j], m=l * med[i], rk=b.rk[i, j])))

    def tabla(self, nombre):
        return pd.concat(self.d[nombre], ignore_index=True)

    def resumen(self, minimo=40):
        return pd.DataFrame([dict(v=k, **medir(self.tabla(k))) for k in self.d if sum(map(len, self.d[k])) >= minimo])


def costo(s):
    return np.where(np.isin(s, ["BTCUSDT", "ETHUSDT"]), 0.0012, 0.0020)


def t_dia(x, d):
    """Media y t agrupado por día (una suma por día)."""
    m = x.mean()
    e = pd.Series(x - m).groupby(d).sum().values
    return m, m / max(np.sqrt((e * e).sum()) / len(x), 1e-12)


def medir(q):
    d = (q.t // 86400).values
    neto = (q.r + q.f - costo(q.s.values)).values
    m, t = t_dia(neto, d)
    e, te = t_dia((q.r - q.m).values, d)
    pd_ = pd.Series(neto).groupby(d).mean()
    mes = pd.Series(neto).groupby(pd.to_datetime(d, unit="D").strftime("%Y%m")).sum()
    a = pd.to_datetime(q.t, unit="s").dt.year.values
    return dict(n=len(q), dias=len(pd_), bruto=1e4 * q.r.mean(), fund=1e4 * q.f.mean(), exc=1e4 * e, t_exc=te, neto=1e4 * m, t=t,
                neto_dia=1e4 * pd_.mean(), t_dia=pd_.mean() / (pd_.std() / np.sqrt(len(pd_)) + 1e-12),
                n22=1e4 * neto[a <= 2022].mean() if (a <= 2022).any() else np.nan,
                n23=1e4 * neto[a > 2022].mean() if (a > 2022).any() else np.nan, mpos=(mes > 0).mean())
