"""K68: excluye — ver `piezas.py`. Paso 2 de IDEAS.md: quince factores conocidos a las 18:00 sobre lo propio de NQ de noche, solos y cruzados con SOBRE y SUBE; sólo DESC. Uso: factores.py CARPETA_LOCAL"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI)]
from piezas import EPOCAS, S, corrimiento, regresion  # noqa: E402


def quince(M):
    """Valor de cada factor en la sesión que se opera; todo sale de la víspera o de antes."""
    a = S.ancho_sesion(M); c = pd.Series(M.ultimo(960) - corrimiento(M)); ap = M.primera(M.O, 570, 5); ci = M.ultimo(960); b = S._cboe(); v = b.vix_close.dropna(); vis = lambda x: S._de_la_vispera(M, x); o = S._opciones_diarias(); p = lambda x: M.previo(np.asarray(x, float))
    F = dict(vix=vis(v), vix_5d=vis(np.log(v / v.shift(5))), vix_media10=vis(v / v.rolling(10).mean()), vix9d_vix=vis((b.vix9d_close / b.vix_close).dropna()), noche_anterior=p((ap - M.primera(M.O, -355, 10)) / a), cuerpo=p((ci - ap) / a), lugar_cierre=p(S._ibs(M, "ultima")), ultima_media_hora=p((ci - M.ultimo(930)) / a), cambio_5d=p((c - c.shift(5)) / a), dist_200=p((c - c.rolling(200).mean()) / a), skew25=vis(o.skew25), prima_qqq=vis(o.qqq_prima), gamma=vis(o.gamma_spy))
    F = {k: S._rango_previo(x) - .5 for k, x in F.items()}; return pd.DataFrame(F | dict(fin_de_mes=S.cambio_de_mes(M)["activa"] - .5, vispera_fed=S.pre_fomc(M)["activa"] - .5), index=M.ses)


def main(local):
    P = pd.read_pickle(Path(local) / "PIEZAS.pkl"); X = quince(S.cargar_con_pasado("NQ", ("DESC",))).reindex(P.index); e = (P.SOBRE * P.SUBE).to_numpy(); A = []; imp = P.index // 10000 % 2 == 1; cortes = [np.ones(len(P), bool), imp, ~imp] + [(P.index >= a) & (P.index < b) for a, b in EPOCAS.values()]
    for q in ("propio_noche", "NQ_noche"):
        y = P[q].to_numpy()
        for n in X:
            x = X[n].to_numpy(); Z = np.c_[x, e - e.mean(), x * (e - e.mean())]; R = [regresion(y[k], Z[k]) if np.isfinite(x[k]).sum() > 60 else (np.full(4, np.nan),) * 2 for k in cortes]
            for et, j in (("solo", 1), ("cruce", 3)): A.append(dict(resultado=q, factor=n, efecto=et, n=int(np.isfinite(x).sum()), coef=R[0][0][j], t=R[0][1][j], t_impares=R[1][1][j], t_pares=R[2][1][j], **{f"t_{z}": r[1][j] for z, r in zip(EPOCAS, R[3:])}))
    A = pd.DataFrame(A); s = np.sign(A[["t_e1", "t_e2", "t_e3"]].fillna(0)).sum(axis=1).abs(); A["pasa"] = ((A.t_impares.abs() >= 2.5) & (A.t_pares.abs() >= 2.5) & (A.t_impares * A.t_pares > 0)) | ((A.t.abs() >= 3.5) & (s == A[["t_e1", "t_e2", "t_e3"]].notna().sum(axis=1))); A.round(3).to_csv(AQUI / "2_FACTORES.csv", index=False); print(A.sort_values("t", key=abs, ascending=False).round(2).to_string())


if __name__ == "__main__": main(sys.argv[1])
