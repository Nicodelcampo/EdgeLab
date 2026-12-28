"""K68: excluye — la sesión del empalme y la siguiente. ¿El módulo O agrega algo a comprar NQ todas las noches? Mismas horas (18:00 a 9:30, demoras y noches sin señal); sólo DESC. Uso: noche.py CARPETA_GRUPO CARPETA_MODULOS"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / "grupo_rupturas_20261228")]
from grupo import CORTE, azar, diferencia, linea, tablas  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.sdk import senales as S  # noqa: E402


def main(D, todas):
    x = next(x for n, s, M, x in tablas(todas) if n == "O"); con = set(x.fecha); F = []
    for s, k in (("NQ", "MNQ"), ("ES", "MES"), ("YM", "MYM"), ("RTY", "M2K")):
        M = S.cargar_con_pasado(s, ("DESC",)); a, e = S.ancho_sesion(M), M.empalme.copy(); e[1:] |= M.empalme[:-1]; ci = M.ultimo(960); hoy = ci[np.isfinite(ci) & M.pedidas()][-1]; fr = costos.friccion_rt_usd(k, "base") / (costos.tick_value_usd(k) / costos.tick_size(k)); sal = M.primera(M.O, 570, 5)
        for h in (-360, -355, -330, -300, 0):
            en = M.primera(M.O, h, 10); extra = 7.1 * costos.tick_size(k) if s == "NQ" and h == -360 else 0.0; ok = M.pedidas() & ~e & np.isfinite(a + en + sal) & (M.ses >= 20100601); f = M.ses[ok]; d = ((sal - en) / a - (fr + extra) * en / hoy / a)[ok]; w = np.isin(f, list(con))
            for q, z in (("desde 2018", f >= CORTE), ("antes", f < CORTE)): b, t = diferencia(d[z], w[z], f[z]); r = dict(mercado=s, entra=f"{h // 60 % 24:02d}:{h % 60:02d}", etapa=q, n=int((w & z).sum()), con=d[w & z].mean(), t_con=linea(d[w & z], np.where(f[w & z] > 0, 20200101 + np.arange((w & z).sum()), 0))["t"], sin=d[~w & z].mean(), t_sin=d[~w & z].mean() / d[~w & z].std() * (~w & z).sum() ** .5, dif=b, t_dif=t, p=(azar(d[z], w[z], f[z], np.zeros(z.sum()), 500) >= b).mean()); F.append(r)
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "NOCHE.csv", index=False); print(F.round(3).to_string())


if __name__ == "__main__": main(Path(sys.argv[1]), Path(sys.argv[2]))
