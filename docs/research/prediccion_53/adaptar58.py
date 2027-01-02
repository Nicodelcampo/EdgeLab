"""Decisión walk-forward DESC sobre flujos congelados y escenarios externos de costo."""

from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.costos import extremo_all_bp
from edgelab.holdout import mascara_a5_desc

ROOT = Path(__file__).parent


def forecast(t):
    rows = []
    for when, g in t.groupby("fecha"):
        prior = t[t.fecha + pd.Timedelta(days=7) < when]
        if len(prior) < 40:
            continue
        mu = prior.gross.mean()
        for high, d in g.groupby("high_signal"):
            sub = prior[prior.high_signal == high]
            rows.append(
                d.assign(
                    history=len(prior),
                    bucket=len(sub),
                    flat=mu,
                    pred=(sub.gross.sum() + 20 * mu) / (len(sub) + 20),
                )
            )
    return pd.concat(rows, ignore_index=True)


def route(gross, entry, prob, cost):
    value = gross - entry
    maker = prob * (value - cost)
    taker = value - entry
    return np.where(
        (taker <= 0) & (maker <= 0), "skip", np.where(taker > maker, "take", "post")
    )


def calibration(s):
    active = s.hit & (s.action != "fuera")
    cost = s.old.where(s.action == "original", s.new).where(active)
    return active.mean(), cost.fillna(cost.max()).where(active).mean()


def main():
    t = pd.read_csv(ROOT / "flujos.csv").merge(
        pd.read_csv(ROOT / "senal58.csv"), validate="one_to_one"
    )
    t.fecha = pd.to_datetime(t.fecha)
    assert len(t) == 352 and mascara_a5_desc(t.fecha.dt.strftime("%Y%m%d")).all()
    t["high_signal"] = t.signal.abs() >= 6
    d = forecast(t).merge(
        pd.read_csv(ROOT / "libros.csv").query("usd==100")[["coin", "hl_bp", "bn_bp"]],
        validate="many_to_one",
    )
    events = pd.read_csv(ROOT / "eventos57.csv").query("delay==500")
    a, b = [g for _, g in events.groupby("r")]
    pa, ca = calibration(a)
    pb, cb = calibration(b)
    print("cal", pa, ca, pb, cb)
    d["entry"] = extremo_all_bp(d.x0, d.y0, d.hl_bp / 2, d.bn_bp / 2)
    d["exit"] = extremo_all_bp(
        d.x0 * d.hl_ratio, d.y0 * d.bn_ratio, d.hl_bp / 2, d.bn_bp / 2
    )
    d["route"] = route(d.pred, d.entry, pa, ca)
    d["control"] = route(d.flat, d.entry, pa, ca)
    print(
        d.groupby("high_signal").agg(
            n=("gross", "size"),
            forecast=("pred", "mean"),
            gross=("gross", "mean"),
            fund=("fund_hl", "mean"),
        )
    )
    active = b.hit & (b.action != "fuera")
    cost = b.old.where(b.action == "original", b.new).where(active)
    b = b.assign(fill=active, paid=cost.fillna(cost.max()).where(active, 0))
    matched = b.groupby(["coin", "side"])[["fill", "paid"]].mean().reset_index()
    out = []
    for label, x in [
        ("pool", d.assign(fill=pb, paid=pb * cb)),
        ("matched", d.merge(matched, on=["coin", "side"], validate="many_to_one")),
    ]:
        for name, action in [
            ("adapt", x.route),
            ("flat", x.control),
            ("uniform", route(x.pred, 16, pa, ca)),
            ("taker", "take"),
            ("maker", "post"),
            ("none", "skip"),
        ]:
            z = x.assign(action=action)
            z["p"] = np.select(
                [z.action == "take", z.action == "post"], [1, z["fill"]], 0
            )
            fee = np.select(
                [z.action == "take", z.action == "post"], [z.entry, z.paid], 0
            )
            z["bruto"] = z.p * z.gross
            z["net"] = z.bruto - z.p * z.exit - fee
            if label == "pool" and name in ("adapt", "flat", "uniform"):
                d["net_" + name] = z.net
            z["stress"] = z.net - 4 * z.p
            z["low_net"] = z.net + z.p * (z.low - z.gross)
            for period, r in [("all", z), *z.groupby(z.fecha.dt.strftime("%Y-%m"))]:
                out.append(
                    [
                        label,
                        name,
                        period,
                        len(r),
                        (r.action == "take").sum(),
                        (r.action == "post").sum(),
                        (r.action == "skip").sum(),
                        r.p.sum(),
                        r.bruto.mean(),
                        r.net.mean(),
                        r.stress.mean(),
                        r.low_net.mean(),
                    ]
                )
    y = pd.DataFrame(
        out,
        columns=[
            "cost",
            "policy",
            "period",
            "n",
            "take",
            "post",
            "skip",
            "fills",
            "gross",
            "net",
            "stress",
            "low",
        ],
    )
    d.to_csv(ROOT / "decisiones58.csv", index=False)
    y.to_csv(ROOT / "resumen58.csv", index=False)
    print(y[y.period == "all"].round(3).to_string(index=False))
    print(y[(y.policy == "adapt") & (y.cost == "pool")].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
