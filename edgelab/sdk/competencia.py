"""Entre lo que se propone y lo que se mide: las ideas compiten y de cada una queda su mejor versión, SIN mirar cuánto ganan.

El agente escribe ideas con su motivo (muchas, sin pulir) y esto hace el resto: arma versiones, descarta lo que no puede servir o ya se leyó, y ordena por el único
criterio que aguantó en los dos juegos de años y en las dos épocas (`docs/research/competencia_de_ideas_20261230`, 423 fichas, 46 señales): costo chico contra lo que se mueve la
posición, que también elige mercado y hora de salida. Elegir la que más ganó no conserva, así que acá no se calcula ni se muestra ninguna ganancia: sólo días, desvío y costo."""
# K68: excluye — lo hace el motor de fichas.
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab.sdk import en_cuenta as Q
from edgelab.sdk import fichas as F
from edgelab.sdk.senales import minuto

ROOT = Path(__file__).resolve().parents[2]
SALIDAS = ("02:55", "08:15", "09:25", "11:30", "13:00", "14:28", "15:55")          # sólo se alarga: la hora de entrada y el lado son la idea, no una perilla
MIN_DIAS = 30
REPETIDA = 0.60          # misma vara que `ya_leidas.MISMA`


def idea(f: dict[str, Any]) -> str:
    """Qué es la misma idea: motivo, señal, parámetros, lado, condición, filtro y hora de entrada. Lo demás (salida, stop, mercados, disparador) son versiones. Con otro motivo es otra idea aunque la señal sea igual."""
    x = F.completar(f); return json.dumps([F.grupo(x), x["parametros"], x["invertir"], x["condicion"], x["ventana"][0], str(f.get("motivo") or "").strip()], sort_keys=True, default=str)


def versiones(f: dict[str, Any]) -> list[dict[str, Any]]:
    """La ficha tal cual y con salidas más tardías, las que la señal admita."""
    out = [dict(f)]
    for h in SALIDAS:
        if f.get("salida_dias") or minuto(h) <= minuto(f["ventana"][1]): continue
        v = {**f, "ventana": [f["ventana"][0], h], "id": f"{f['id']}__hasta_{h.replace(':', '')}"}
        try: F.completar(v)
        except ValueError: continue
        out.append(v)
    return out


def peso(o: pd.DataFrame) -> dict[str, float] | None:
    """Días, desvío y costo por día en dólares de hoy, desde 2018. Es todo lo que se le mira a una idea antes de medirla: la media no sale de acá."""
    if "usd" not in o: return None
    d = Q.por_dia(o[o.fecha >= 20180101]); s = d.bruto - d.costo
    return dict(dias=len(d), desvio=float(s.std()), costo=float(d.costo.mean()), costo_mov=float(d.costo.mean() / s.std())) if len(d) >= MIN_DIAS and s.std() > 0 else None


