"""De uno a tres contratos 6J con YEN_PAGO sumados al micro de ORB_NQ en una cuenta Lucid Flex 50K (bolsillo de 500 USD, 12 meses). No abre HOLDOUT: usa las operaciones DESC y REP ya publicadas del yen y las DESC de ORB_NQ. Uso: cuenta.py → CUENTA.csv, POTENCIA.csv

Las dos series se remuestrean por separado, cada una con su frecuencia: el yen por mes entero (son dos fechas por mes) y ORB_NQ en bloques de 10 días.
K68: excluye — las operaciones publicadas ya salen sin sesiones de cambio de contrato."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), str(DIR.parent / "orb_ejecucion_cuenta_20261227"), str(DIR.parent / "canon_props_intradia_20261225")]
import cuenta as CU  # noqa: E402
import rotacion as RT  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import calendario_japon as CJ, senales as S  # noqa: E402

PLAN = RT.lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2)      # Lucid Flex 50K, un micro de ORB_NQ
PUNTO = 12_500_000.0; N, H, DM = 2000, 252, 21


def yen():
    """Operaciones publicadas desde 2020 en dólares por contrato 6J: neto y peor momento."""
    o = pd.read_csv(DIR.parent / "yen_pago_rep_20261226/OPS.csv.gz"); o = o[(o.clase == "EVENTO") & (o.fecha >= 20200101)].copy(); r = o.unidad * .5 * PUNTO; o["usd"], o["lo"], o["riesgo"] = o.R * r, np.minimum(-(o.mae + o.costo) * r, np.minimum(o.R * r, 0)), r
    return o


def potencia():
    o = pd.read_csv(DIR.parent / "yen_pago_rep_20261226/OPS.csv.gz"); r = o[(o.clase == "EVENTO") & (o.bloque == "DESC")].R.to_numpy(); M = S.cargar_con_pasado("6J", ("DESC",)); b = {int(s): x for s, x in zip(M.ses, M.bloque)}
    ho = [x for x in CJ.dias_de_pago(2006, 2026) if x in b and b[x] == "HOLDOUT"]; assert all(a5_bloque(x) == "HOLDOUT" for x in ho); n, g, f = len(ho), np.random.default_rng(1), []          # sólo cuenta fechas
    for nom, m in (("DESC", r.mean()), ("REP", .1305), ("mitad de DESC", r.mean() / 2), ("sin ventaja", 0.0)):
        X = g.choice(r - r.mean() + m, (20000, n)); t = X.mean(1) / (X.std(1, ddof=1) / n ** .5); f.append(dict(efecto=nom, R=m, fechas=n, desde_2020=sum(x >= 20200101 for x in ho), pasa_005=(t > 1.66).mean(), pasa_0025=(t > 1.98).mean(), gana_neto=(X.mean(1) > 0).mean()))
    return pd.DataFrame(f).round(3)


def main():
    T = potencia(); T.to_csv(DIR / "POTENCIA.csv", index=False, lineterminator="\n"); print(T.to_string()); o = yen(); print(f"yen desde 2020: {len(o)} ops, {o.usd.mean():.0f} USD/op, riesgo {o.riesgo.median():.0f} (últimas 20: {o.riesgo.tail(20).median():.0f}), peor momento {o.lo.min():.0f}, por bloque {o.groupby('bloque').usd.agg(['size', 'mean']).round(0).to_dict()}")
    d, _ = CU.dias(); op = d.R.notna().to_numpy(); d = d.fillna(0.0); g = np.random.default_rng(7); n = len(d); base = (d.R * d.usd).to_numpy(); media = d.R[op].mean()
    J = ((g.integers(0, n, (N, H // 10 + 1))[:, :, None] + np.arange(10)) % n).reshape(N, -1)[:, :H]; mes = o.fecha // 100; ms = mes.unique(); pagos = {m: q[["usd", "lo"]].to_numpy() for m, q in o.groupby(mes)}; Y = np.zeros((N, H, 2)); Yo = np.zeros((N, H), bool)
    for i in range(N):
        for k, m in enumerate(g.choice(ms, H // DM)):
            for j, v in enumerate(pagos[m][-2:][::-1]): Y[i, k * DM + DM - 1 - 5 * j] = v; Yo[i, k * DM + DM - 1 - 5 * j] = True                                    # último hábil y, unos 5 hábiles antes, el día 25
    muestra = o.usd.mean(); f = []; idx = np.arange(N * H).reshape(N, H)
    for no, mo in (("ORB 0,137", .137), ("ORB 0,092", .092), ("ORB 0,021", .021), ("sin ORB", None)):
        if mo is None: p0 = l0 = np.zeros((N, H))
        else: corr = np.where(op, base[op].mean() * (1 - mo / media) + 2 * d.ops, 0.0); p = base - corr; l = np.minimum(np.minimum((d.lo * d.usd).to_numpy() - corr, p), 0); p0, l0 = p[J], l[J]
        for ny, my, cy in (("sin yen", None, 1), *((f"{c} yen {t}", v, c) for c in (1, 2, 3) for t, v in (("como desde 2020", muestra), ("a la mitad", muestra / 2), ("sin ventaja", 0.0)))):
            if mo is None and my is None: continue
            y, yl = (np.zeros((N, H)),) * 2 if my is None else (np.where(Yo, (Y[..., k] - muestra + my) * cy, 0.0) for k in (0, 1)); P, L = p0 + y, np.minimum(np.minimum(l0 + yl, p0 + y), 0)      # el peor momento de los dos se suma: conservador
            R = RT.rotar(idx, np.stack([P.ravel()] * 2), np.stack([L.ravel()] * 2), np.stack([PLAN]), np.zeros(1, np.int64), np.ones(1), np.ones(1), 500.0, 1.0, 1, 10, 10, 0, 1e18, 0, 0., 0., 0., -1, 10, 0); x = R[:, 1]
            f.append(dict(orb=no, yen=ny, neto12=x.mean(), mediana12=np.median(x), pierde=(x < 0).mean(), cobra=(R[:, 7] >= 0).mean(), compradas=R[:, 3].mean()))
    C = pd.DataFrame(f).round(3); C.to_csv(DIR / "CUENTA.csv", index=False, lineterminator="\n"); print(C.to_string())


if __name__ == "__main__": main()
