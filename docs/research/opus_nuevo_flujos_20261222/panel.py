"""Panel chico por mercado (solo DESC, filtrado por dia en el cargador): velas de 5 min de la sesion CME, unidad = rango medio de 20 sesiones previas."""
import sys, gc, numpy as np, pandas as pd
from pathlib import Path
from edgelab import holdout
from edgelab.sdk.senales import cargar
A = Path(__file__).parent / "panel"; A.mkdir(exist_ok=True)
for s in sys.argv[1:]:
    M = cargar(s, ("DESC",)); assert all(holdout.a5_bloque(int(f)) == "DESC" for f in M.ses) and M.ses.max() < 20261001
    n = len(M.ses); X = {k: getattr(M, k).reshape(n, 276, 5) for k in "OHLC"}; V = np.nan_to_num(M.V).reshape(n, 276, 5).sum(2) if M.V is not None else np.zeros((n, 276))
    ok = np.isfinite(X["O"]); hay = ok.any(2); i = ok.argmax(2); u = 4 - ok[:, :, ::-1].argmax(2); a, b = np.indices(i.shape)
    o = np.where(hay, X["O"][a, b, i], np.nan); c = np.where(hay, X["C"][a, b, u], np.nan)
    h = np.where(hay, np.where(ok, X["H"], -np.inf).max(2), np.nan); l = np.where(hay, np.where(ok, X["L"], np.inf).min(2), np.nan)
    hh, ll = M.rango(-360, 1000); r = pd.Series(np.where(hh > ll, hh - ll, np.nan)); uni = r.rolling(20, min_periods=10).mean().shift(1).to_numpy()
    limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]
    np.savez_compressed(A / f"{s}.npz", ses=M.ses, limpia=limpia, contigua=M.contigua, u=uni, **{k: v.astype(np.float64 if s == "6J" else np.float32) for k, v in dict(o=o, h=h, l=l, c=c, v=V).items()})
    print(s, n, M.ses[0], M.ses[-1], "limpias", int(limpia.sum()), "rango medio", float(np.nanmean(r)), flush=True); del M, X, ok; gc.collect()
