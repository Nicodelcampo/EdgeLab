"""Campaña de reglas fijas de punta a punta: el agente escribe la regla (una fila por operación) y acá se mide, decide y guarda.

`ops[regla]` trae `fecha` (AAAAMMDD), `bloque` (DESC/REP), `clase` (`EVENTO`, o `NADA` para la misma operación sin la condición: el
placebo), `bruto`, `costo`, `R`, `R_adv` (en R) y `stop`. Decisión: BH q 0,10 en DESC, bruto >= 2 costos, neto adverso > 0 y placebo
p <= 0,10; REP sólo de las nominadas."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

from edgelab.research.diagnostico_grilla import episodios
from edgelab.research.puerta_corrida import _esta_en_registro_global
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, sharpe_ic90_bloques

ROOT = Path(__file__).resolve().parents[2]
COLUMNAS = {"fecha", "bloque", "clase", "bruto", "costo", "R", "R_adv", "stop"}


def mensual(x: pd.DataFrame, meses: np.ndarray, col: str = "R") -> np.ndarray:
    return x.groupby(x.fecha // 100)[col].sum().reindex(meses).fillna(0.0).to_numpy(float)


def _t(v: np.ndarray) -> float:
    s = float(np.std(v, ddof=1)) if len(v) > 1 else 0.0
    return round(float(np.mean(v)) / s * len(v) ** 0.5, 2) if s > 0 else 0.0


def medir(O: pd.DataFrame, clase: str, bloque: str, semilla: int = 20261217) -> dict[str, Any]:
    """Una regla en un bloque: neto mensual con bootstrap, Sharpe con IC90 y placebo (400 sorteos de igual cantidad entre las `NADA`)."""
    B = O[O.bloque == bloque]; x, z = B[B.clase == clase], B[B.clase == "NADA"]; meses = np.unique(B.fecha // 100); m = mensual(x, meses)
    sh, ic = sharpe_ic90_bloques(m, seed=semilla); rng = np.random.default_rng(semilla)
    pl = np.array([z.R.to_numpy()[rng.choice(len(z), len(x), replace=len(x) > len(z))].mean() for _ in range(400)])
    f = lambda v, n=4: round(float(v), n)
    return dict(ops=len(x), meses=len(meses), ops_mes=round(len(x) / len(meses), 2), bruto=f(x.bruto.mean()), costo=f(x.costo.mean()), neto=f(x.R.mean()),
                neto_adverso=f(x.R_adv.mean()), R_mes=f(m.mean()), t_ops=_t(x.R.to_numpy()), t_mes=_t(m), p=f(bootstrap_p_mensual(m, seed=semilla)),
                sharpe=round(sh, 2), ic90=[f(v, 2) for v in ic], aciertos=f((x.R > 0).mean(), 3), stops=f(x.stop.mean(), 3), placebo_neto=f(z.R.mean()),
                p_placebo=f((1 + (pl >= x.R.mean()).sum()) / 401), por_anio={str(k): f(v, 3) for k, v in x.groupby(x.fecha // 10000).R.sum().items()})


def por_epoca(v: pd.DataFrame, cortes: tuple[int, ...] = (2008, 2015, 2022, 2027)) -> dict[str, Any]:
    """Operaciones, bruto, neto y t por tramo de años: una regla que gana sólo en el primero está muerta aunque replique."""
    out = {}
    for a, b in zip(cortes, cortes[1:]):
        w = v[(v.fecha // 10000 < b) & ((v.fecha // 10000 >= a) | (a == cortes[0]))]
        if len(w) > 1: out[f"{a}-{b - 1}"] = dict(ops=len(w), bruto=round(float(w.bruto.mean()), 4), neto=round(float(w.R.mean()), 4), t=_t(w.R.to_numpy()))
    return out


def correr(carpeta: Path, operaciones: Callable[[], dict[str, pd.DataFrame]], clase: str = "EVENTO", semilla: int = 20261217, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    """DESC de todas, REP sólo de las nominadas; escribe RESULTADO.json y OPS.csv.gz en `carpeta`. Exige la campaña contada (K51) antes de
    llamar a `operaciones`, que es quien lee datos."""
    if not _esta_en_registro_global(carpeta / "PREREGISTRO.md", ROOT): raise SystemExit(f"K51: {carpeta.name} no está contada (python -m edgelab bloquear …); no se corre")
    ops = operaciones()
    for k, x in ops.items():
        if COLUMNAS - set(x.columns): raise ValueError(f"{k}: faltan columnas {sorted(COLUMNAS - set(x.columns))}")
        if not set(x.bloque) <= {"DESC", "REP"}: raise ValueError(f"{k}: sólo DESC y REP; trae {sorted(set(x.bloque))}")
    R: dict[str, Any] = dict(**(extra or {}), DESC={k: medir(x, clase, "DESC", semilla) for k, x in ops.items()}); pasa, q = bh_fdr([R["DESC"][k]["p"] for k in ops], 0.10); nom = []
    from edgelab.research.encaje import verificar_medido                   # Nico 2026-12-17: lo declarado en «Encaje:» se verifica con lo medido
    pre = (carpeta / "PREREGISTRO.md").read_text(encoding="utf-8")
    for k, a, b in zip(ops, pasa, q):
        x = R["DESC"][k]; x["q_bh"] = round(float(b), 4); mrep = ops[k].loc[ops[k].bloque == "REP", "fecha"].floordiv(100).nunique()
        frecuencia = x["ops"] / x["meses"]  # comparar antes de redondear para el informe
        x["no_encaja"] = verificar_medido(pre, frecuencia, frecuencia * mrep, ROOT)
        x["nominada"] = bool(a and x["R_mes"] > 0 and x["bruto"] >= 2 * x["costo"] and x["neto_adverso"] > 0 and x["p_placebo"] <= 0.10 and not x["no_encaja"]); nom += [k] * x["nominada"]
    R["nominadas"] = nom; R["REP"] = {k: medir(ops[k], clase, "REP", semilla) for k in nom}; R["epoca"], R["episodios"], G = {}, {}, []
    for k, x in ops.items():
        v = x[(x.clase == clase) & ((x.bloque == "DESC") | (k in nom))]; G.append(v.assign(regla=k)); R["epoca"][k] = por_epoca(v)
        R["episodios"][k] = episodios(v.assign(mes=v.fecha // 100))["linea"].removeprefix("Episodios: ")
    for x in R["REP"].values(): x["lectura"] = "NO_REPLICA" if x["neto"] <= 0 else ("REPLICA" if x["p"] <= 0.10 else "SIN_POTENCIA")
    lec = {x["lectura"] for x in R["REP"].values()}; R["veredicto"] = "NO_PASA_DESC" if not nom else next(v for v in ("REPLICA", "SIN_POTENCIA", "NO_REPLICA") if v in lec)
    pd.concat(G).round(6).to_csv(carpeta / "OPS.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    (carpeta / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); return R
