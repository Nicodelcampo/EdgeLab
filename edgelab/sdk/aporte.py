"""¿Una idea nueva suma una apuesta o es más de lo mismo? Se juzga la familia entera (el promedio de todas sus variantes, sin elegir la mejor) y cuánto se parece a las que ya hay.

Nace de `docs/research/generador_con_evidencia_20261226`: 36 formas de comprar la caída valían por menos de dos apuestas y elegir entre ellas no le ganó a promediarlas. Sólo DESC; no confirma nada."""
# K68: excluye — sólo lee operaciones ya medidas por el motor de fichas.
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab import holdout

ROOT = Path(__file__).resolve().parents[2]


def familias(ruta: Path | None = None) -> dict[str, dict[str, Any]]:
    F = json.loads(Path(ruta or ROOT / "config" / "familias_razon.json").read_text(encoding="utf-8"))["familias"]; ids = [i for f in F.values() for i in f["estrategias"]]
    if len(ids) != len(set(ids)): raise ValueError("una estrategia está en dos familias")
    return F


def meses_desc(desde: int, hasta: int) -> list[int]:
    """Los meses enteros de DESC entre dos AAAAMM, también los que no operaron."""
    return [a * 100 + m for a in range(desde // 100, hasta // 100 + 1) for m in range(1, 13) if desde <= a * 100 + m <= hasta and holdout.a5_meses(a)[m] == "DESC"]


def por_mes(ops: pd.DataFrame, valor: str, meses: list[int]) -> pd.Series:
    """Suma del mes; cada variante pesa igual."""
    n = ops.variante.nunique(); return (ops.groupby(ops.fecha // 100)[valor].sum() / max(n, 1)).reindex(meses).fillna(0.0)


def ya_hay(meses: list[int], sin: tuple[str, ...] = (), carpeta: Path | None = None) -> pd.DataFrame:
    """Lo ganado por mes (bruto, a riesgo parejo) de cada familia existente. `sin` saca estrategias, para no comparar una consigo misma."""
    out = {}
    for f, d in familias().items():
        L = []
        for i in d["estrategias"]:
            p = Path(carpeta or ROOT / "docs" / "estrategias") / f"{i}.csv.gz"
            if i in sin or not p.exists(): continue
            e = pd.read_csv(p); x = e.groupby(e.sesion // 100).R_bruto.sum().reindex(meses).fillna(0.0)
            if x.std() > 0: L.append(x / x.std())
        if L: out[f] = pd.concat(L, axis=1).mean(axis=1)
    return pd.DataFrame(out)


def sharpe(x: pd.Series) -> float: return float(x.mean() / x.std() * 12 ** .5) if len(x) > 5 and x.std() > 0 else float("nan")


def apuestas(X: pd.DataFrame) -> float:
    """Cuántas apuestas independientes equivalen a la canasta de igual riesgo: n / (1 + (n-1) por la correlación media), nunca más que n."""
    n = X.shape[1]
    if n < 2: return float(n)
    return float(n / max(1 + (n - 1) * (X.corr().to_numpy().sum() - n) / (n * (n - 1)), 1.0))


def juzgar(ops: pd.DataFrame, hay: pd.DataFrame) -> dict[str, Any]:
    """`ops`: fecha, variante, bruto y costo. Las tres preguntas: ¿la familia paga su costo?, ¿aguanta en todos los cortes de años?, ¿suma algo que no estaba?"""
    m = list(hay.index); o = ops.assign(neto=ops.bruto - ops.costo); x = por_mes(o, "neto", m); a = np.array(m) // 100; ganan = float((o.groupby("variante").neto.mean() > 0).mean())
    cortes = {"pares": sharpe(x[a % 2 == 0]), "impares": sharpe(x[a % 2 == 1]), "hasta_2016": sharpe(x[a <= 2016]), "desde_2017": sharpe(x[a > 2016])}; c = hay.corrwith(x); cerca = str(c.idxmax()) if c.notna().any() else None          # moverse al revés no es ser lo mismo
    Z = np.c_[hay.to_numpy(), np.ones(len(m))]; b = np.linalg.lstsq(Z, x.to_numpy(), rcond=None)[0]; r = x.to_numpy() - Z @ b; propio = float(b[-1] / r.std() * 12 ** .5) if r.std() > 0 else float("nan")
    paga, aguanta = o.bruto.mean() >= 1.5 * o.costo.mean() and ganan >= .7, all(v > 0 for v in cortes.values() if np.isfinite(v)); igual = cerca is not None and c[cerca] >= .3
    return dict(variantes=int(o.variante.nunique()), ops_mes=round(len(o) / o.variante.nunique() / len(m), 2), bruto_sobre_costo=round(float(o.bruto.mean() / o.costo.mean()), 2), neto=round(float(o.neto.mean()), 4), variantes_que_ganan=round(ganan, 2), sharpe=round(sharpe(x), 2),
                cortes={k: round(v, 2) if np.isfinite(v) else None for k, v in cortes.items()}, parecido={k: round(float(v), 2) for k, v in c.items()}, mas_cerca=cerca, sharpe_propio=round(propio, 2), apuestas_antes=round(apuestas(hay), 1), apuestas_despues=round(apuestas(hay.assign(nueva=x)), 1),
                veredicto="NO PAGA" if not paga else "NO AGUANTA" if not aguanta else "MÁS DE LO MISMO" if igual else "SUMA" if propio > 0 else "NO SUMA")


def cargar(que: str) -> tuple[pd.DataFrame, tuple[str, ...], list[str]]:
    """Operaciones de un lote explorado o de una estrategia auditada, qué sacar de lo que ya hay y avisos."""
    d = ROOT / "docs" / "research" / que; avisos = []
    if (d / "OPS_DESC.csv.gz").exists():
        o = pd.read_csv(d / "OPS_DESC.csv.gz").rename(columns={"ficha": "variante"}); o = o[o.bloque == "DESC"]; R = json.loads((d / "MEDIDAS.json").read_text(encoding="utf-8"))
        if any(t.get("sin_correr") for t in R.get("tanteo") or []): avisos.append(f"el tanteo cortó variantes: la familia se ve mejor de lo que es. Repetir con `explorar {que} --todo`")
        return o[["fecha", "variante", "bruto", "costo"]], (), avisos
    p = ROOT / "docs" / "estrategias" / f"{que}.csv.gz"
    if not p.exists(): raise FileNotFoundError(f"no hay operaciones de {que}: ni docs/research/{que}/OPS_DESC.csv.gz ni docs/estrategias/{que}.csv.gz")
    A = json.loads((ROOT / "docs" / "estrategias" / "AUDITORIA.json").read_text(encoding="utf-8"))[que]; e = pd.read_csv(p); avisos.append("una sola variante: el costo es el promedio de la auditoría y no se sabe si los vecinos ganan")
    return pd.DataFrame(dict(fecha=e.sesion, variante=que, bruto=e.R_bruto, costo=float(A["costo"]))), (que,), avisos


def aporte(que: str) -> tuple[dict[str, Any], list[str]]:
    o, sin, avisos = cargar(que); m = meses_desc(int(o.fecha.min()) // 100, int(o.fecha.max()) // 100); return juzgar(o, ya_hay(m, sin)), avisos


def suma_a_canasta(F: pd.DataFrame, nueva: pd.Series, mercado: pd.Series, p_control: float, seed: int = 20261230) -> dict[str, Any]:
    """¿Mejora la canasta entera, no la idea suelta? `F`: retorno neto por mes de cada familia; `nueva`: el de la candidata; `mercado`: el de la bolsa (para no pagar por algo que ya da tenerla).

    La candidata entra con el riesgo medio de las otras familias. `t_propio` es lo que gana sin lo que explican la canasta y la bolsa. `p_control`: chance de que su control la iguale."""
    X = F.join(nueva.rename("nueva"), how="inner").join(mercado.rename("mercado"), how="inner"); X = X[X.nueva.notna() & X.mercado.notna() & X[F.columns].notna().any(axis=1)]
    n = X.nueva * X[F.columns].std().mean() / X.nueva.std(); antes = X[F.columns].mean(axis=1); k = X[F.columns].notna().sum(axis=1); despues = (antes * k + n) / (k + 1)
    Z = np.c_[np.ones(len(X)), antes, X.mercado]; b = np.linalg.lstsq(Z, n.to_numpy(), rcond=None)[0]; r = n.to_numpy() - Z @ b; t = float(b[0] / np.sqrt(r @ r / (len(X) - 3) * np.linalg.inv(Z.T @ Z)[0, 0]))
    tercios = [round(sharpe(despues.iloc[i]) - sharpe(antes.iloc[i]), 2) for i in np.array_split(np.arange(len(X)), 3)]; i = np.random.default_rng(seed).integers(0, len(X), (4000, len(X)))
    A, D = antes.to_numpy()[i], despues.to_numpy()[i]; dif = D.mean(1) / D.std(1, ddof=1) - A.mean(1) / A.std(1, ddof=1); gana, aguanta = float(n.mean()) > 0, sum(v > 0 for v in tercios) >= 2
    return dict(meses=len(X), sharpe=round(sharpe(n), 2), t=round(sharpe(n) * (len(X) / 12) ** .5, 2), t_propio=round(t, 2), corr_canasta=round(float(n.corr(antes)), 2), corr_bolsa=round(float(n.corr(X.mercado)), 2), canasta_antes=round(sharpe(antes), 2),
                canasta_despues=round(sharpe(despues), 2), p_no_mejora=round(float((dif <= 0).mean()), 3), mejora_por_tercio=tercios, p_control=round(p_control, 3),
                veredicto="PASA" if gana and aguanta and t >= 2 and p_control < .1 else "DEBIL" if gana and aguanta and t >= 1 else "NO SUMA")
