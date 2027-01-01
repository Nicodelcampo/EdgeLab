"""Las estrategias con alguna ventaja, escritas como piezas y auditadas: una sola definición por estrategia (config/estrategias.json).

`auditar` la vuelve a medir en DESC, rehace cada operación desde las velas y la somete siempre a las mismas pruebas. `regla_escrita` y `vectores` dan lo que hace
falta para pasarla a NT8 y `comparar` dice si lo que hizo NT8 coincide. Nada de esto confirma una ventaja: dice si la estrategia está bien construida."""
# K68: excluye — lo hace el motor de fichas y `piezas.verificar` lo vuelve a comprobar en cada operación.
from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab import costos, holdout
from edgelab.sdk import fichas as F
from edgelab.sdk import piezas as P
from edgelab.sdk import senales as Q
from edgelab.sdk.disparadores import DISPARADORES, DOS_LADOS

ROOT = Path(__file__).resolve().parents[2]
SALIDA = ROOT / "docs" / "estrategias"


def catalogo(ruta: Path | None = None) -> dict[str, dict[str, Any]]:
    """Estrategias con ficha, por nombre. Una ficha mal escrita es un error al cargar."""
    C = json.loads(Path(ruta or ROOT / "config" / "estrategias.json").read_text(encoding="utf-8")); out = {}
    for e in C["estrategias"]:
        if e["id"] in out: raise ValueError(f"estrategia repetida: {e['id']}")
        out[e["id"]] = {**e, "ficha": F.completar({**e["ficha"], "id": e["id"]})}
    return out


def _t(x: pd.Series) -> float: return float(x.mean() / x.std(ddof=1) * len(x) ** .5) if len(x) > 5 and x.std() > 0 else float("nan")


def _corte(D: pd.DataFrame, e: dict[str, Any]) -> pd.DataFrame: return D[D.fecha >= int(e.get("desde", 0))]


def operaciones(e: dict[str, Any], mercados: dict[str, Q.Mercado]) -> pd.DataFrame:
    """Operaciones en DESC con minuto y precio de entrada y salida."""
    D = pd.concat([_corte(F.operar(mercados[m], e["ficha"], detalle=True), e) for m in e["ficha"]["mercados"]], ignore_index=True)
    if not all(holdout.a5_bloque(int(x)) == "DESC" for x in D.fecha.unique()): raise ValueError(f"{e['id']}: hay días fuera de DESC")
    return D


def sesiones_utiles(D: pd.DataFrame, e: dict[str, Any], mercados: dict[str, Q.Mercado]) -> int:
    """Sesiones en que la regla podía operar: con ATR y dentro del período. Sólo cuentan las de los bloques pedidos."""
    dias = {int(d) for m in e["ficha"]["mercados"] for d, u, q in zip(mercados[m].ses, mercados[m].S.atr.to_numpy(float), mercados[m].pedidas()) if q and np.isfinite(u)}
    return sum(int(D.fecha.min()) <= d <= int(D.fecha.max()) for d in dias)


