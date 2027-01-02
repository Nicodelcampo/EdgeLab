import sys
import zipfile

import numpy as np
import pandas as pd
from auditar53 import OUT, panel


def main(path):
    t = pd.read_csv(OUT / "flujos.csv")
    with zipfile.ZipFile(path) as z:
        for c, g in t.groupby("coin"):
            _, _, m = list(panel(z, c))[-1]
            t.loc[g.index, "side"] = -np.sign(
                m.d.rolling(3).mean().shift().loc[pd.to_datetime(g.fecha)].values
            )
    assert t.side.abs().eq(1).all()
    t[["coin", "fecha", "side"]].to_csv(OUT / "lados.csv", index=False)


if __name__ == "__main__":
    main(sys.argv[1])
