"""Lo que el agente tiene que tener en la cabeza al abrir: qué estrategias hay y cuánto valen, qué datos hay y cómo se cruzan y se prueban.

Genera `docs/PANORAMA.md` y lo imprime en dos partes que entran en el contexto. Los números salen de las operaciones auditadas (`docs/estrategias/*.csv.gz`, sólo DESC),
de `config/conservacion.json` (lo que dieron en REP y HOLDOUT, ya publicado) y del libro de evidencia; a mano sólo está `config/panorama.json`.
K68: excluye — lee operaciones ya armadas y auditadas."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
TOPE = 9500               # caracteres por parte: el gancho de sesión corta la salida en 10.000
PARECIDA = 0.25           # correlación diaria desde la que se nombra a la regla más parecida


def _json(raiz: Path, r: str) -> Any: return json.loads((raiz / r).read_text(encoding="utf-8"))


def _coma(v: Any, f: str = "+.3f") -> str: return "—" if v is None or not np.isfinite(v) else format(v, f).replace(".", ",")


def _lineas(raiz: Path, r: str) -> list[dict]: return [json.loads(x) for x in (raiz / r).read_text(encoding="utf-8").splitlines() if x.strip()]


def medidas(raiz: Path | None = None) -> pd.DataFrame:
    """Una fila por estrategia auditada: neto con el costo de hoy, t, Sharpe por mes, puesto entre todas las fichas medidas, dólares por mes de un contrato chico, lo que dio afuera y la regla más parecida."""
    from edgelab import costos
    from edgelab.research.a5 import bloques
    from edgelab.sdk.en_cuenta import contrato
    from edgelab.sdk.lectura_ops import _mes, de_estrategia, ganado_por_dia
    raiz = raiz or ROOT; q = []; D = {}; todas = np.array([x["sharpe"] for x in _lineas(raiz, "docs/research/FICHAS_MEDIDAS.jsonl") if x.get("sharpe") is not None], float)
    afuera = {x["regla"]: x["fuera"] for x in _json(raiz, "config/conservacion.json")["lecturas"]}
    for e in _json(raiz, "config/estrategias.json")["estrategias"]:
        p = raiz / "docs/estrategias" / f"{e['id']}.csv.gz"
        if not p.exists(): continue
        o = de_estrategia(pd.read_csv(p)); o = o[bloques(o.fecha) == "DESC"]; dia = ganado_por_dia(o, "R"); D[e["id"]] = dia; neto, _, _, t = _mes(dia); u = dia[dia.index >= 20220101]
        cal = pd.date_range(str(int(o.fecha.min())), str(int(o.fecha.max()))).strftime("%Y%m%d").astype(int).to_numpy(); meses = np.unique(cal[bloques(cal) == "DESC"] // 100)
        m = dia.groupby(dia.index // 100).sum().reindex(meses, fill_value=0.); sh = float(m.mean() / m.std() * 12 ** .5)
        ult = o.sort_values("fecha").groupby("mercado").precio_entrada.last(); pto = {s: costos.tick_value_usd(contrato(s)) / costos.tick_size(contrato(s)) for s in ult.index}
        usd = float((o.R * o.R_puntos / o.precio_entrada * o.mercado.map(ult) * o.mercado.map(pto)).sum() / len(meses) / o.mercado.nunique()); f = e["ficha"]
        q.append(dict(id=e["id"], nombre=e["nombre"], mercados=" ".join(f["mercados"]), horas="–".join(f["ventana"]) + (" (días)" if f.get("salida_dias") else ""), dias_mes=len(dia) / len(meses), neto=neto, t=t, sharpe=sh, puesto=float((todas < sh).mean()), desde_2022=float(u.mean()) if len(u) >= 20 else None, usd=usd, afuera=afuera.get(e["id"])))
    T = pd.DataFrame(q); T["parecida"] = _parecidas(D, T.id.tolist()); return T.assign(orden=T.afuera.astype(float).fillna(-9)).sort_values(["orden", "neto"], ascending=False).drop(columns="orden").reset_index(drop=True)


def _parecidas(D: dict[str, pd.Series], ids: list[str]) -> list[str]:
    """La regla de la lista cuya ganancia diaria más se parece, en las fechas en que las dos existían. Los días en que una no opera valen cero, como en una cuenta."""
    q = []
    for a in ids:
        m = (0., "")
        for b in ids:
            if a == b: continue
            x, y = D[a], D[b]; d, h = max(x.index.min(), y.index.min()), min(x.index.max(), y.index.max()); u = x.index.union(y.index); u = u[(u >= d) & (u <= h)]
            if len(u) >= 30 and x.reindex(u).count() > 9 and y.reindex(u).count() > 9: m = max(m, (float(np.corrcoef(x.reindex(u, fill_value=0.), y.reindex(u, fill_value=0.))[0, 1]), b))
        q.append(f"{m[1]} {_coma(m[0], '.2f')}" if m[0] >= PARECIDA else "ninguna")
    return q


def estrategias(raiz: Path | None = None) -> str:
    raiz = raiz or ROOT; T = medidas(raiz); N = {x["id"]: x for x in _lineas(raiz, "docs/research/FACTORES.jsonl")}
    L = ["## Estrategias: cuánto valen y en qué puesto están", "",
         "Neto en R por día operado, con el costo de hoy, en DESC. «Afuera»: lo que dio en REP y HOLDOUT; es lo que más cuenta y ordena la tabla. «Puesto»: qué parte de las fichas medidas en el repo tiene menor Sharpe. «USD»: por mes, un contrato chico, al precio de hoy, en DESC. «Se parece a»: correlación diaria; las que compran índices tras una caída o con miedo son casi una sola apuesta: el día que coinciden ganan y pierden juntas.", "",
         "| Regla | Qué hace | Horas NY | Días/mes | Neto | t | Afuera | Desde 2022 | Sharpe (puesto) | USD | Se parece a |", "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for x in T.itertuples(): L.append(f"| {x.id} | {x.nombre[:62]} [{x.mercados}] | {x.horas} | {_coma(x.dias_mes, '.1f')} | {_coma(x.neto)} | {_coma(x.t, '.1f')} | {_coma(x.afuera)} | {_coma(x.desde_2022)} | {_coma(x.sharpe, '.1f')} ({x.puesto:.0%}) | {_coma(x.usd, '.0f')} | {x.parecida} |")
    L += ["", "**Las que no tienen operaciones públicas o usan otra vara:**"] + [f"- {k}: {str(N[i]['efecto'])[:215].rsplit(' ', 1)[0]}… (`nota {i}`)" for k, i in _json(raiz, "config/panorama.json")["notas"].items()]
    ed = re.findall(r"^\| (\w+) \| \*\*(PROBABLE|POSIBLE)\*\* \| ([^|]+) \| ([^|]+) \|", (raiz / "docs/cartera/EDGES_PROBABLES.md").read_text(encoding="utf-8"), re.M)
    L += ["", "**Swing, cripto y cuentas grandes** (Sharpe esperado en vivo; probabilidad de que sea mayor que cero): " + "; ".join(f"{a} {c.strip()} ({d.strip()}{', posible' if b == 'POSIBLE' else ''})" for a, b, c, d in ed) + ".",
          "", "**Cómo leerlo.** De lo ganado en DESC queda afuera cerca del 30 % con motivo y 5 % sin motivo. Lo que mejor anticipó afuera fue el neto: con 0,15 o más quedó mucho más que con menos. Ninguna está promovida a dinero real: eso lo decide Nico."]
    return "\n".join(L)


def permitidos(raiz: Path | None = None) -> list[dict]:
    """Datasets que se pueden leer: los que empiezan después del corte no se listan."""
    return [d for d in _json(raiz or ROOT, "config/datasets_locales.json")["datasets"] if not d["corte_temporal"].startswith(">=")]


def salud(raiz: Path | None = None) -> str:
    """Una línea con el último control de los datos (`python -m edgelab datos --revisar`)."""
    from edgelab.sdk.salud_datos import resumen
    return resumen(_json(raiz or ROOT, "config/salud_datos.json"))


def lista_de_datos(raiz: Path | None = None) -> str: return datos(raiz).split("\n## ")[0]


def datos(raiz: Path | None = None) -> str:
    raiz = raiz or ROOT; c = _json(raiz, "config/panorama.json"); L = ["## Datos: qué hay, para qué sirve y cómo se lee", "", "Antes de pedir o bajar algo: `python -m edgelab datos <palabra>`. Nada desde el 2026-10-01; al explorar, sólo DESC.", "", salud(raiz) + " Cambio de contrato: el lector ya lo marca y las fichas lo excluyen; nunca comparar precios de dos sesiones sin `retorno16` o `cierre16_previo`. Noticias: `edgelab.noticias.cargar()` trae fecha y hora de cada dato de EE. UU. desde 2008; el libro está fino de un minuto antes a cinco después (Nasdaq, 2,5 veces el spread en el minuto del dato): `\"noticias\": \"evitar\"` o `\"afuera\"` en la ficha.", ""]
    for d in permitidos(raiz):
        lector = (d.get("lector_recomendado") or "").replace("edgelab.sdk.", "sdk."); k = (d.get("kaggle") or "").split("/")[-1]; L.append(f"- **{d['id']}** — {c['datos'][d['id']]}" + (f" Lector: `{lector}`." if lector.startswith("sdk.") else "") + (f" Kaggle: {k}." if k and d["ruta"].startswith(("E:", "sólo")) else ""))
    return "\n".join(L + ["", "## Cómo se prueba, se cruza y se lee", "", "Los comandos van con `python -m edgelab` adelante; los módulos son de `edgelab.sdk` (firmas: `codigo sdk.contexto_minuto`).", ""] + [f"- **{a}:** {b}" for a, b in c["recetas"]])


def probado(raiz: Path | None = None) -> str:
    """Lo ya cerrado por tema y los planes ya comparados (`config/ya_probado.json`). Lo que se cierra después de su fecha entra solo, con nombre propio."""
    raiz = raiz or ROOT; c = _json(raiz, "config/ya_probado.json"); N = [x for x in _lineas(raiz, "docs/research/FACTORES.jsonl") if "factor" in x]; viejos = {x.get("reemplaza") for x in N}
    i = [x["id"] for x in N].index(c["hasta_nota"])  # por lugar y no por fecha: lo cerrado el mismo día del resumen se perdía
    nuevos = [x for x in N[i + 1:] if x["estado"] == "NO_REPETIR" and x["id"] not in viejos]
    L = ["## Ya probado: no volver a proponerlo", "", f"Resumen de {sum(x['estado'] == 'NO_REPETIR' and x['id'] not in viejos for x in N)} notas cerradas. Antes de proponer o recomendar algo parecido: `buscar \"<idea>\"` y `nota <id>`. Sólo se reabre con un dato o un motivo nuevo, dicho con todas las letras.", ""]
    L += [f"- **{t['tema']}:** {t['que']}. (`{t['nota']}`)" for t in c["temas"]]
    if nuevos: L += ["", "**Cerrado después:**"] + [f"- {x['factor'][:110]} (`{x['id']}`)" for x in nuevos]
    return "\n".join(L + ["", "## Planes y pasos ya estudiados", ""] + [f"- **{t['tema']}:** {t['estado']} (`{t['ver']}`)" for t in c["planes"]])


def pagina(raiz: Path | None = None) -> str:
    return "# Panorama de EdgeLab para el agente\n\nEstado: VIGENTE (GENERADO por `python tools/panorama.py --write`; no editar a mano)\n\n" + estrategias(raiz) + "\n\n" + datos(raiz) + "\n\n" + probado(raiz) + "\n"
