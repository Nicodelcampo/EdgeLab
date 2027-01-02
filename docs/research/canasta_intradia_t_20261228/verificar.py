"""K68: excluye — parte de las operaciones ya limpias de `leer.py`. Rehace el neto de T+R+Z sin el camino por minutos y lo compara con las mismas entradas y salidas con el lado al azar. No elige nada. Uso: verificar.py CARPETA_LOCAL"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.holdout import a5_bloque

AQUI = Path(__file__).resolve().parent


def main(local):
    _, f, b, D = pd.read_pickle(local / "CANASTA_LECTURA.pkl"); R = json.loads((AQUI / "RESULTADO.json").read_text(encoding="utf-8")); c = costos.friccion_rt_usd("MNQ", "base"); n = np.isin(b, ("REP", "HOLDOUT")); X = pd.concat([D[k].assign(regla=k) for k in "TRZ"]); X = X[(X.fecha >= 20200101) & X.fecha.map(a5_bloque).isin(("REP", "HOLDOUT"))]; assert X.fecha.isin(f[n]).all() and X.fecha.max() < 20261001
    u = 2 * 28402.75 / X.precio; g = np.random.default_rng(3); neto = X.bruto * u - c; dias = int(n.sum()); az = np.array([((X.bruto * u * g.choice((-1, 1), len(X))) - c).sum() for _ in range(5000)]); v = pd.read_pickle(local / "T_LECTURA.pkl"); v = v[v.fecha >= 20200101]; t = X[X.regla == "T"]
    cual = neto.groupby(X.regla).sum() / dias * 21; lado = neto.groupby(X.lado).sum() / dias * 21; mes = neto.groupby(X.fecha // 100).sum(); Y = dict(usd_mes=round(neto.sum() / dias * 21), usd_mes_leido=R["NUEVOS"]["TRZ"]["usd_mes"], ops=len(X), ops_mes=round(len(X) / dias * 21, 1), p_lado_al_azar=round(float(((az >= neto.sum()).sum() + 1) / 5001), 4), lado_al_azar_usd_mes=round(az.mean() / dias * 21), pone={k: round(x) for k, x in cual.items()}, compras=round(lado[1]), ventas=round(lado[-1]), meses_ganados=round(float((mes > 0).mean()), 2), dias_en_que_coinciden_dos_o_mas=round(float((X.groupby("fecha").size() > 1).mean()), 2), T_igual_a_su_lectura=bool(len(t) == len(v) and np.array_equal(np.sort(t.fecha), np.sort(v.fecha))), conserva_de_DESC=round(R["NUEVOS"]["TRZ"]["usd_mes"] / R["DESC"]["TRZ"]["usd_mes"], 2))
    (AQUI / "VERIFICACION.json").write_text(json.dumps(Y, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"); print(Y)


if __name__ == "__main__": main(Path(sys.argv[1]))
