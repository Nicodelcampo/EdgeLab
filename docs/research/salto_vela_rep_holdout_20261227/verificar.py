"""Rehace vela por vela las operaciones con balance, sin `lados`, `motor.simular` ni `fundamentales`. No cambia la lectura. Uso: verificar.py desc <desc> | verificar.py leida <desc> <rep> <holdout>"""
# K68: no aplica — acciones al contado.
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import leer as Y


def una(p, s, at, ssr):
    """Entra a la apertura de 09:35; stop de 1 rango; cierra a las 16:00."""
    e = p[0, 5]
    if not np.isfinite(e) or s < 0 and np.nanmin(p[2, :5]) <= ssr: return np.nan
    st = e - s * at
    for j in range(5, 390):
        if j > 5 and s * (p[0, j] - st) <= 0: return s * (p[0, j] / e - 1)
        if (p[2, j] <= st if s > 0 else p[1, j] >= st): return s * (st / e - 1)
    return s * (p[3, 389] / e - 1)


def a_mano(tmp, archivos, rueda):
    e = pd.read_parquet(Path(tmp) / "f/earn.parquet"); a = pd.to_datetime(e.accepted_et); P = {}
    for t, h in zip(e.ticker, a): P.setdefault(t, []).append(h)
    R = []
    for f in archivos:
        n = np.load(f); z = {k: n[k] for k in ("x", "tk", "dia", "p")}; x = z["x"]; X = {c: x[:, i] for i, c in enumerate(Y.BA.X)}; rv = pd.Series(np.where((z["tk"] == "SPY") | pd.Series(z["tk"]).str.match(r"Z[A-Z]ZZT|ZTEST|ZZZ").to_numpy(), -1, X["rv5"])).groupby(z["dia"]).rank(ascending=False, method="first").to_numpy()
        for i in np.flatnonzero(rv <= 40):
            d, t = int(z["dia"][i]), str(z["tk"][i]); hoy = pd.Timestamp(str(d)); an = pd.Timestamp(str(rueda[np.searchsorted(rueda, d) - 1])); r = [h for h in P.get(t, []) if an + pd.Timedelta("9:30:00") <= h < hoy + pd.Timedelta("9:30:00")]
            if not r or d < Y.DESDE or (hoy - r[-1].normalize()).days > 4: continue
            q = z["p"][i].astype(float); q = np.where(q == -32768, np.nan, 1 + q * Y.M.U); g = X["base"][i] / X["ay"][i] - 1; s = np.sign(g) if abs(g) / X["atr"][i] > Y.GRANDE else 0; manana = any(h.normalize() == hoy for h in r); v = 0 if manana else np.nan_to_num(np.sign(q[3, 4] - q[0, 0])); at = X["atr"][i] * X["ay"][i] / X["base"][i]; ssr = np.inf if X["ret_ay"][i] <= -.10 else .9 * X["ay"][i] / X["base"][i]; b = {k: una(q, k, at, ssr) for k in {s, v} - {0}}; b = {k: y for k, y in b.items() if np.isfinite(y)}
            if len(b) == 1: k, y = b.popitem(); R.append((d, t, int(k), 100 * y))
    return pd.DataFrame(R, columns=["fecha", "tk", "lado", "b"])


if __name__ == "__main__":
    modo, *c = sys.argv[1:]; F = [f for k in c for f in Path(k).glob("p_*.npz")]; rueda = Y.rueda()
    if modo == "leida" and not (Y.DIR / "RESULTADO.json").exists(): raise SystemExit("todavía no se leyó")
    x = a_mano(c[0], sorted(F if modo == "desc" else [f for f in F if f.parent != Path(c[0])]), rueda); o = pd.read_csv(Y.DIR / ("OPS_DESC.csv.gz" if modo == "desc" else "OPS_LECTURA.csv.gz")); o = o[o.clase == "EVENTO"]; J = o.merge(x, on=["fecha", "tk"], how="outer", suffixes=("", "_2")); b = J.dropna(subset=["bruto", "b"]); m = o.groupby("fecha").costo.mean()
    out = dict(motor=len(o), a_mano=len(x), en_comun=len(b), distinto_lado=int((b.lado != b.lado_2).sum()), mayor_diferencia_pct=round(float((b.bruto - b.b).abs().max()), 4), bruto_por_dia_motor=round(float(o.groupby("fecha").bruto.mean().mean()), 4), bruto_por_dia_a_mano=round(float(x.groupby("fecha").b.mean().mean()), 4)); print(json.dumps(out)); print(J[J.bruto.isna() | J.b.isna()][["fecha", "tk", "lado", "bruto", "lado_2", "b"]].head(20).to_string()); f = Y.DIR / "VERIFICACION.json"; g = json.loads(f.read_text()) if f.exists() else {}; g["DESC" if modo == "desc" else "nuevos"] = out; f.write_text(json.dumps(g, indent=1) + "\n")
