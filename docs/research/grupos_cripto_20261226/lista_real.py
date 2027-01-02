"""XS_TAKER_FLOW_7D congelada, sólo DESC, con y sin la lista mensual real. Uso: lista_real.py"""
# K68: ajusta — perpetuos, sin cambio de contrato.
import sys
import numpy as np, pandas as pd
sys.path[:0] = [".", "tools"]
import cripto_taker_auditoria_20261216 as A
from cripto_pit_v2 import TRADFI_EXCLUDE
from cripto_prop_hyro_20261215 import elegibles
from tools.evaluar_cripto_mn_4h1d_20261214 import cargar_paneles_diarios
from tools.evaluar_cripto_mn_baja_rotacion_20261214 import construir_senales_y_universo
pan = cargar_paneles_diarios(); D = construir_senales_y_universo(pan); D["bloques"] = np.where(D["bloques"] == "DESC", "DESC", "NO").astype(object); ret = D["ret_fwd"]; ix, co = ret.index, ret.columns
L = pd.DataFrame(True, ix, co); L[sorted((set(TRADFI_EXCLUDE) | A.TOKENIZADAS) & set(co))] = False; neto = ret - A.funding(ix, co).fillna(0.0)
u = pd.read_csv("docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv"); u = set(zip(u.mes, u.simbolo)); mes = ix.strftime("%Y-%m"); P = pd.DataFrame({k: [(m, k) in u for m in mes] for k in co}, ix); q30 = pan["qvol"].rolling(30, min_periods=20).mean().shift(1).reindex(index=ix, columns=co)
G = q30.where(L & ~P).rank(axis=1, ascending=False)
for n, ok, de in (("publicada, sólo DESC", L, None), ("con la lista real", L & P, None), ("publicada, sólo Bybit", elegibles(L, pan["qvol"].shift(1), 1), "2022-01-01"), ("lista real, sólo Bybit", elegibles(L, pan["qvol"].shift(1), 1) & P, "2022-01-01")):
    r, s, W, R = A.correr(D, neto, ok, desde=de); m = A.medidas(s.neto); dias = pd.DatetimeIndex(r["dias"]); f = ~P.reindex(dias).to_numpy(); g = W * R
    print(f"{n:26s} días {len(s)} anual {m['pct_anual']} % Sharpe {m['sharpe']} p {m['p']} | monedas por día {int((W != 0).sum(1).mean())} | peso en monedas que todavía no estaban en la lista {np.abs(W)[f].sum() / np.abs(W).sum():.0%}, su parte de la ganancia {g[f].sum() / g.sum():.0%}")
