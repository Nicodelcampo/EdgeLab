"""Familia 6 a fondo: contratos recién nacidos contra BTC, tramo por tramo de edad."""
import json
import sys

from base import *  # noqa: F401,F403


def nacidos(desde="2020-09"):
    """Hora de la primera vela de cada contrato cuyo primer archivo es de un mes DESC (los otros nacieron en meses que no se leen)."""
    ind = json.loads((TMP / "indice.json").read_text())
    q = diario()
    q = q[~q.fuera]
    pri = q.groupby("s", observed=True).d.min()
    out = {}
    for s, d in pri.items():
        mes = pd.Timestamp(int(d), unit="D")
        if ind.get(s) and ind[s][0] == mes.strftime("%Y-%m") and ind[s][0] >= desde:
            z = np.load(TMP / f"v15_{mes:%Y%m}.npz")
            x = z["x"][:, list(z["sim"]).index(s)]
            out[s] = int(z["t"][np.flatnonzero(np.isfinite(x[:, 3]))[0]])
    # si el primer día DESC visible es el 1 o 2 del mes puede ser borde de embargo: se descarta
    return {s: t for s, t in out.items() if a5_bloque(int(pd.Timestamp(t - 86400, unit="s").strftime("%Y%m%d"))) == "DESC"}


def panel(solo, tramos, nac):
    """Retorno de VENDER el contrato y comprar BTC entre edades (horas) h0 y h1; velas de 15 min; funding incluido."""
    out = []
    M = {}
    for p in sorted(TMP.glob("v15_*.npz")):
        if grupos().get(p.stem[4:]) not in solo:
            continue
        M[p.stem[4:]] = p
    g = grupos()
    fu = pd.read_parquet(TMP / "funding.parquet")
    for mes, p in M.items():
        z = np.load(p)
        t, sim, x = z["t"], list(z["sim"]), z["x"]
        b = sim.index("BTCUSDT")
        for s, t0 in nac.items():
            if s not in sim:
                continue
            j = sim.index(s)
            if t0 > t[-1] or t0 < t[0] - 40 * 86400:
                continue
            fs = fu[fu.s == s]
            for h0, h1 in tramos:
                a, c = t0 + h0 * 3600, t0 + h1 * 3600
                ia, ic = np.searchsorted(t, a), np.searchsorted(t, c)
                if a < t[0] or ic >= len(t) or t[ia] != a or t[ic] != c:
                    continue
                y = x[ia:ic + 1, j].astype(float)
                if not np.isfinite(y[0, 0]) or not np.isfinite(y[-1, 0]):
                    continue
                f = fs[(fs.t > a) & (fs.t <= c)].f.sum()
                bt = float(x[ic, b, 0]) / float(x[ia, b, 0]) - 1
                out.append((s, a, h0, h1, y[-1, 0] / y[0, 0] - 1, f, bt, np.nanmax(y[:-1, 1]) / y[0, 0] - 1, np.nansum(y[:-1, 4]) * 24 / (h1 - h0)))
    return pd.DataFrame(out, columns=["s", "t", "h0", "h1", "r", "f", "btc", "maxadv", "vol"]).assign(g=lambda v: [g[pd.Timestamp(k, unit="s").strftime("%Y%m")] for k in v.t])


if __name__ == "__main__":
    nac = nacidos()
    print(len(nac), "nacidos", pd.Series(nac).map(lambda t: pd.Timestamp(t, unit="s").year).value_counts().sort_index().to_dict())
    tr = [(0.25, 1), (1, 4), (1, 9), (4, 12), (9, 24), (12, 24), (1, 25), (24, 48), (48, 72), (72, 96), (96, 120), (120, 168), (168, 240), (240, 336), (336, 480), (480, 720)]
    q = panel({"ELEGIR"}, tr, nac)
    q["x"] = 1e4 * (-q.r + q.f + q.btc)
    R = []
    for (a, c), w in q.groupby(["h0", "h1"]):
        d = (w.t // 86400).values
        m, t = t_dia(w.x.values, d)
        mr, trr = t_dia(w.x.clip(-1500, 1500).values, d)
        y = pd.to_datetime(w.t, unit="s").dt.year
        R.append(dict(h0=a, h1=c, n=len(w), dias=len(set(d)), vende_vs_btc=m, t=t, por_dia=m * 24 / (c - a), mediana=w.x.median(), recortado=mr, t_rec=trr, gana=(w.x > 0).mean(),
                      fund=1e4 * w.f.mean(), maxadv=1e2 * w.maxadv.median(), volM=w.vol.median() / 1e6, h22=w.x[y <= 2022].mean(), d23=w.x[y > 2022].mean()))
    R = pd.DataFrame(R)
    R.to_csv(AQUI / "NUEVOS_ELEGIR.csv", index=False, float_format="%.2f")
    pd.set_option("display.width", 230)
    print(R.round(1).to_string(index=False))