def mercados_a_probar(o: pd.DataFrame) -> list[list[str]]:
    """Todos, la mitad donde el costo pesa menos (redondeada para arriba) y el más barato solo: varios contratos a la vez pueden no entrar en la cuenta aunque la idea sea la misma."""
    q = {m: p["costo_mov"] for m, g in o.groupby("mercado") if (p := peso(g))}; r = sorted(q, key=lambda m: q[m]); return [list(x) for x in dict.fromkeys((tuple(r), tuple(r[:(len(r) + 1) // 2]), tuple(r[:1]))) if x]


def _serie(o: pd.DataFrame) -> pd.Series:
    from edgelab.sdk.ya_leidas import por_dia
    return por_dia(o, "bruto")


def _parecido(a: pd.Series, b: pd.Series) -> float:
    u = a.index.union(b.index); x, y = a.reindex(u, fill_value=0.), b.reindex(u, fill_value=0.); return float(np.corrcoef(x, y)[0, 1]) if x.std() > 0 and y.std() > 0 else 0.


def competir(fichas: list[dict[str, Any]], quedan: int | None = None, procesos: int = 1, indice: Path | None = None) -> pd.DataFrame:
    """Una fila por idea, de mejor a peor: su mejor versión (`ficha`), días por mes, costo sobre movimiento, bruto pedido y si `pasa` o por qué no. `quedan`: cuántas pasan; sin él, un tercio de las que llegan sanas (de una a cinco)."""
    from edgelab.sdk.ya_leidas import MISMA, comparar
    V: dict[str, list[dict[str, Any]]] = {}; ya = F.medidas(indice); vistas = {}; malas = []
    for f in fichas:
        try: F.completar(f)
        except (ValueError, KeyError) as x: malas.append(dict(id=f["id"], motivo=str(f.get("motivo") or "").strip(), propuesta=f, ficha=f, versiones=0, porque=f"mal armada: {x}")); continue
        for v in versiones(f):
            if (h := F.huella(v)) not in vistas: vistas[h] = v["id"]; V.setdefault(idea(f), []).append(v)
    todas = [v for vs in V.values() for v in vs]; O = F.operaciones(todas, ("DESC",), procesos, faltan := {}); q = malas; S: dict[str, pd.Series] = {}; conserva = Q.conservacion(); sesiones = len(Q._orb()[0])
    for vs in V.values():
        base = vs[0]; r: dict[str, Any] = dict(id=base["id"], motivo=str(base.get("motivo") or "").strip(), propuesta=base, ficha=base, versiones=len(vs), porque=""); cand = []; mejor = None
        for v in vs:
            o = O.get(v["id"]); o = None if o is None else o[o.clase == "EVENTO"]
            if o is None or not len(o): continue
            for ms in mercados_a_probar(o):
                w = o[o.mercado.isin(ms)]
                if p := peso(w): cand.append((p, {**v, "mercados": ms}, w))
        for p, f, w in sorted(cand, key=lambda c: c[0]["costo_mov"]):          # de menor a mayor costo: gana la primera que entra en la cuenta; si no entra ninguna, queda la más barata, en vano
            fam = Q.familia(F.completar(f)); dm = p["dias"] / sesiones * 21; e = Q.exigencia(dm, p["desvio"], p["costo"], fam); vano = all(e[k]["veredicto"] == "EN VANO" for k in ("sola", "al_lado"))
            if mejor is None or not vano: mejor = (vano, p, f, w, fam, dm, e)
            if not vano: break
        if mejor is None: q.append({**r, "porque": faltan.get(base["id"], "") and "falta el dato acá" or ("cruza días: no se juzga en la cuenta" if base.get("salida_dias") else f"opera menos de {MIN_DIAS} días desde 2018")}); continue
        vano, p, f, o, fam, dm, e = mejor; S[base["id"]] = _serie(o); m = comparar(S[base["id"]], k=1); r |= dict(ficha=f, dias_mes=round(dm, 1), se_mueve_usd=round(p["desvio"]), costo_usd=round(p["costo"], 2), costo_mov=p["costo_mov"], familia=fam, bruto_pedido=e["al_lado"]["bruto_desc"])
        if not r["motivo"]: r["porque"] = "sin motivo escrito"
        elif F.huella(f) in ya: r["porque"] = f"ya medida en {ya[F.huella(f)]['lote']}"
        elif m and m[0][1] >= MISMA: r["porque"] = f"es una apuesta ya leída: {m[0][0].split('|')[-1]} ({m[0][1]:.2f})"
        elif vano: r["porque"] = f"en vano: pide {e['al_lado']['bruto_desc']:.0f} USD brutos por día"
        q.append(r)
    T = pd.DataFrame(q).assign(orden=lambda t: t.get("costo_mov", pd.Series(np.nan, t.index)).fillna(9.)).sort_values("orden", ignore_index=True); T["pasa"] = False; T["parecida_a"] = ""; sanas = T.porque == ""; tope = quedan or int(np.clip(-(-int(sanas.sum()) // 3), 1, 5)); entran: list[str] = []
    for i in T.index[sanas]:
        k = T.id[i]; igual = next((e for e in entran if _parecido(S[k], S[e]) >= REPETIDA), None)
        if igual: T.loc[i, "porque"] = f"misma apuesta que {igual}, que cuesta menos"
        elif len(entran) < tope: entran.append(k); T.loc[i, "pasa"] = True
        else: T.loc[i, "porque"] = "perdió: el costo le pesa más que a las que entraron"
    return T.drop(columns=["orden", "parecida_a"])


def cambios(a: dict[str, Any], b: dict[str, Any]) -> str:
    """Qué cambió la mejora respecto de lo propuesto."""
    if a is b: return "quedó como vino"
    x, y = F.completar(a), F.completar(b); r = ([f"sale {y['ventana'][1]} y no {x['ventana'][1]}"] if x["ventana"] != y["ventana"] else []) + ([f"sólo {' '.join(y['mercados'])}"] if set(x["mercados"]) != set(y["mercados"]) else [])
    return "; ".join(r) or "quedó como vino"


def tabla(T: pd.DataFrame) -> str:
    v = lambda x, f: "—" if x is None or (isinstance(x, float) and not np.isfinite(x)) else format(x, f); g = lambda k: T[k] if k in T else pd.Series(np.nan, T.index)
    L = ["| Idea | Resultado | Mejor versión | Días/mes | Se mueve (USD) | Costo/movimiento | Bruto pedido (USD) |", "|---|---|---|---:|---:|---:|---:|"]
    return "\n".join(L + [f"| {i} | {'**pasa**' if p else 'no: ' + w} | {cambios(a, b)} | {v(d, '.1f')} | {v(s, '.0f')} | {v(c, '.3f')} | {v(e, '.0f')} |" for i, p, w, a, b, d, s, c, e in zip(T.id, T.pasa, T.porque, T.propuesta, T.ficha, g("dias_mes"), g("se_mueve_usd"), g("costo_mov"), g("bruto_pedido"))])


def toca(carpeta: Path, minimo: int = 3) -> bool:
    """¿Hay que hacerlas competir antes de medir? Sí con `minimo` ideas intradía o más; no si ya compitieron, ya se midieron o hay un pre-registro."""
    if any((carpeta / x).exists() for x in ("COMPETENCIA.md", "MEDIDAS.json", "PREREGISTRO.md", "PLAN.json")): return False
    fs = F.expandir(json.loads((carpeta / "FICHAS.json").read_text(encoding="utf-8")))
    try: return not any(f.get("salida_dias") for f in fs) and len({idea(f) for f in fs}) >= minimo
    except (ValueError, KeyError): return len(fs) >= minimo          # hay una mal armada: la competencia dice cuál


def correr(carpeta: Path, quedan: int | None = None, procesos: int = 1) -> pd.DataFrame:
    """Compite el lote de `carpeta`: guarda lo propuesto en PROPUESTAS.json, la tabla en COMPETENCIA.md y deja en FICHAS.json sólo las ganadoras, ya mejoradas, listas para `explorar`."""
    pr, fi = carpeta / "PROPUESTAS.json", carpeta / "FICHAS.json"
    if (carpeta / "MEDIDAS.json").exists(): raise ValueError(f"{carpeta.name} ya se midió: competir después de ver el resultado no vale. Usar otro lote")
    lote = json.loads((pr if pr.exists() else fi).read_text(encoding="utf-8")); fs = F.expandir(lote); T = competir(fs, quedan, procesos); escribir = lambda p, d: p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    escribir(pr, lote); escribir(fi, dict(pregunta=lote.get("pregunta", ""), fichas=[{**f, "id": i} for i, f, p in zip(T.id, T.ficha, T.pasa) if p]))
    (carpeta / "COMPETENCIA.md").write_text(f"Estado: GENERADO (python -m edgelab competir {carpeta.name})\n\n{len(T)} ideas, {int(T.versiones.sum())} versiones, {int(T.pasa.sum())} pasan. Sólo DESC; no se calculó ninguna ganancia: se eligió por días, costo y movimiento.\n\n{tabla(T)}\n\n" + "".join(f"- `{i}`: {m}\n" for i, m in zip(T.id, T.motivo) if m), encoding="utf-8", newline="\n"); return T