def auditar(e: dict[str, Any], mercados: dict[str, Q.Mercado]) -> dict[str, Any]:
    """Mide, verifica operación por operación y prueba: un minuto tarde, costo adverso, mitades, sin los 10 mejores días y contra otras fechas."""
    D = operaciones(e, mercados); X = D[D.clase == "EVENTO"]; fallas = [m for s in e["ficha"]["mercados"] for m in P.verificar(mercados[s], D[D.mercado == s], e["ficha"])]
    for s in e["ficha"]["mercados"]: fallas += P.revisar_senal(mercados[s], e["ficha"]["senal"], e["ficha"]["parametros"], cortes=2)
    if fi := e["ficha"].get("filtro"):
        for s in e["ficha"]["mercados"]: fallas += P.revisar_senal(mercados[s], fi["senal"], fi.get("parametros"), cortes=2)
    if (en := e["ficha"]["entrada"]) and "disparador" in en: fallas += P.revisar_disparador(en["disparador"])
    dia = X.groupby("fecha").R.sum(); a = X.fecha // 10000; r = lambda v: None if v is None or not np.isfinite(v) else round(float(v), 4); con_disparador = bool(en) and "disparador" in en
    cierra = Q.minuto(e["ficha"]["ventana"][0]) + 1 >= Q.M0 + Q.COLUMNAS_MIN; tarde = None if cierra or (en and not (con_disparador and en["disparador"] in DOS_LADOS)) else pd.concat([_corte(F.operar(mercados[m], {**e["ficha"], "espera": 1}), e) for m in e["ficha"]["mercados"]]).query("clase == 'EVENTO'").R.mean()
    B = pd.concat([_corte(F.operar(mercados[m], e["ficha"]), e) for m in e["ficha"]["mercados"]], ignore_index=True); C = F.medir_canasta(B) if B.clase.eq("NADA").any() else {}
    pub = e.get("publicado") or {}; neto = float(X.R.mean()); rep = None if pub.get("neto") is None else bool(abs(neto - pub["neto"]) <= max(0.03, 0.35 * abs(pub["neto"])))
    x = dict(ops=len(X), dias=int(len(dia)), ops_mes=r(len(X) / max(sesiones_utiles(D, e, mercados), 1) * 21), bruto=r(X.bruto.mean()), costo=r(X.costo.mean()), neto=r(neto), t=r(_t(dia)), pares=r(X.R[a % 2 == 0].mean()), impares=r(X.R[a % 2 == 1].mean()), desde_2019=r(X.R[a >= 2019].mean()),
             sin_10_mejores=r(X.R[~X.fecha.isin(dia.nlargest(10).index)].mean()), un_minuto_tarde=r(tarde), costo_adverso=r(X.R_adv.mean()), p_otras_fechas=C.get("p_placebo"), por_mercado={k: r(v) for k, v in X.groupby("mercado").R.mean().items()}, publicado=pub.get("neto"), reproduce=rep)
    debil = [n for n, malo in (("no reproduce lo publicado", rep is False), ("t menor que 2", not x["t"] or x["t"] < 2), ("pierde en años pares o impares", min(x["pares"] or -1, x["impares"] or -1) <= 0), ("pierde desde 2019", (x["desde_2019"] or 0) <= 0), ("vive de sus 10 mejores días", (x["sin_10_mejores"] or 0) <= 0),
                               ("se cae con un minuto de demora", tarde is not None and tarde < .6 * neto), ("no paga el costo adverso", (x["costo_adverso"] or 0) <= 0), ("no le gana a otras fechas", x["p_otras_fechas"] is not None and x["p_otras_fechas"] > .05)) if malo]
    return dict(id=e["id"], construccion="CON FALLA" if fallas else "SANA", fallas=fallas, **x, puntos_flojos=debil)


def _auditar_grupo(ids: list[str]) -> dict[str, dict[str, Any]]:
    """Estrategias de los mismos mercados, cargándolos una sola vez."""
    C = catalogo(); falta = lambda i, x: dict(id=i, construccion="FALTA DATO", fallas=[f"falta {Path(str(x.filename or x)).name}"], puntos_flojos=[]); out = {}
    try: M = {m: Q.cargar_con_pasado(m) for m in C[ids[0]]["ficha"]["mercados"]}
    except P.FALTA as x: return {i: falta(i, x) for i in ids}
    for i in ids:
        try: out[i] = auditar(C[i], M)
        except P.FALTA as x: out[i] = falta(i, x)
    return out


def auditar_todas(ids: list[str] | None = None, procesos: int | None = None) -> list[dict[str, Any]]:
    """Agrupa por mercado, de a cuatro, y reparte los grupos entre los procesos que dé la memoria (en uno solo tardaba más de diez minutos). Si falta un archivo, la estrategia queda FALTA DATO y no frena a las demás."""
    C = catalogo(); quiero = ids or list(C); g: dict[tuple[str, ...], list[str]] = {}
    for i in quiero: g.setdefault(tuple(C[i]["ficha"]["mercados"]), []).append(i)
    grupos = [v[k:k + 4] for v in g.values() for k in range(0, len(v), 4)]; n = min(procesos or F.procesos_posibles(3.0), len(grupos)); out: dict[str, dict[str, Any]] = {}
    if n > 1:
        with ProcessPoolExecutor(n) as ex: partes = list(ex.map(_auditar_grupo, grupos))
    else: partes = [_auditar_grupo(v) for v in grupos]
    for x in partes: out.update(x)
    return [out[i] for i in quiero]


