import sys
import zipfile

import pandas as pd
from auditar53 import OUT, panel


def main(path):
    t = pd.read_csv(OUT / "lados.csv")
    with zipfile.ZipFile(path) as z:
        for c, g in t.groupby("coin"):
            _, _, m = list(panel(z, c))[-1]
            t.loc[g.index, "signal"] = (
                m.d.rolling(3).mean().shift().loc[pd.to_datetime(g.fecha)].values
            )
    assert (t.side * t.signal <= -3).all()
    t.to_csv(OUT / "senal58.csv", index=False)


if __name__ == "__main__":
    main(sys.argv[1])
