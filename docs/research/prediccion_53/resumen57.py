"""Resumen por captura y latencia. Los faltantes conservan su conteo."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent


def summarize(g):
    z = g[g.hit]
    keep = z[z.action == "original"]
    repl = z[z.action == "nueva"]
    paired = repl.dropna(subset=["new", "old"])
    saved = z[z.action != "original"]
    lost = z[z.action == "fuera"].old.dropna()
    usable = keep.old.dropna()
    retained = pd.concat([usable, paired.new])
    original = pd.concat([usable, paired.old])
    return {
        "intentos": len(g),
        "alarmas": g.alarm.sum(),
        "cruces": len(z),
        "medidos": z.old.count(),
        "quieta": z.old.mean(),
        "siguen": len(keep),
        "medidos_cancel": len(usable),
        "cancel": usable.mean(),
        "evitados": saved.old.mean(),
        "recuperados": len(repl),
        "pares": len(paired),
        "recotizar": retained.mean(),
        "ahorro_pareado": (original.sum() - retained.sum()) / len(retained)
        if len(retained)
        else float("nan"),
        "mejora_repuestos": (paired.old - paired.new).mean(),
        "perdidos_medidos": len(lost),
        "umbral_recotizar": (lost.sum() + (paired.old - paired.new).sum()) / len(lost)
        if len(lost)
        else float("nan"),
        "rechazados": len(z) - len(keep) - len(repl),
        "avisos_tarde": (z.alarm & (z.lead <= 0)).sum(),
        "en_vuelo": (z.lead.gt(0) & z.lead.le(z.delay)).sum(),
    }


def main():
    x = pd.read_csv(ROOT / "eventos57.csv")
    rows = []
    for delay, g in x.groupby("delay"):
        for name, d in [("ambas", g), *g.groupby("r")]:
            rows.append({"delay": delay, "r": name, **summarize(d)})
    y = pd.DataFrame(rows)
    y.to_csv(ROOT / "resumen57.csv", index=False)
    print(y.round(3).to_string(index=False))
    a = x[(x.delay == 500) & x.alarm & (~x.hit | (x.lead > 0))]
    print(a.groupby([a.imbalance > 0, a.usage > 0]).hit.agg(["size", "mean"]))
    z = x[(x.delay == 500) & x.hit]
    jack = pd.DataFrame(
        [{"sin": c, **summarize(z[z.coin != c])} for c in sorted(z.coin.unique())]
    )
    print(jack[["ahorro_pareado", "umbral_recotizar", "evitados"]].agg(["min", "max"]))
    print(a.groupby("r").agg({"usage": "median", "loss": "median"}))


if __name__ == "__main__":
    main()
