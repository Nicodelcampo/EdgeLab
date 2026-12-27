"""¿El cruce a ciegas ve una ventaja si la hay? Planta efectos conocidos en series al azar y también pasa por el mismo aparato el IBS y el VIX. Uso: potencia.py panel.npz

K68: excluye — usa el panel de ciego.py."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR)); import ciego as C  # noqa: E402

z = np.load(sys.argv[1], allow_pickle=True); ses, col, R = z["ses"], list(z["col"]), z["x"].astype(float); y = ses // 10000; R = R - pd.DataFrame(R).groupby(y).transform("mean").to_numpy(); par = y % 2 == 0; rng = np.random.default_rng(7); j = [i for i, c in enumerate(col) if c.endswith("|noche_y_dia")]; F = []
for ef in (0.05, 0.10, 0.15, 0.20, 0.30):
    for dias in (100, 250, 500, 1000):
        pasa = []
        for _ in range(400):
            i = rng.choice(j); ok = np.flatnonzero(np.isfinite(R[:, i])); s = rng.choice(ok, min(dias, len(ok)), replace=False); g = np.zeros(len(ses)); g[s] = 1; r = R[:, i] + ef * g; t = [(r[m & (g > 0)].mean() / r[m & (g > 0)].std() * (m & (g > 0)).sum() ** .5) for m in (par, ~par)]; pasa.append((min(t) > 2, min(t) > 2.94))
        F.append(dict(efecto_atr=ef, dias=dias, se_ve_t2=np.mean([a for a, _ in pasa]), supera_al_azar_p95=np.mean([b for _, b in pasa])))
T = pd.DataFrame(F); T.round(2).to_csv(DIR / "POTENCIA.csv", index=False, lineterminator="\n"); print(T.pivot(index="dias", columns="efecto_atr", values="supera_al_azar_p95")); print(T.pivot(index="dias", columns="efecto_atr", values="se_ve_t2"))
from edgelab.sdk import senales as S  # noqa: E402
M = S.cargar_con_pasado("NQ", ("DESC",)); g = pd.Series(S.panico(M)["activa"], index=M.ses).reindex(ses).to_numpy(bool); r = R[:, col.index("NQ|noche_y_dia")]
for n, m in (("pares", par), ("impares", ~par)): x = r[m & g & np.isfinite(r)]; print("PANICO en NQ,", n, len(x), round(x.mean(), 3), "t", round(x.mean() / x.std() * len(x) ** .5, 2))
