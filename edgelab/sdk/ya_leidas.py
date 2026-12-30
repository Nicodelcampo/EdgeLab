"""¿Esta regla es, con otro nombre, una que ya gastó su lectura? Se compara lo que ganó cada día en DESC, no cómo se llama.

El 2026-12-30 una ficha pasó como «sin leer» porque el filtro miraba el nombre de la señal: REBALANCEO era CAIDA_FUERTE, que ya había fallado en REP.
Sólo DESC: de las reglas leídas se rehacen sus operaciones de descubrimiento, nunca las de REP u HOLDOUT."""
# K68: excluye — opera por fichas, que no toman la sesión del empalme ni la siguiente.
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterator

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MISMA, PARECIDA = 0.60, 0.35        # correlación de lo ganado por día, contando los días en que opera cualquiera de las dos, entre la primera y la última fecha de la que se mira
MIN_DIAS = 30


def _fichas_en(x: Any) -> Iterator[dict[str, Any]]:
    if isinstance(x, dict) and {"senal", "ventana"} <= set(x): yield x
    elif isinstance(x, (dict, list)):
        for v in x.values() if isinstance(x, dict) else x: yield from _fichas_en(v)


def leidas(raiz: Path | None = None) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """({huella: ficha} de todas las carpetas que abrieron REP u HOLDOUT, carpetas leídas que no guardaron una ficha y no se pueden comparar)."""
    from edgelab.sdk import fichas as F
    raiz = raiz or ROOT; q: dict[str, dict[str, Any]] = {}; sin = []
    for d in sorted({*json.loads((raiz / "config/contexto_agentes.json").read_text(encoding="utf-8"))["carpetas_de_lectura"], *(p.name for p in (raiz / "docs/research").glob("*_rep_*") if p.is_dir())}):
        n = 0
        for p in sorted((raiz / "docs/research" / d).glob("*.json")):
            if p.name not in ("FICHAS.json", "FICHA.json", "PLAN.json"): continue
            x = json.loads(p.read_text(encoding="utf-8"))
            for f in F.expandir(x) if isinstance(x, dict) and "senales" in x else _fichas_en(x):
                f = {"id": d, **{k: v for k, v in f.items() if k in F.CAMPOS}}
                try: q.setdefault(F.huella(f), {**f, "id": f"{d}|{f['id']}"}); n += 1
                except (KeyError, ValueError): continue
        if not n: sin.append(d)
    gastadas = json.dumps(json.loads((raiz / "config/contexto_agentes.json").read_text(encoding="utf-8"))["lecturas_gastadas"], ensure_ascii=False)
    for e in json.loads((raiz / "config/estrategias.json").read_text(encoding="utf-8"))["estrategias"]:      # leídas por un script propio, sin ficha en su carpeta
        if re.search(rf"\b{e['id']}\b", gastadas): f = {k: v for k, v in e["ficha"].items() if k in F.CAMPOS}; q.setdefault(F.huella({"id": "x", **f}), {**f, "id": f"estrategias|{e['id']}"})
    return q, sin


def por_dia(o: pd.DataFrame, col: str) -> pd.Series:
    from edgelab.sdk.lectura_ops import ganado_por_dia
    return ganado_por_dia(o[o.clase == "EVENTO"] if "clase" in o else o, col)


def guardar(raiz: Path | None = None, procesos: int = 3) -> str:
    """Rehace `docs/estrategias/YA_LEIDAS.csv.gz` (operaciones DESC por día de cada regla leída). Unos dos minutos; hace falta después de cada lectura nueva."""
    from edgelab.sdk import fichas as F
    raiz = raiz or ROOT; q, sin = leidas(raiz); faltan: dict[str, str] = {}; O = F.operaciones(list(q.values()), ("DESC",), procesos, faltan); S = {k: por_dia(v, "bruto") for k, v in O.items() if len(v)} | {k: pd.Series([0.], index=pd.Index([0], name="fecha")) for k in [*faltan, *(k for k, v in O.items() if not len(v))]}      # fecha 0: leída, pero sin datos para compararla
    X = pd.concat([s.round(3).rename("bruto").reset_index().assign(regla=k) for k, s in S.items()]); X.to_csv(raiz / "docs/estrategias/YA_LEIDAS.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    return f"{len(S)} reglas leídas guardadas; {len(faltan)} sin datos acá; no comparables por no tener ficha: {', '.join(sin)}"


@lru_cache(maxsize=2)
def _guardadas(p: Path, _version: int) -> list[tuple[str, pd.DataFrame]]: return [(str(n), g) for n, g in pd.read_csv(p).groupby("regla")]


def comparar(s: pd.Series, raiz: Path | None = None, k: int = 3) -> list[tuple[str, float, float]]:
    """[(regla leída, correlación, parte de los días de `s` en que también operó)] de más a menos parecida. `s`: ganancia bruta por fecha AAAAMMDD, sólo DESC."""
    p = (raiz or ROOT) / "docs/estrategias/YA_LEIDAS.csv.gz"
    if not p.exists() or len(s) < MIN_DIAS: return []
    r = []
    for n, g in _guardadas(p, p.stat().st_mtime_ns):
        if len(g) < MIN_DIAS: continue
        t = g.set_index("fecha").bruto; t = t[(t.index >= s.index.min()) & (t.index <= s.index.max())]; u = s.index.union(t.index); a, b = s.reindex(u, fill_value=0.).to_numpy(float), t.reindex(u, fill_value=0.).to_numpy(float)
        if a.std() > 0 and b.std() > 0: r.append((str(n), float(np.corrcoef(a, b)[0, 1]), float(s.index.isin(t.index).mean())))
    return sorted(r, key=lambda x: -x[1])[:k]


def aviso(s: pd.Series, raiz: Path | None = None) -> str:
    """Un renglón para mostrar al lado de un resultado; vacío si no se parece a ninguna."""
    q = [x for x in comparar(s, raiz) if x[1] >= PARECIDA]
    return "" if not q else ("LA MISMA APUESTA QUE UNA YA LEÍDA" if q[0][1] >= MISMA else "Se parece a una ya leída") + ": " + "; ".join(f"{n.replace('|', ' / ')} (correlación {c:.2f}, {d:.0%} de sus días)" for n, c, d in q)