def _hhmm(m: Any) -> str: m = int(m) % 1440; return f"{m // 60:02d}:{m % 60:02d}"


UNIDAD = {"atr20": "media de las 20 sesiones previas del máximo menos el mínimo entre 09:30 y 15:55", "tr20": "media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior)",
          "sesion20": "media de las 20 sesiones previas del máximo menos el mínimo de la sesión completa (18:00 a 16:59)", "iv": "movimiento de un día según el índice de volatilidad al cierre de la víspera", "sd120": "desvío de las 120 sesiones previas"}


def regla_escrita(e: dict[str, Any]) -> str:
    """La regla completa en palabras, sacada de las mismas piezas que se midieron: no puede decir otra cosa que lo que corre."""
    f = e["ficha"]; s = Q.SENALES[f["senal"]]; par = {**{k: v for k, v in P._parametros(s.funcion).items() if v != "obligatorio"}, **(s.parametros or {}), **f["parametros"]}; a, b = f["ventana"]; en, sd = f["entrada"] or {}, f["salida_dias"]; ps = lambda d: ", ".join(f"{k} = {v}" for k, v in d.items()) or "ninguno"
    L = [f"- **Mercados:** {', '.join(f['mercados'])}, con el costo de {', '.join(F._contrato(m, f) for m in f['mercados'])}.", f"- **Señal `{f['senal']}`:** {P._primera_frase(s.funcion)} Parámetros: {ps(par)}." + (" Se opera **al revés** del lado de la señal." if f["invertir"] else ""),
         f"- **Unidad (U):** {UNIDAD[f['unidad']]}. Se reinicia después de un hueco de más de 5 días."]
    if fi := f["filtro"]:
        z = Q.SENALES[fi["senal"]]; pz = {**{k: v for k, v in P._parametros(z.funcion).items() if v != "obligatorio"}, **(z.parametros or {}), **(fi.get("parametros") or {})}
        L.append(f"- **Filtro `{fi['senal']}`:** sólo opera si esto {'NO ' if fi.get('no') else ''}se cumple. {P._primera_frase(z.funcion)} Parámetros: {ps(pz)}.")
    if sd:
        sig = Q.minuto(a) < s.minuto_conocida(f["parametros"]); ib = f"el primer día con IBS mayor que {sd['ibs']} a esa hora (rango {'de la sesión completa' if sd.get('rango', 'sesion') == 'sesion' else 'desde las 09:30'}, hasta el cierre del minuto anterior), o " if sd.get("ibs") is not None else ""
        L += [f"- **Entrada:** a mercado a las {a} NY {'de la sesión siguiente' if sig else 'del mismo día de la señal'}.", f"- **Salida:** a mercado a las {b} NY, {ib}al cumplir {sd['tope']} sesiones desde la señal. No abre otra mientras está adentro.", "- **Stop:** no lleva."]
    else:
        hora = f"{a} de {f['zona']}" if f["zona"] else f"{a} NY"; d = {**DISPARADORES, **DOS_LADOS}.get(en.get("disparador", ""))
        L += [f"- **Entrada:** " + (f"a mercado a las {hora}." if not en else f"disparador `{en['disparador']}` desde las {hora}: {P._primera_frase(d)} Parámetros: {ps({**P._parametros(d), **en.get('parametros', {})})}. Entra en la apertura del minuto siguiente, hasta {en.get('disparos', 1)} por sesión y de a una." if d else f"límite {en['limite_atr']} U mejor que la apertura de las {hora}; exige que el precio lo atraviese."),
              f"- **Salida:** a mercado a las {b} NY.", "- **Stop:** " + (f"{f['stop_atr']} U desde la entrada; con hueco sale en la apertura." if f["stop_atr"] else "no lleva.")]
    return "\n".join(L + ["- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos." if not sd else f"- **No se opera** si dentro de las {sd['tope']} sesiones que puede durar cae un cambio de contrato o un hueco de datos, aunque hubiera salido antes."])


