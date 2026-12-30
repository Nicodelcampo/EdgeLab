"""K68: ajusta — matrices de base.py; se entra y se sale en la misma sesión. Cinco reglas con motivo en NQ, 03:01-08:15 y 15:01-15:55. Uso: medir.py MATRICES [--antes]; con --antes cuenta avisos y prueba que no usa futuro, sin mirar ganancias. Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent


def _mod(n, r): s = spec_from_file_location(n, AQ.parent / r); m = module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m


B = _mod("base_mom", "momentum_con_motivo_20261226/base.py")
from edgelab.sdk import causa as K, senales as S  # noqa: E402
from edgelab.sdk.tanda import exigir_subido, usa_futuro  # noqa: E402
H = S.minuto


def tramo(M, a, b): return (M.p(H(b)) - M.p(H(a))) / M.u


def pasa(x, k): return np.where(np.abs(x) >= k, np.sign(x), 0.)


def en(M, x, X): return pd.Series(x, X.ses).reindex(M.ses).to_numpy()


# cada regla devuelve (lados con la causa, lados del control)
def europa_tarde(M, X): return pasa(M.ayer(tramo(M, "11:30", "15:55")), .3), pasa(M.ayer(tramo(M, "09:31", "11:30")), .3)


def premercado(M, X): return pasa(tramo(M, "18:06", "04:00"), .25), np.zeros(len(M.ses))


def chips_asia(M, X):
    n = tramo(M, "18:06", "03:00"); e = en(M, tramo(X["ES"], "18:06", "03:00"), X["ES"]); d = n - e; q = np.abs(n) >= .1
    return np.where(q & (np.abs(d) >= .04) & (n * d > 0), np.sign(n), 0.), np.where(q & (np.abs(d) < .04), np.sign(n), 0.)


def bono_cierra(M, X):
    z = en(M, tramo(X["ZN"], "14:00", "15:00"), X["ZN"]); a = pd.Series(tramo(M, "10:00", "15:00")); b = pd.Series(en(M, tramo(X["ZN"], "10:00", "15:00"), X["ZN"]))
    c = a.rolling(60, min_periods=45).corr(b).shift().to_numpy(); w = np.where(np.abs(c) >= .15, pasa(z, .08) * np.sign(c), 0.); y = tramo(M, "14:00", "15:00")
    return np.nan_to_num(w), np.where((w == 0) & (np.abs(y) >= .08), np.sign(y), 0.)


def dado_vuelta(M, X):
    m, t, o = tramo(M, "09:31", "12:00"), tramo(M, "12:00", "15:00"), tramo(M, "09:31", "15:00"); g = np.sign(t)
    return np.where((np.abs(m) >= .08) & (o * m < 0), g, 0.), np.where((np.abs(t) >= .15) & (m * t > 0), g, 0.)


# regla: función, entra, sale, minuto hasta el que mira
R = {"EUROPA_TARDE": (europa_tarde, "03:01", "08:15", 180), "PREMERCADO": (premercado, "04:01", "08:15", 240), "CHIPS_ASIA": (chips_asia, "03:01", "08:15", 180), "BONO_CIERRA": (bono_cierra, "15:01", "15:55", 900), "DADO_VUELTA": (dado_vuelta, "15:01", "15:55", 900)}


def principal(d, solo):
    X = {s: B.Mkt(s, d) for s in ("NQ", "ES", "ZN")}; M = X["NQ"]; n = np.arange(len(M.ses)); az = np.random.default_rng(30); F, L = [], []
    if not solo: exigir_subido(AQ)
    for r, (f, a, b, mira) in R.items():
        w, c = f(M, X)
        if solo: F.append(dict(regla=r, **K.alcanza(M.ses[M.ok & (w != 0)], M.ses[M.ok], "NQ", f"{a}-{b}"), control_dias=int((M.ok & (c != 0)).sum()), cambian=usa_futuro(lambda: f(M, X)[0], list(X.values()), M.ses, mira, 12))); continue
        ops = [B.operar(M, n, H(a), H(b), w, .5, np.ones(len(n)))]
        if r == "PREMERCADO":                                        # control: lo mismo a horas en que no abre nada
            for h in (60, 120): ops.append(B.operar(M, n, h + 1, h + 1 + H(b) - H(a), pasa((M.p(h) - M.p(H("18:06"))) / M.u, .25), .5, np.zeros(len(n))))
        else: ops.append(B.operar(M, n, H(a), H(b), c, .5, np.zeros(len(n))))
        o = pd.concat(ops, ignore_index=True); o["tam"] = 1.; e = o[o.clase == 1]; largo, corto = (B.operar(M, n, H(a), H(b), np.full(len(n), g), .5).set_index("fecha").bruto.reindex(M.ses).to_numpy() for g in (1., -1.))
        mide = lambda v: float(np.nanmean(np.where(v > 0, largo, np.where(v < 0, corto, np.nan))))
        x = K.resumen(o, "NQ", f"{a}-{b}", M.ses[M.ok], az); x["p_corrida"] = K.p_corrida(w, n, mide)[1]; x["compra_neto"], x["venta_neto"] = ((e.bruto - e.costo)[e.lado == g].mean() for g in (1, -1)); F.append(dict(regla=r, **x)); L.append(e.bruto)
    T = pd.DataFrame(F)
    if not solo: T["tope_azar_t"] = K.tope_azar(L, az); T.round(4).to_csv(AQ / "TABLA.csv", index=False)
    print(T.round(3).T.to_string())


if __name__ == "__main__": principal(Path(sys.argv[1]), "--antes" in sys.argv)
