"""Panel por mercado del ORB (rangos de 15 y 60 min) con el reloj correcto: la vela m1nt8 lleva la hora de INICIO.

Guarda en el temporal: contexto diario (sesiones previas de cualquier bloque sólo como pasado, igual que la regla congelada) y los minutos
de las sesiones DESC. Los resultados sólo pueden calcularse sobre DESC porque lo demás no se guarda.
Uso: base.py repro | base.py NQ ES YM RTY"""
import importlib.util, os, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]; sys.path.insert(0, str(RAIZ))
from edgelab.holdout import a5_bloque  # noqa: E402
TMP = Path(os.environ["ORB_TMP"]); AP = 930
RUTA = lambda s: str(RAIZ / f"data/m1nt8/{s}_M1_nonadj_utc.parquet")
VIX = str(RAIZ / "data/m1nt8/cboe_volatility_daily.parquet")


def regla():
    s = importlib.util.spec_from_file_location("regla_orb", RAIZ / "docs/research/orb_contexto_nq_rep_20261223/regla.py")
    R = importlib.util.module_from_spec(s); s.loader.exec_module(R); R.contexto.__defaults__ = (VIX,); return R


def sesiones(sym):
    m = pd.read_parquet(RUTA(sym), columns=["open", "high", "low", "close", "volume"],
                        filters=[("datetime", "<", pd.Timestamp("2026-09-30 21:00"))])
    q = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=6)
    dia, mi = q.normalize(), (q.hour * 60 + q.minute).to_numpy(); ok = mi < 1380
    u, i = np.unique(dia[ok].to_numpy(), return_inverse=True); b = np.bincount(i) >= 400; n = np.cumsum(b) - 1; z = b[i]
    A = np.full((int(b.sum()), 1380, 5), np.nan); A[n[i[z]], mi[ok][z]] = m.to_numpy(float)[ok][z]
    return A, pd.DatetimeIndex(u[b])


def panel(sym):
    R = regla(); A, dias = sesiones(sym); atr, ayer, calma, noche = R.contexto(A, dias)
    fe = dias.strftime("%Y%m%d").astype(int).to_numpy(); C = pd.DataFrame(A[:, :, 3]).ffill(axis=1).to_numpy()
    pr = lambda x: np.r_[np.nan, x[:-1]]; pct = lambda x: pd.Series(x).rolling(250, min_periods=60).rank(pct=True).to_numpy()
    H, L = A[:, :, 1], A[:, :, 2]
    with np.errstate(all="ignore"):
        rth_h, rth_l = np.nanmax(H[:, AP:1320], 1), np.nanmin(L[:, AP:1320], 1)
        noc_h, noc_l = np.nanmax(H[:, :AP], 1), np.nanmin(L[:, :AP], 1)
    # componentes continuas del contexto (mismas cuentas de regla.contexto)
    e = pd.DataFrame(C[:, 14::15]).T.ewm(span=20, adjust=False).mean().T.to_numpy(); B = A.reshape(len(A), 92, 15, 5); w = slice(62, 88)
    with np.errstate(all="ignore"): toca = ((np.nanmax(B[:, w, :, 1], 2) >= e[:, w]) & (np.nanmin(B[:, w, :, 2], 2) <= e[:, w])).sum(1).astype(float)
    v = pd.read_parquet(VIX, columns=["vix_close"]).vix_close; v = v[v.index < "2026-09-30"]; j = np.searchsorted(v.index.to_numpy(), dias.to_numpy(), side="left") - 1
    S = pd.DataFrame(dict(fe=fe, atr=atr, ayer=ayer, calma=calma, noche=noche, p_ayer=pct(pr(toca)), p_vix=pct(v.pct_change().to_numpy()[j]), vix=v.to_numpy()[j],
                          px=C[:, AP - 1], pdh=pr(rth_h), pdl=pr(rth_l), pdc=pr(C[:, 1319]), nh=noc_h, nl=noc_l, salto=A[:, 0, 0] - pr(C[:, -1]),
                          atr_rel=atr / pd.Series(atr).rolling(250, min_periods=60).median().to_numpy()))
    d = np.array([a5_bloque(int(f)) == "DESC" for f in fe]) & np.isfinite(atr) & np.isfinite(A[:, 1300:1315, 3]).any(1)
    S = S[d].reset_index(drop=True); assert all(a5_bloque(int(f)) == "DESC" for f in S.fe) and S.fe.max() < 20261001
    S.to_pickle(TMP / f"dias_{sym}.pkl"); np.save(TMP / f"min_{sym}.npy", A[d].astype(np.float64 if sym == "NQ" else np.float32)); print(sym, len(S), S.fe.min(), S.fe.max(), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "repro":
        R = regla(); o = R.operaciones(("DESC",), RUTA("NQ"))
        for c, e in o.groupby("clase"): g = e.R.groupby(e.fecha // 100).sum(); print("reloj viejo", c, len(e), round(e.bruto.mean(), 4), round(e.R.mean(), 4), "Sharpe", round(g.mean() / g.std() * 12 ** .5, 2), "meses", len(g))
    else:
        for s in sys.argv[1:]: panel(s)