def vectores(e: dict[str, Any], D: pd.DataFrame) -> pd.DataFrame:
    """Operaciones de referencia, con la hora como la muestra NT8 (la vela se nombra por su final: la apertura de las 09:31 es la vela 09:32).
    `costo` va en R y `R_puntos` es cuánto precio vale 1 R: con stop no es la U, y sin esas dos columnas quien lee la lista adivina mal el costo (K82)."""
    X = D[D.clase == "EVENTO"].sort_values(["mercado", "fecha", "m_ent"]); dia = lambda f, m: [(pd.Timestamp(str(int(x))) + pd.Timedelta(minutes=int(y))).strftime("%Y-%m-%d %H:%M") for x, y in zip(f, m)]
    return pd.DataFrame(dict(mercado=X.mercado, sesion=X.fecha, lado=np.where(X.lado > 0, "COMPRA", "VENTA"), entra_ny=dia(X.fecha, X.m_ent), precio_entrada=X.p_ent, sale_ny=dia(X.fecha_sal if "fecha_sal" in X else X.fecha, X.m_sal), precio_salida=X.p_sal, stop=X.stop.astype(bool), U=X.unidad.round(4), R_bruto=X.bruto.round(4), costo=X.costo.round(5), R_puntos=[float(f"{v:.6g}") for v in X.unidad * (e["ficha"]["stop_atr"] or 1.0)]))


def comparar(ref: pd.DataFrame, nt8: pd.DataFrame, ticks: float = 2.0, minutos: int = 1) -> dict[str, Any]:
    """Operaciones de NT8 contra las de referencia (mismas columnas que `vectores`): cuántas faltan, sobran o difieren en hora, lado o precio. Sólo compara las sesiones que NT8 cubrió."""
    falta = {"mercado", "sesion", "lado", "entra_ny", "precio_entrada", "precio_salida"} - set(nt8)
    if falta: raise ValueError(f"al archivo de NT8 le faltan columnas: {sorted(falta)}")
    r = pd.concat([ref[(ref.mercado == m) & ref.sesion.between(g.sesion.min(), g.sesion.max())] for m, g in nt8.groupby("mercado")]); k = ["mercado", "sesion", "n"]; num = lambda d: d.sort_values("entra_ny").assign(n=lambda x: x.groupby(["mercado", "sesion"]).cumcount())
    j = num(r).merge(num(nt8), on=k, how="outer", suffixes=("_ref", "_nt8"), indicator=True); q = j[j._merge == "both"]; T = q.mercado.map({m: costos.tick_size(m) for m in q.mercado.unique()}); dm = (pd.to_datetime(q.entra_ny_ref) - pd.to_datetime(q.entra_ny_nt8)).abs().dt.total_seconds() / 60
    igual = (q.lado_ref == q.lado_nt8) & (dm <= minutos) & ((q.precio_entrada_ref - q.precio_entrada_nt8).abs() <= ticks * T + 1e-9) & ((q.precio_salida_ref - q.precio_salida_nt8).abs() <= ticks * T + 1e-9); malas = q[~igual]
    return dict(referencia=len(r), nt8=len(nt8), iguales=int(igual.sum()), faltan_en_nt8=int((j._merge == "left_only").sum()), sobran_en_nt8=int((j._merge == "right_only").sum()), distintas=len(malas), coincide=round(float(igual.sum() / max(len(j), 1)), 4), ejemplos=malas[["mercado", "sesion", "lado_ref", "lado_nt8", "entra_ny_ref", "entra_ny_nt8", "precio_entrada_ref", "precio_entrada_nt8", "precio_salida_ref", "precio_salida_nt8"]].head(8).to_dict("records"))


