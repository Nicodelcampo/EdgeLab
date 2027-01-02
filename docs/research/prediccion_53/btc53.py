from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.costos import taker_kxbtc15m_centavos

root = Path(__file__).parent
x = pd.read_csv(root / "muestra.csv")
print(pd.crosstab(x.kalshi, x.poly))
x = x[(x.ask5 + x.bid5 != 100) & (x.ask5 >= x.bid5) & (x.ask6 >= x.bid6)]
for fav in [True, False]:
    up = (x.ask5 + x.bid5 > 100) == fav
    cost = np.where(up, x.ask6, 100 - x.bid6)
    gross = (up == x.kalshi) * 100 - cost
    net = gross - [taker_kxbtc15m_centavos(p) for p in cost]
    print(
        fav,
        len(net),
        gross.mean(),
        net.mean(),
        net.mean() - 1,
        net.groupby(x.ny.str[:10]).sum().sem() * x.ny.str[:10].nunique() / len(net),
    )
