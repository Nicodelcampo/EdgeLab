"""Tanda 3 bis: R4 (reversión de madrugada con tamaño por volatilidad) en el contado de 2018-01 a 2020-06, una sola lectura."""
import base

ORIG = base.TMP
from con_stop import *  # noqa: E402,F401,F403


def usar_contado():
    base.TMP = ORIG / "contado"
    base.DESDE, base.PISO = "201801", 1e6
    base.OTROS |= {"PAXUSDT", "USDSUSDT", "USDSBUSDT", "EURUSDT", "AUDUSDT", "GBPUSDT", "TUSDUSDT", "USDCUSDT", "BUSDUSDT"}
    base.grupos = lambda: {p.stem[4:]: "CONTADO" for p in base.TMP.glob("v15_*.npz")}
    f = base.TMP / "funding.parquet"
    if not f.exists():
        pd.DataFrame(dict(s=pd.Series(dtype=str), t=pd.Series(dtype="int64"), f=pd.Series(dtype=float))).to_parquet(f)


def una(solo, nombre, R):
    import con_stop, madrugada
    g = base.grupos()
    d = np.unique(base.diario().d)
    di = np.array([v for v in d if g.get(pd.Timestamp(int(v), unit="D").strftime("%Y%m")) in solo])
    bl = list(base.bloques(set(solo)))
    q = operaciones(solo, 2, 16, 2.0, 32, bl=bl)
    con_stop.diario = base.diario
    sb = con_stop.recorrido(q)
    z = frenar(q, bl, k=2)
    x = 1e4 * (q.r + q.f - q.l * (q.btc - q.fb))
    e = 1e4 * (q.r + q.f - q.m)
    dia = (q.t // 86400).values
    comun = dict(datos=nombre, exc=e.mean(), t_exc=t_dia(e.values, dia)[1], exc_mediana=e.median(), exc_recortado=e.clip(-500, 500).mean(),
                 t_recortado=t_dia(e.clip(-500, 500).values, dia)[1])
    R.append(dict(regla="R4", **comun, **ficha3(q, sb, di)))
    R.append(dict(regla="R4f", **comun, **ficha3(z, con_stop.recorrido(z), di)))
    s = serie3(q, sb)[0]
    s.index = pd.to_datetime(s.index, unit="D").strftime("%Y-%m-%d")
    s[["bruto", "neto"]].reindex(pd.to_datetime(di, unit="D").strftime("%Y-%m-%d")).fillna(0).to_csv(ORIG / f"serie_R4_{nombre}.csv", index_label="fecha", float_format="%.6f")


if __name__ == "__main__":
    R = []
    g0, d0 = base.grupos, (base.DESDE, base.PISO)
    for s in ("ELEGIR", "PROBAR", "RECIENTE"):
        una([s], s, R)
    usar_contado()
    una(["CONTADO"], "CONTADO", R)
    R = pd.DataFrame(R)
    R.to_csv(AQUI / "PRUEBA_R4.csv", index=False, float_format="%.3f")
    pd.set_option("display.width", 280)
    print(R.round(2).to_string(index=False))
