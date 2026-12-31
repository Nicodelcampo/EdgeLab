"""Diagnóstico de resolución y ejecución de rupturas, sólo DESC K68."""

import numba as nb
import os
from recuperar import D, Path, pd, np, barras, base


@nb.njit(cache=True)
def replay(a, u, t, L, x, sm, tick):
    out = np.full(len(a), np.nan)
    for i in range(len(a)):
        n = 0
        hi, lo = -1e18, 1e18
        for j in range(t - L, t):
            if np.isfinite(a[i, j, 3]):
                n += 1
                hi = max(hi, a[i, j, 1])
                lo = min(lo, a[i, j, 2])
        if n < L * 0.7 or hi <= lo:
            continue
        pos = 0
        ent = st = 0.0
        for j in range(15 * t, 15 * x):
            if pos == 0 and j >= 15 * (t + 12):
                break
            o, h, l, c = u[i, j]
            if not np.isfinite(c):
                continue
            if pos == 0:
                up = h >= hi + 0.999 * tick
                dn = l <= lo - 0.999 * tick
                if up and dn:
                    out[i] = lo - hi
                    break
                if not (up or dn):
                    continue
                pos = 1 if up else -1
                ent = max(o, hi + tick) if up else min(o, lo - tick)
                st = ent - pos * np.ceil(sm * (hi - lo) / tick - 1e-7) * tick
            if (pos == 1 and l <= st + 1e-7 * tick) or (
                pos == -1 and h >= st - 1e-7 * tick
            ):
                fill = min(st, o) if pos == 1 else max(st, o)
                out[i] = pos * (fill - ent)
                break
            out[i] = pos * (c - ent)
    return out


def indice(h):
    horas, mins = map(int, h.split(":"))
    return ((horas - 18) % 24) * 4 + mins // 15


def main():
    x = pd.read_csv(D.parent / "PARCIALES.csv")
    z = x[
        (x.estado == "REVISAR_COSTOS")
        & x.contexto.str.startswith("nt8/")
        & x.mecanismo.str.startswith("RUPT")
    ]
    filas = []
    for m, g in z.groupby("mercado"):
        print(m, len(g), flush=True)
        s, a, u = barras(
            Path(os.environ["M1_DIR"]) / f"{m}_M1_nonadj_utc.parquet", True
        )
        atr = (
            pd.Series(np.nanmax(a[:, :, 1], axis=1) - np.nanmin(a[:, :, 2], axis=1))
            .shift(1)
            .rolling(20)
            .mean()
            .to_numpy()
        )
        activo = base.MIC.get(m, m)
        tick = base.costos.tick_size(activo)
        k = base.costos.friccion_rt_puntos(activo, "base")
        for r in g.itertuples():
            _, e, f, sm = r.contexto.split("/")
            t = indice(e)
            L = int(r.mecanismo[4:-1]) * 4
            pnl = replay(a, u, t, L, indice(f), float(sm), tick)
            op = (s >= 20080101) & np.isfinite(pnl) & (atr > 0)
            net = (pnl - k) / atr
            filas.append(
                dict(
                    fila=r.fila,
                    mercado=m,
                    mecanismo=r.mecanismo,
                    contexto=r.contexto,
                    n1=op.sum(),
                    neto1=net[op].mean(),
                    hasta22=net[op & (s < 20230101)].mean(),
                    desde23=net[op & (s >= 20230101)].mean(),
                    doble=((pnl - 2 * k) / atr)[op].mean(),
                )
            )
        del u
    pd.DataFrame(filas).to_csv(D / "MINUTO44.csv", index=False, float_format="%.8f")


if __name__ == "__main__":
    main()
