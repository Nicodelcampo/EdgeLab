"""Ruptura de los primeros 5 minutos con balance recién presentado: lectura única de REP con la regla congelada en DESC.

Uso: python leer.py ensayo <desc> | python leer.py bajar <rep> | python leer.py leer <desc> <rep>. `bajar` no calcula resultados.
Una fila por día: promedio de las operaciones de ese día, en % (1 R = 1 %). `R_adv` es la misma regla entrando un minuto tarde. NADA: las otras rupturas de las 20 acciones, sin balance.
K68: no aplica — acciones al contado; los días de división se sacan en `bajar.py`."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; BASE = DIR.parent / "acciones_rupturas_picos_20261226"; sys.path[:0] = [str(ROOT), str(BASE)]
import congelar as K  # noqa: E402
from edgelab.holdout import a5_bloque, a5_meses  # noqa: E402

M = K.M; BA = M.BA; DESDE = 20040901; MESES_REP = [(a, m) for a in range(2004, 2027) for m, c in sorted(a5_meses(a).items()) if c == "REP" and 200409 <= a * 100 + m <= 202603]


def sellos() -> None:
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")


def bajar(tmp: Path) -> None:
    """Un mes previo de historia y el mes REP. Cada mes REP se guarda con sus días REP; los previos sólo dan niveles, ATR y medias."""
    viejo = BA.dias; BA.dias = lambda a, m: [(k, s, o, a5_bloque(s) == "REP") for k, s, o, _ in viejo(a, m)]; etf = {c[1] for lin in (tmp / "nasdaqtraded.txt").read_text().splitlines()[1:] if len(c := lin.split("|")) > 8 and (c[5] == "Y" or c[7] == "Y")}; est = None; ant = None
    for a, m in MESES_REP:
        if (tmp / f"p_{a}{m:02d}.npz").exists(): est = None; continue
        p = (a - 1, 12) if m == 1 else (a, m - 1)
        if est is None or ant != p: est = dict(h={}, n=0); BA.mes(*p, tmp, est, etf, False, 0)
        BA.mes(a, m, tmp, est, etf, True, 0); ant = (a, m)
    (tmp / "mes0.parquet").unlink(missing_ok=True)


def filas(G: dict, fund: Path) -> pd.DataFrame:
    """Una fila por día y clase. `fund` es la carpeta con los balances."""
    x = G["x"]; T, ent = M.simular(G); T1, _ = M.simular(G, tarde=1); bal, _, _ = K.W.fundamentales(fund, x); q = (x.pos <= 20).to_numpy() & np.isfinite(T.r).to_numpy() & (x.dia >= DESDE).to_numpy(); c = x.costo.to_numpy() / 100
    d = pd.DataFrame(dict(fecha=x.dia, bloque=[a5_bloque(int(s)) for s in x.dia], clase=np.where(bal == 1, "EVENTO", "NADA"), tk=x.tk, lado=T.lado, bruto=T.r / 100, costo=c, R=T.r / 100 - c, R_adv=T1.r / 100 - c, stop=(T.sale < 389).astype(float), exceso=(T.r - T.mk) / 100))[q]; return d


def por_dia(d: pd.DataFrame) -> pd.DataFrame:
    g = d.groupby(["fecha", "bloque", "clase"], as_index=False); o = g[["bruto", "costo", "R", "R_adv", "stop", "exceso"]].mean(); o["n"] = g.size()["size"]; return o


def desc(tmp: Path) -> pd.DataFrame: return pd.concat([filas(K.abrir(tmp, c), tmp) for c in ("eleccion", "reserva", "tercero")], ignore_index=True)


def main(modo: str, *r: str) -> None:
    from edgelab.sdk import regla_fija as RF
    if modo == "bajar": sellos(); return bajar(Path(r[0]))
    if modo == "ensayo":
        o = por_dia(desc(Path(r[0]))); z = RF.medir(o, "EVENTO", "DESC"); print(json.dumps(z)); x = o[o.clase == "EVENTO"].groupby(o.fecha // 100).R.sum(); m = x.reindex(np.unique(o.fecha // 100)).fillna(0.).to_numpy(); g = np.random.default_rng(1); n = len(MESES_REP)
        for c in (1, .5, 0): v = m - m.mean() * (1 - c); s = g.choice(v, (4000, n)); print("efecto", c, "potencia", round(float(np.mean(s.mean(1) / s.std(1, ddof=1) * n ** .5 > 1.282)), 2))
        print("meses REP", n, "total esperado %", round(float(m.mean() * n), 1)); return
    if modo != "leer": raise SystemExit(__doc__)
    sellos(); tmp, rep = map(Path, r)
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if len(list(rep.glob("p_*.npz"))) != len(MESES_REP): raise SystemExit("faltan meses de REP")
    from edgelab.funnel.libro_lord import LibroLord
    guarda = {}

    def ops():
        d = pd.concat([desc(tmp), filas(M.cargar(rep, None, [f"{a}{m:02d}" for a, m in MESES_REP]), tmp)], ignore_index=True); guarda["d"] = d; return {"RUPTURA_CON_BALANCE": por_dia(d)}
    L = LibroLord(); L.reservar("ACCIONES_CON_BALANCE", DIR.name); R = RF.correr(DIR, ops); d = guarda["d"]; e = d[d.clase == "EVENTO"]; corte = {}
    for b in ("DESC", "REP"):
        z = e[e.bloque == b]
        for n, q in dict(todo=z.fecha > 0, hasta201006=z.fecha < 20100701, de2010a2016=(z.fecha >= 20100701) & (z.fecha < 20170101), desde2017=z.fecha >= 20170101, comprar=z.lado > 0, vender=z.lado < 0).items():
            v = z[q].groupby("fecha")[["bruto", "R", "R_adv", "exceso"]].mean(); s = np.sort(v.R); t = lambda y: round(float(y.mean() / y.std() * len(y) ** .5), 2); corte[f"{b}_{n}"] = dict(ops=int(q.sum()), dias=len(v), bruto=round(float(v.bruto.mean()), 4), neto=round(float(v.R.mean()), 4), t=t(v.R), tarde=round(float(v.R_adv.mean()), 4), t_tarde=t(v.R_adv), exceso=round(float(v.exceso.mean()), 4), t_exceso=t(v.exceso), sin10=round(float(s[:-10].mean()), 4))
    R["cortes"] = corte; p = R["REP"].get("RUPTURA_CON_BALANCE", {}).get("p", 1.); R["lord"] = L.resolver("ACCIONES_CON_BALANCE", DIR.name, [("RUPTURA_CON_BALANCE", p)]); (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(*sys.argv[1:])
