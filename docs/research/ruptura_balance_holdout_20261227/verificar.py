"""Rehace vela por vela las rupturas con balance desde los archivos crudos, sin `motor.simular` ni `recien`. No cambia la lectura. Uso: verificar.py desc <desc> | verificar.py leida <desc> <holdout>"""
# K68: no aplica — acciones al contado.
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import leer as Y


def una(p, at, ssr):
    s = np.sign(p[3, 4] - p[0, 0])
    if not np.isfinite(s) or s == 0: return np.nan, 0
    nv = p[1, :5].max() if s > 0 else p[2, :5].min()
    for i in range(5, 383):
        o, h, l = p[:3, i]
        if not np.isfinite(o) or not (h >= nv if s > 0 else l <= nv): continue
        e = max(o, nv) if s > 0 else min(o, nv)
        if s < 0 and min(np.nanmin(p[2, :i]), e) <= ssr: return np.nan, 0
        st = e - s * at
        for j in range(i, 390):
            if j > i and s * (p[0, j] - st) <= 0: return s * (p[0, j] / e - 1), s
            if (p[2, j] <= st if s > 0 else p[1, j] >= st): return s * (st / e - 1), s
        return s * (p[3, 389] / e - 1), s
    return np.nan, 0


def a_mano(tmp, archivos, rueda):
    e = pd.read_parquet(Path(tmp) / "f/earn.parquet"); P = {}; R = []
    for t, h in zip(e.ticker, pd.to_datetime(e.accepted_et)): P.setdefault(t, []).append(h)
    for f in archivos:
        n = np.load(f); z = {k: n[k] for k in ("x", "tk", "dia", "p")}; X = {c: z["x"][:, i] for i, c in enumerate(Y.S.BA.X)}; rv = pd.Series(np.where((z["tk"] == "SPY") | pd.Series(z["tk"]).str.match(r"Z[A-Z]ZZT|Z[A-Z]ZZ[.]|ZTEST|ZZZ").to_numpy(), -1, X["rv5"])).groupby(z["dia"]).rank(ascending=False, method="first").to_numpy()
        for i in np.flatnonzero(rv <= 20):
            d, t = int(z["dia"][i]), str(z["tk"][i]); hoy = pd.Timestamp(str(d)); an = pd.Timestamp(str(rueda[np.searchsorted(rueda, d) - 1]))
            if d < Y.S.DESDE or not any(an + pd.Timedelta("9:30:00") <= h < hoy + pd.Timedelta("9:30:00") for h in P.get(t, [])): continue
            q = z["p"][i].astype(float); q = np.where(q == -32768, np.nan, 1 + q * Y.M.U); k = X["ay"][i] / X["base"][i]; b, s = una(q, X["atr"][i] * k, np.inf if X["ret_ay"][i] <= -.10 else .9 * k)
            if np.isfinite(b): R.append((d, t, int(s), 100 * b))
    return pd.DataFrame(R, columns=["fecha", "tk", "lado", "b"])


if __name__ == "__main__":
    modo, *c = sys.argv[1:]
    if modo == "leida" and not (Y.DIR / "RESULTADO.json").exists(): raise SystemExit("todavía no se leyó")
    x = a_mano(c[0], sorted(Path(c[-1]).glob("p_*.npz")), Y.S.rueda()); o = pd.read_csv(Y.DIR / ("OPS_DESC.csv.gz" if modo == "desc" else "OPS_LECTURA.csv.gz")); o = o[o.clase == "EVENTO"]; J = o.merge(x, on=["fecha", "tk"], how="outer", suffixes=("", "_2")); b = J.dropna(subset=["bruto", "b"])
    out = dict(motor=len(o), a_mano=len(x), en_comun=len(b), distinto_lado=int((b.lado != b.lado_2).sum()), mayor_diferencia_pct=round(float((b.bruto - b.b).abs().max()), 4), bruto_por_dia_motor=round(float(o.groupby("fecha").bruto.mean().mean()), 4), bruto_por_dia_a_mano=round(float(x.groupby("fecha").b.mean().mean()), 4)); print(json.dumps(out)); print(J[J.bruto.isna() | J.b.isna()][["fecha", "tk", "lado", "bruto", "lado_2", "b"]].head(20).to_string()); f = Y.DIR / "VERIFICACION.json"; g = json.loads(f.read_text()) if f.exists() else {}; g["DESC" if modo == "desc" else "nuevos"] = out; f.write_text(json.dumps(g, indent=1) + "\n")
