"""Cruce de escenarios de costo recientes con flujos DESC congelados, sin señales recientes."""

from pathlib import Path

import pandas as pd

from edgelab.costos import extremo_all_bp

ROOT = Path(__file__).parent


def evaluate(t, s):
    s = s.dropna().copy()
    assert not s.duplicated(["r", "coin", "side"]).any()
    d = t.merge(s, on=["coin", "side"])
    d["next"] = (d.r + 1) % 3
    u = s.copy()
    u["side"] = -u.side
    u = u.rename(columns={"r": "next"})
    d = d.merge(u, on=["coin", "side", "next"], suffixes=("", "_out"))
    x, y = d.x0, d.y0
    a, b = x * d.hl_ratio, y * d.bn_ratio
    et = extremo_all_bp(x, y, d.hl / 2, d.bn / 2)
    em = extremo_all_bp(x, y, d.half, d.bn / 2, True)
    ot = extremo_all_bp(a, b, d.hl_out / 2, d.bn_out / 2)
    om = extremo_all_bp(a, b, d.half_out, d.bn_out / 2, True)
    delay = y * (d.hedge_loss + (d.bn_end - d.bn) / 2)
    delay_out = b * (d.hedge_loss_out + (d.bn_end_out - d.bn_out) / 2)
    d["tt"] = d.gross - et - ot
    d["mm"] = d.gross - em - om
    d["mt"] = d.gross - em - ot
    d["mt_wait"] = d.mt - delay
    d["mixed"] = d.mt_wait + (ot - om - delay_out) * d.fill_out
    d["adverso"] = (
        d.mt - delay.clip(lower=0) + (ot - om - delay_out.clip(lower=0)) * d.fill_out
    )
    return d


def main():
    s = pd.read_csv(ROOT / "cola.csv")
    print(
        s.groupby("r").agg(
            n=("coin", "size"), fills=("fill", "sum"), through=("through", "sum")
        )
    )
    print(s.groupby("fill")[["half", "hedge_loss", "relative"]].mean())
    t = pd.read_csv(ROOT / "flujos.csv").merge(
        pd.read_csv(ROOT / "lados.csv"), validate="one_to_one"
    )
    d = evaluate(t, s)
    cols = ["tt", "mm", "mt", "mt_wait", "mixed", "adverso"]
    print(
        "inputs",
        len(d),
        d.fecha.nunique(),
        d.coin.nunique(),
        d[["fill", "fill_out"]].mean(),
    )
    print("ALL", d.groupby(["fecha", "coin"])[cols].mean().mean())
    f = d[d.fill]
    print("fill", len(f), f.coin.nunique(), f.groupby("r")[cols].mean(), f[cols].mean())
    print(f.groupby(f.fecha.str[:4])[cols].mean())
    print("paired", f.fill_out.sum(), "strict", f[f.through][cols].mean())
    print("trades", f.groupby(["coin", "fecha"]).ngroups)
    d[
        ["coin", "fecha", "side", "r", "fill", "through", "fill_out", "gross", *cols]
    ].to_csv(ROOT / "escenarios55.csv", index=False)


if __name__ == "__main__":
    main()
