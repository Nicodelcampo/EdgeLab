"""¿Qué se calculó mal, o no se pudo ver, por cargar sólo DESC? La misma regla en los mismos días de DESC, con dos historiales por detrás: sólo DESC (como se exploró) y completo.
Los precios de otros bloques entran sólo como pasado del indicador; se muestran únicamente operaciones que entran y salen en DESC. TERMINAL no se carga.
K68: excluye — hereda las sesiones del motor; las series de memoria larga ponen en cero el salto del cambio de contrato."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

TODO = ("DESC", "REP", "HOLDOUT", "EMBARGO"); GRUPO = {**dict.fromkeys(("ES", "NQ", "YM", "RTY", "EMD"), "indices"), **dict.fromkeys(("GC", "SI", "HG"), "metales"), **dict.fromkeys(("CL", "NG"), "energia"), **dict.fromkeys(("ZN", "ZB"), "bonos")}


def serie(M):
    """Precio de las 15:55 encadenado sin el salto del cambio de contrato, conocido la víspera."""
    c = pd.Series(M.ultimo(955)).ffill(); r = np.log(c).diff().fillna(0.0).to_numpy().copy(); r[np.asarray(M.empalme, bool)] = 0.0; return pd.Series(np.r_[np.nan, np.cumsum(r)[:-1]])


def larga(tipo):
    def f(M):
        x = serie(M); n = {"MM200": 200, "MM50": 50, "MOM250": 250, "MOM60": 60}.get(tipo)
        if tipo.startswith("MM"): y = x - x.rolling(n).mean()
        elif tipo.startswith("MOM"): y = x - x.shift(n)
        elif tipo.startswith("DONCH"): n = int(tipo[5:]); a, b = x.shift(1).rolling(n).max(), x.shift(1).rolling(n).min(); y = (x > a).astype(float) - (x < b).astype(float); y[a.isna()] = np.nan
        elif tipo == "CERCA_MAX250": q = x - x.rolling(250).max(); y = (q > -.01).astype(float).where(q.notna())
        elif tipo == "LEJOS_MAX250": q = x - x.rolling(250).max(); y = (q < -.10).astype(float).where(q.notna())
        elif tipo == "BAJA5_SOBRE_MM200": q = x - x.rolling(200).mean(); y = ((q > 0) & (x <= x.rolling(5).min())).astype(float).where(q.notna())
        elif tipo == "BAJA5_BAJO_MM200": q = x - x.rolling(200).mean(); y = ((q < 0) & (x <= x.rolling(5).min())).astype(float).where(q.notna())
        y = y.to_numpy(float); return dict(activa=np.isfinite(y) & (y != 0), valida=np.isfinite(y), lado=np.where(y < 0, -1.0, 1.0))
    return f


LARGAS = ("MM200", "MM50", "MOM250", "MOM60", "DONCH20", "DONCH55", "CERCA_MAX250", "LEJOS_MAX250", "BAJA5_SOBRE_MM200", "BAJA5_BAJO_MM200")
for t in LARGAS: S.SENALES[f"L_{t}"] = S.Senal(larga(t), S.FUTUROS_16, S.M0, "historia_oculta_20261226")


def lista() -> list[dict]:
    hay = {p.name.split("_")[0] for p in (S.raiz_datos() / "m1nt8").glob("*_M1_nonadj_utc.parquet")}; out = []
    for e in json.loads((ROOT / "config/estrategias.json").read_text(encoding="utf-8"))["estrategias"]: out.append(dict(e["ficha"], id="V:" + e["id"], desde=e.get("desde") or 0))
    for k, s in S.SENALES.items():
        c = s.desde; a = "18:05" if c <= S.M0 or c >= 950 else f"{(c + 2) % 1440 // 60:02d}:{(c + 2) % 60:02d}"
        for v in ([["18:05", "15:55"], ["09:31", "15:55"]] if k.startswith("L_") else [[a, "15:55"]]): out.append(dict(id=("L:" if k.startswith("L_") else "C:") + k + ("@dia" if v[0] == "09:31" and k.startswith("L_") else ""), senal=k, mercados=list(s.mercados), ventana=v, desde=0))
    for f in out: f["mercados"] = [m for m in f["mercados"] if m in hay]
    return [f for f in out if f["mercados"]]


def uno(sym):
    out, err = [], []
    for h, bl in (("solo_desc", ("DESC",)), ("completa", TODO)):
        M = S.cargar(sym, bl)
        for f in lista():
            if sym not in f["mercados"]: continue
            g = {k: v for k, v in f.items() if k != "desde"}
            try:
                c = F.completar(g); o = F.operar(M, c, detalle=bool(c["salida_dias"])); o = o[(o.bloque == "DESC") & (o.fecha.astype(int) >= f["desde"])]; o = o[[a5_bloque(int(x)) == "DESC" for x in o.fecha]]
                if c["salida_dias"]: o = o[[a5_bloque(int(x)) == "DESC" for x in o.fecha_sal]]
                out.append(o[["fecha", "clase", "lado", "bruto", "costo", "R"]].assign(id=f["id"], mercado=sym, historia=h))
            except Exception as e: err.append((f["id"], sym, h, repr(e)[:110]))
        del M
    return pd.concat(out), err


def cuenta(o):
    e = o[o.clase == "EVENTO"]
    if not len(e): return dict(ops=0, dias=0, bruto=np.nan, neto=np.nan, costo=np.nan, t=np.nan, sin_senal=np.nan)
    d = e.groupby("fecha").R.mean(); return dict(ops=len(e), dias=len(d), bruto=e.bruto.mean(), neto=e.R.mean(), costo=e.costo.mean(), t=d.mean() / d.std() * len(d) ** .5 if len(d) > 2 else np.nan, sin_senal=(o[o.clase == "NADA"].bruto.mean()))


def resumir(T):
    T["grupo"] = T.mercado.map(GRUPO).fillna("monedas"); rows = []
    for k, x in T.groupby("id"):
        for g, y in ([("todos", x)] if not k.startswith("L:") and k != "C:SIEMPRE" else x.groupby("grupo")):
            H = {h: y[y.historia == h] for h in ("solo_desc", "completa")}; a, b = (cuenta(v) for v in H.values()); p = [set(map(tuple, v[v.clase == "EVENTO"][["fecha", "mercado", "lado"]].to_numpy())) for v in H.values()]
            rows.append(dict(id=k, grupo=g, comunes=len(p[0] & p[1]), sobran=len(p[0] - p[1]), faltaban=len(p[1] - p[0]), **{f"{q}_desc": v for q, v in a.items()}, **{f"{q}_comp": v for q, v in b.items()}))
    pd.DataFrame(rows).round(4).to_csv(DIR / "COMPARACION.csv", index=False, lineterminator="\n")


if __name__ == "__main__":
    if sys.argv[2:] != ["resumir"]:
        syms = sorted({m for f in lista() for m in f["mercados"]}, key=lambda m: m not in S.INDICES)
        with ProcessPoolExecutor(3) as ex: R = list(ex.map(uno, syms))
        pd.concat([r[0] for r in R], ignore_index=True).to_pickle(sys.argv[1]); E = [e for r in R for e in r[1]]; print("no corrieron", sorted({(e[0], e[3]) for e in E}))
    resumir(pd.read_pickle(sys.argv[1]))
