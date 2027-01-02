"""Entre lo que se propone y lo que se mide: de cada idea se arma la versión que más barata sale y se separa lo que NO se puede medir o usar, SIN mirar cuánto ganan.

No descarta por perder: con 24 ideas nuevas (`docs/research/tanda_acuerdos_20261230`) el orden por costo contra movimiento acertó lo mismo que el azar (−0,02) y el tercio elegido dio peor que
el resto, aunque en 423 fichas viejas había ordenado bien (0,40). Medir es barato y descartar mal es caro: pasan todas las sanas, tal como vinieron y con su versión retocada al lado. Quedan
afuera sólo las que tampoco se medían antes: sin motivo, sin datos, con menos de `MIN_DIAS` días o en vano para la cuenta. Las repetidas y las que se parecen a una ya leída pasan con aviso."""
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
    """Una fila por idea, de mejor a peor: su mejor versión (`ficha`), días por mes, costo sobre movimiento, bruto pedido y si `pasa` o por qué no. `quedan`: tope a mano; sin él pasan todas las sanas. `aviso`: a qué se parece."""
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
        vano, p, f, o, fam, dm, e = mejor; S[base["id"]] = _serie(o); m = comparar(S[base["id"]], k=1); r |= dict(ficha=f, dias_mes=round(dm, 1), se_mueve_usd=round(p["desvio"]), costo_usd=round(p["costo"], 2), costo_mov=p["costo_mov"], familia=fam, tipo_conservo=conserva[fam], bruto_pedido=e["al_lado"]["bruto_desc"])
        if not r["motivo"]: r["porque"] = "sin motivo escrito"
        elif F.huella(f) in ya: r["porque"] = f"ya medida en {ya[F.huella(f)]['lote']}"
        elif vano: r["porque"] = f"en vano: pide {e['al_lado']['bruto_desc']:.0f} USD brutos por día"
        if m and m[0][1] >= MISMA: r["aviso"] = f"se parece a {m[0][0].split('|')[-1]}, ya leída ({m[0][1]:.2f})"
        q.append(r)
    T = pd.DataFrame(q).assign(orden=lambda t: t.get("costo_mov", pd.Series(np.nan, t.index)).fillna(9.)).sort_values("orden", ignore_index=True); T["pasa"] = False; sanas = T.porque == ""; T["aviso"] = T["aviso"].fillna("") if "aviso" in T else ""; entran: list[str] = []
    for i in T.index[sanas]:
        k = T.id[i]; igual = next((e for e in entran if _parecido(S[k], S[e]) >= REPETIDA), None)
        if igual: T.loc[i, "aviso"] = "; ".join(x for x in (T.aviso[i], f"misma apuesta que {igual}") if x)
        if quedan is None or len(entran) < quedan: entran.append(k); T.loc[i, "pasa"] = True
        else: T.loc[i, "porque"] = f"fuera del tope de {quedan} pedido a mano"
    return T.drop(columns=["orden"])


def cambios(a: dict[str, Any], b: dict[str, Any]) -> str:
    """Qué cambió la mejora respecto de lo propuesto."""
    if a is b: return "quedó como vino"
    x, y = F.completar(a), F.completar(b); r = ([f"sale {y['ventana'][1]} y no {x['ventana'][1]}"] if x["ventana"] != y["ventana"] else []) + ([f"sólo {' '.join(y['mercados'])}"] if set(x["mercados"]) != set(y["mercados"]) else [])
    return "; ".join(r) or "quedó como vino"


def tabla(T: pd.DataFrame) -> str:
    v = lambda x, f: "—" if x is None or (isinstance(x, float) and not np.isfinite(x)) else format(x, f); g = lambda k: T[k] if k in T else pd.Series(np.nan, T.index)
    L = ["| Idea | Resultado | Versión retocada | Días/mes | Se mueve (USD) | Costo/movimiento | Bruto pedido (USD) | Afuera, su tipo conservó |", "|---|---|---|---:|---:|---:|---:|---:|"]
    return "\n".join(L + [f"| {i} | {('**se mide**' + (f' ({n})' if n else '')) if p else 'no: ' + w} | {cambios(a, b)} | {v(d, '.1f')} | {v(s, '.0f')} | {v(c, '.3f')} | {v(e, '.0f')} | {v(z, '.0%')} |" for i, p, n, w, a, b, d, s, c, e, z in zip(T.id, T.pasa, T.aviso, T.porque, T.propuesta, T.ficha, g("dias_mes"), g("se_mueve_usd"), g("costo_mov"), g("bruto_pedido"), g("tipo_conservo"))])


def a_medir(T: pd.DataFrame) -> list[dict[str, Any]]:
    """Las fichas que se miden: cada idea como vino y, si el retoque la cambió, también la versión retocada (`_R`)."""
    r = []
    for i, a, b, p in zip(T.id, T.propuesta, T.ficha, T.pasa):
        if p: r += [{**a, "id": i}] + ([{**b, "id": f"{i}_R"}] if F.huella(a) != F.huella(b) else [])
    return r


def toca(carpeta: Path, minimo: int = 3) -> bool:
    """¿Hay que hacerlas competir antes de medir? Sí con `minimo` ideas intradía o más; no si ya compitieron, ya se midieron o hay un pre-registro."""
    if any((carpeta / x).exists() for x in ("COMPETENCIA.md", "MEDIDAS.json", "PREREGISTRO.md", "PLAN.json")): return False
    fs = F.expandir(json.loads((carpeta / "FICHAS.json").read_text(encoding="utf-8")))
    try: return not any(f.get("salida_dias") for f in fs) and len({idea(f) for f in fs}) >= minimo
    except (ValueError, KeyError): return len(fs) >= minimo          # hay una mal armada: la competencia dice cuál


def correr(carpeta: Path, quedan: int | None = None, procesos: int = 1) -> pd.DataFrame:
    """Compite el lote de `carpeta`: guarda lo propuesto en PROPUESTAS.json, la tabla en COMPETENCIA.md y deja en FICHAS.json las que se miden (`a_medir`), listas para `explorar`."""
    pr, fi = carpeta / "PROPUESTAS.json", carpeta / "FICHAS.json"
    if (carpeta / "MEDIDAS.json").exists(): raise ValueError(f"{carpeta.name} ya se midió: competir después de ver el resultado no vale. Usar otro lote")
    lote = json.loads((pr if pr.exists() else fi).read_text(encoding="utf-8")); fs = F.expandir(lote); T = competir(fs, quedan, procesos); escribir = lambda p, d: p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    escribir(pr, lote); escribir(fi, dict(pregunta=lote.get("pregunta", ""), fichas=a_medir(T)))
    (carpeta / "COMPETENCIA.md").write_text(f"Estado: GENERADO (python -m edgelab competir {carpeta.name})\n\n{len(T)} ideas, {int(T.versiones.sum())} versiones, {int(T.pasa.sum())} se miden. Sólo DESC; no se calculó ninguna ganancia.\n\n{tabla(T)}\n\n" + "".join(f"- `{i}`: {m}\n" for i, m in zip(T.id, T.motivo) if m), encoding="utf-8", newline="\n"); return T
