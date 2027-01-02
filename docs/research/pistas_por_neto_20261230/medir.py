"""K68: excluye — sólo usa el motor de fichas. Dos agregados sin leer y el orden por neto de todo lo medido con ficha. Uso: medir.py agregados | medir.py orden REPASO_OPS.parquet. Sólo DESC."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import fichas as F
from edgelab.sdk.tanda import exigir_subido

AQ = Path(__file__).resolve().parent; IDX = ["ES", "NQ", "YM", "RTY"]; EPOCAS = {"todo": 0, "2020+": 20200101, "2022+": 20220101}
LEIDAS = {"IBS10", "IBS10_HOY", "C2_VZ", "PRE_FOMC", "TESOROS_FIN_MES", "HABIL_DEL_MES", "CAIDA_FUERTE", "TERCER_VIERNES", "POSCIERRE", "DESINFLE_VOL", "CHOQUE_SPY", "PANICO", "DEVUELVE", "REVERSION_DE_DIA", "NOCHE_ARRIBA", "CONTEXTO_RUPTURA", "SIGUE_FED", "SIGUE_ASIA", "PAGO_JAPON", "REZAGO_FIN_MES", "IV_NASDAQ", "TEMPORADA_NKD", "JAPON_COMPUESTO", "CAMBIO_DE_MES", "DESCOMPRESION_VIX9D"}          # leídas en REP u HOLDOUT, o cerradas con una lectura propia


def signo(x, az, n=4000):
    """Media, t por mes y p de una serie por día, dando vuelta el signo de meses enteros."""
    x = x.dropna(); s = x.groupby(x.index // 100).sum().to_numpy(); t = s.sum() / np.sqrt((s ** 2).sum()); z = az.choice([-1., 1.], (n, len(s))) @ s / np.sqrt((s ** 2).sum()); return dict(dias=len(x), media=x.mean(), t=t, p=(1 + (z >= t).sum()) / (n + 1))


def dia(o, clase="EVENTO"): o = o[o.clase == clase]; return o.groupby("fecha").R.mean()


def agregados():
    az = np.random.default_rng(40); m = dict(mercados=IDX, ventana=["18:30", "15:55"], unidad="tr20"); i = dict(senal="IBS10", mercados=IDX, ventana=["09:30", "15:55"], unidad="tr20"); alguno = dict(senal="COMBINADA", parametros=dict(de=["PANICO", dict(senal="OPCIONES", parametros=dict(columna="qqq_prima", memoria="serie")), dict(senal="OPCIONES", parametros=dict(columna="skew25"))]))
    O = F.operaciones([dict(id="mitad", senal="MIEDO_UNICO", **m), dict(id="aviso", **alguno, **m), dict(id="mercado", **i), dict(id="limite", entrada=dict(limite_atr=.25, respaldo="12:00", peso_respaldo=0.), **i)], procesos=3); K = {k: o[o.clase == "EVENTO"].set_index(["fecha", "mercado"]).R for k, o in O.items()}; filas = []
    ab, av = K["mitad"], K["aviso"]; arriba = av[~av.index.isin(ab.index)]; assert ab.index.isin(av.index).mean() > .97, ab.index.isin(av.index).mean()
    li = K["limite"].reindex(K["mercado"].index).fillna(0.); print("se llena", round(float((li != 0).mean()), 3))
    for e, d in EPOCAS.items():
        s = lambda x: (y := x.groupby(level=0).mean())[y.index >= d]
        for n, x in (("mitad: la regla", ab), ("mitad: avisadas con el precio arriba", arriba), ("límite: la regla, por día con señal", li), ("límite: sólo las llenadas", li[li != 0]), ("límite: a mercado", K["mercado"]), ("límite menos mercado", li - K["mercado"])): filas.append(dict(que=n, desde=e, **signo(s(x), az)))
        a, b = s(ab), s(arriba); real = a.mean() - b.mean(); j = pd.concat([a, b]); w = np.r_[np.ones(len(a)), np.zeros(len(b))].astype(bool); mes = j.index.to_numpy() // 10000; z = []
        for _ in range(4000):          # reparte la etiqueta dentro de cada año
            q = w.copy()
            for y in np.unique(mes): k = np.flatnonzero(mes == y); q[k] = az.permutation(w[k])
            z.append(j.to_numpy()[q].mean() - j.to_numpy()[~q].mean())
        filas.append(dict(que="mitad: abajo menos arriba", desde=e, dias=len(j), media=real, p=(1 + (np.array(z) >= real).sum()) / 4001))
    R = pd.DataFrame(filas).round(4); R.to_csv(AQ / "AGREGADOS.csv", index=False); print(R.to_string())


def orden(ruta):
    az = np.random.default_rng(41); D = pd.read_parquet(ruta); D = D[D.clase == "EVENTO"].copy(); L = {}
    import json
    for p in sorted((AQ.parent).glob("*/FICHAS.json")):
        l = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(l, dict): L |= {f"{p.parent.name}|{f['id']}": F.completar(f) for f in F.expandir(l)}
    usa = lambda f: {f["senal"]} - {"COMBINADA"} | {x if isinstance(x, str) else x["senal"] for x in (f["parametros"].get("de", []) if f["senal"] == "COMBINADA" else [])}
    nuevas = {k for k, f in L.items() if not usa(f) & LEIDAS and f["unidad"] in ("atr20", "tr20", "sesion20")}; D = D[D.ficha.isin(nuevas) & D.usd.notna()]; st = D.ficha.map(lambda k: float(L[k]["stop_atr"]) if isinstance(L[k]["stop_atr"], (int, float)) else 1.); D["r"] = (D.bruto - D.costo_usd / D.usd) * st; D["idea"] = D.ficha.map(lambda k: F.grupo(L[k]))
    V = D.groupby(["idea", "ficha", "mercado", "fecha"]).r.sum().unstack([0, 1, 2]).sort_index(); V = V.loc[:, V.count() >= 100]; med = V.mean().groupby(level=0).median(); mes = np.unique(V.index.to_numpy() // 100, return_inverse=True)[1]; x = np.nan_to_num(V.to_numpy()); S = np.stack([np.bincount(mes, x[:, j]) for j in range(x.shape[1])], 1); c = V.count().to_numpy(); id_ = V.columns.get_level_values(0); peor = []
    for _ in range(1000): peor.append(pd.Series(az.choice([-1., 1.], len(S)) @ S / c).groupby(id_).median().max())
    rec = V[V.index >= 20200101].mean().groupby(level=0).median(); T = pd.DataFrame(dict(variantes=pd.Series(id_).value_counts(), neto_mediana=med, desde_2020=rec, mejor=V.mean().groupby(level=0).max(), ganan=(V.mean() > 0).groupby(level=0).mean(), dias=V.count().groupby(level=0).median())).sort_values("neto_mediana", ascending=False); T["p_contra_la_mejor"] = [(1 + (np.array(peor) >= v).sum()) / 1001 for v in T.neto_mediana]
    T.round(4).to_csv(AQ / "ORDEN.csv"); print(len(nuevas), "fichas,", V.shape[1], "series,", len(T), "ideas; tope al azar", round(float(np.quantile(peor, .95)), 4)); print(T.round(3).to_string())


if __name__ == "__main__": exigir_subido(AQ); agregados() if sys.argv[1] == "agregados" else orden(sys.argv[2])
