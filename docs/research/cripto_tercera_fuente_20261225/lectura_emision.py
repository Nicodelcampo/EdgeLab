"""¿La emisión dice algo, o sólo repite la tendencia? Retorno bruto de BTC+ETH mitad y mitad en días con y sin señal, dentro de los días en que la señal existe.
Uso: python lectura_emision.py <carpeta temporal>"""
import numpy as np
import pandas as pd

import medir as M

st = M.lee("stable").reindex(M.DD).sum(axis=1, min_count=1); L = np.log(st.where(st > 0)).to_numpy(); F = []
R = .5 * M.RET["BTC"] + .5 * M.RET["ETH"]; tr = .5 * (M.retro(M.B["BTC"], 7) + M.retro(M.B["ETH"], 7)); a, b = M.atras(1), M.atras(8); g = np.where(b >= 0, L[a] - L[b], np.nan) / 7; A = M.DD.year
for n, q in (("2018-2021", A < 2022), ("2022-2026", A >= 2022)):
    ok = q & np.isfinite(g) & np.isfinite(R) & np.isfinite(tr)
    for k, z in (("todos", ok), ("precio subió en 7 días", ok & (tr > 0)), ("precio bajó en 7 días", ok & (tr <= 0))):
        x, y = R[z & (g > 5e-4)], R[z & (g <= 5e-4)]; F.append(dict(periodo=n, dias=k, n_con=len(x), n_sin=len(y), con_pb=round(x.mean() * 1e4, 1), sin_pb=round(y.mean() * 1e4, 1), dif_pb=round((x.mean() - y.mean()) * 1e4, 1), t_dif=round((x.mean() - y.mean()) / (x.var() / len(x) + y.var() / len(y)) ** .5, 2)))
    X = np.column_stack([np.ones(ok.sum()), g[ok] / g[ok].std(), tr[ok] / tr[ok].std()]); be = np.linalg.lstsq(X, R[ok], rcond=None)[0]; e = R[ok] - X @ be; V = np.linalg.inv(X.T @ X); V = V @ (X.T * e ** 2 @ X) @ V
    F.append(dict(periodo=n, dias="regresión: emisión y precio de 7 días juntos (pb por desvío)", con_pb=round(be[1] * 1e4, 1), sin_pb=round(be[2] * 1e4, 1), t_dif=round(be[1] / V[1, 1] ** .5, 2)))
D = pd.DataFrame(F); D.to_csv(M.A / "EMISION_CON_Y_SIN.csv", index=False); print(D.to_string(index=False))
