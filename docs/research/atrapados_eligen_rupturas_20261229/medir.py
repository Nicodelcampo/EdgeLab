"""K68: no aplica — usa operaciones ya armadas (ORB_NQ, RUPTURA_PREVIA y T en DESC, listas locales). Uso: medir.py TRES.pkl -> TABLA.csv, sólo agregados."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import causa as K, cot


def lugar(fechas):
    """Lugar (0 a 1) de los fondos entre sus 156 informes, con el último publicado antes de cada fecha."""
    x = cot.neto("NQ", "especulador"); r = cot.publica_desde(x.rolling(156, min_periods=104).rank(pct=True)).dropna(); z = pd.DataFrame(dict(f=r.index.as_unit("ns"), r=r.to_numpy())); f = pd.DataFrame(dict(f=pd.to_datetime(pd.Series(fechas).astype(str)).dt.as_unit("ns"))).reset_index(names="k").sort_values("f")
    return pd.merge_asof(f, z, on="f", tolerance=pd.Timedelta(days=7), allow_exact_matches=False).sort_values("k").r.to_numpy(float)


def main():
    az = np.random.default_rng(29); F = []
    for k, x in pd.read_pickle(sys.argv[1]).items():
        x = x.reset_index(drop=True); w = lugar(x.fecha); w = np.where(x.lado > 0, w, 1 - w); x = pd.DataFrame(dict(fecha=x.fecha, lado=x.lado, bruto=x.b, costo=x.costo, tam=1., clase=np.where(w <= 1 / 3, 1., np.where(w >= 2 / 3, 0., np.nan)))).dropna().sort_values("fecha")
        for n, q in (("todas", x.lado != 0), ("compras", x.lado > 0), ("ventas", x.lado < 0), ("antes de 2020", x.fecha < 20200101), ("desde 2020", x.fecha >= 20200101)):
            y = x[q]; g = (y.bruto - y.costo).groupby(y.clase); F.append(dict(regla=k, corte=n, n_atrapa=int((y.clase == 1).sum()), n_acompana=int((y.clase == 0).sum()), atrapa=g.mean().get(1.), acompana=g.mean().get(0.), diferencia=g.mean().get(1.) - g.mean().get(0.), p_causa=K.p_causa(y, az)))
    T = pd.DataFrame(F).round(4); T.to_csv(Path(__file__).resolve().parent / "TABLA.csv", index=False); print(T.to_string())


if __name__ == "__main__": main()