def ficha_md(e: dict[str, Any], x: dict[str, Any]) -> str:
    v = lambda k, s="+.3f": "—" if x.get(k) is None else format(x[k], s); L = [f"# {e['id']} — {e['nombre']}", "", f"Estado: {x['construccion']} · evidencia: {e['evidencia']} (GENERADO por `python -m edgelab estrategias {e['id']} --write`; se edita `config/estrategias.json`)", "", e["idea"], "", "## La regla", "", regla_escrita(e), ""]
    if "ops" in x:
        L += ["## Lo que da en DESC (R por operación; 1 R = " + ("la distancia al stop" if e["ficha"]["stop_atr"] else "una U") + ")", "", "| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |", "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
              f"| {x['ops']} | {v('ops_mes', '.1f')} | {v('bruto')} | {v('costo', '.3f')} | {v('neto')} | {v('publicado')} | {v('t', '.1f')} | {v('pares')} / {v('impares')} | {v('desde_2019')} | {v('sin_10_mejores')} | {v('un_minuto_tarde')} | {v('costo_adverso')} | {v('p_otras_fechas', '.3f')} |", ""]
    L += ["## Fallas y cuidados", ""] + [f"- FALLA: {q}" for q in x["fallas"]] + [f"- Punto flojo: {q}." for q in x["puntos_flojos"]] + [f"- {q}" for q in e.get("cuidados", [])]
    L += ["", "## Para pasarla a NT8", "", "- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.", "- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.",
          f"- Operaciones de referencia: `{e['id']}.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad {e['id']} archivo.csv`."]
    return "\n".join(L) + "\n"


def escribir(ids: list[str] | None = None) -> list[dict[str, Any]]:
    """Audita y deja en docs/estrategias una hoja por estrategia, sus operaciones de referencia y el resumen."""
    C, A = catalogo(), auditar_todas(ids); SALIDA.mkdir(parents=True, exist_ok=True); M: dict[str, Q.Mercado] = {}
    for x in A:
        e = C[x["id"]]; (SALIDA / f"{e['id']}.md").write_text(ficha_md(e, x), encoding="utf-8", newline="\n")
        if x["construccion"] == "FALTA DATO": continue
        for m in [k for k in M if k not in e["ficha"]["mercados"]]: del M[m]
        for m in e["ficha"]["mercados"]: M[m] = M[m] if m in M else Q.cargar_con_pasado(m)
        vectores(e, operaciones(e, M)).to_csv(SALIDA / f"{e['id']}.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    p = SALIDA / "AUDITORIA.json"; J = {**(json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}), **{x["id"]: x for x in A}}; J = {k: J[k] for k in C if k in J}; p.write_text(json.dumps(J, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"); (SALIDA / "README.md").write_text(resumen_md(C, J), encoding="utf-8", newline="\n"); return A


def resumen_md(C: dict[str, dict[str, Any]], J: dict[str, dict[str, Any]]) -> str:
    otras = json.loads((ROOT / "config" / "estrategias.json").read_text(encoding="utf-8")); f = lambda x, k, s="+.3f": "—" if x.get(k) is None else format(x[k], s)
    L = ["# Estrategias con alguna ventaja, armadas con piezas y auditadas", "", "Estado: VIGENTE (GENERADO por `python -m edgelab estrategias --write`)", "", "«Sana» quiere decir bien construida: no mira el futuro, cada operación se rehízo desde las velas y los datos están. **No quiere decir que gane.** Todo en DESC, neto en R por operación.", "",
         "| Estrategia | Evidencia | Construcción | Ops/mes | Neto | Publicado | t | Un minuto tarde | Puntos flojos |", "|---|---|---|---:|---:|---:|---:|---:|---|"]
    L += [f"| [{k}]({k}.md) | {C[k]['evidencia']} | {x['construccion']} | {f(x, 'ops_mes', '.1f')} | {f(x, 'neto')} | {f(x, 'publicado')} | {f(x, 't', '.1f')} | {f(x, 'un_minuto_tarde')} | {'; '.join(x['fallas'][:1] + x['puntos_flojos']) or 'ninguno'} |" for k, x in J.items()]
    return "\n".join(L + ["", "## Con código propio (no entran en una ficha)", "", "| Estrategia | Dónde está | Estado |", "|---|---|---|"] + [f"| {x['id']} | `{x['codigo']}` | {x['estado']} |" for x in otras["por_codigo"]] + ["", "## Afuera a propósito", ""] + [f"- **{x['id']}:** {x['motivo']}" for x in otras["afuera"]]) + "\n"
