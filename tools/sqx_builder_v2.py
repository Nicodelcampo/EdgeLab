#!/usr/bin/env python3
"""BUILDER-V2: unificación de piloto secuencial SQX + embudo <= 2011 + extracción XML.

Combina la ejecución secuencial con `stop_project` explícito, presupuesto fijo por cantidad
de candidatas y costos reales (`sqx_builder_piloto.py`) con la partición en 3 capas y el
extractor de mecanismos XML (`PROPUESTA_MECANISMOS_BUILDER_SQX.md`):
  - IS del Builder:   2003-06-01 → 2008-12-31
  - OOS interno:      2009-01-01 → 2011-12-30  (límite duro: jamás >= 2012-01-01)
  - Validador/Embudo: Retest <= 2011-12-30 idéntico sobre REAL y NULOS, Rankings OFF
  - Extracción XML:   delega en `tools/sqx_extraer_mecanismos.py`

Subcomandos:
  python tools/sqx_builder_v2.py preparar [--simbolo EURUSD_M1_dukas] [--nulos 5] [--spread 2.0]
  python tools/sqx_builder_v2.py correr   [--objetivo-candidatas 20000] [--nulos 5]
  python tools/sqx_builder_v2.py embudo   [--spread 2.0] [--nulos 5]
  python tools/sqx_builder_v2.py extraer  --real-dir <dir> --nulos-dirs <d1> [<d2> ...]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import sqx_extraer_mecanismos as EX  # noqa: E402
from sqx_correr_familia import llamar  # noqa: E402
try:
    from sqx_reiniciar import asegurar_memoria  # noqa: E402
except Exception:  # pragma: no cover
    def asegurar_memoria(*_a, **_kw):
        return None

DIR_DEFECTO = ROOT / "docs/research/builder_piloto_20261201"
ORIGEN_DEFECTO = "Busqueda EURUSD H1 con validacion"
TAREA_BUILD = "Generar candidatas"
TECHO_A5 = (2011, 12, 30)  # Todo >= 2012-01-01 pertenece a EdgeLab A5 / holdout

ACTIVAR_EMBUDO = (
    "MonteCarloRetest",
    "RetestWithHigherPrecision",
    "RetestOnAdditionalMarkets",
)
HERMANOS_DEFECTO = {
    "EURUSD_M1_dukas": ["GBPUSD_M1_dukas"],
    "GC": ["SI"],
    "CL": ["NG"],
}


def parsear_fecha_tuple(fecha_str: str) -> tuple[int, int, int]:
    """Convierte `YYYY.M.D` o `YYYY-MM-DD` en tupla `(año, mes, día)`."""
    limpia = str(fecha_str).strip().replace("-", ".")
    partes = limpia.split(".")
    if len(partes) != 3:
        raise ValueError(f"Formato de fecha inválido: {fecha_str!r} (esperado YYYY.MM.DD)")
    y, m, d = (int(x) for x in partes)
    if not (1 <= m <= 12 and 1 <= d <= 31):
        raise ValueError(f"Fecha fuera de calendario: {fecha_str!r}")
    return (y, m, d)


def validar_fecha_techo_2011(fecha_str: str) -> tuple[int, int, int]:
    """Valida que la fecha sea estrictamente <= 2011-12-30 (nunca >= 2012-01-01)."""
    tupla = parsear_fecha_tuple(fecha_str)
    if tupla > TECHO_A5 or tupla >= (2012, 1, 1):
        raise ValueError(
            f"Fecha {fecha_str!r} viola el techo <= 2011.12.30: prohibido tocar EdgeLab 2012+"
        )
    return tupla


def configurar_data_xml(
    xml: str,
    simbolo: str,
    desde: str = "2003.6.1",
    hasta: str = "2011.12.30",
    oos_desde: str = "2009.1.1",
    spread: float = 2.0,
) -> str:
    """Configura Data XML con IS + OOS interno <= 2011-12-30, símbolo y spread realista."""
    t_desde = validar_fecha_techo_2011(desde)
    t_hasta = validar_fecha_techo_2011(hasta)
    t_oos = validar_fecha_techo_2011(oos_desde)
    if not (t_desde <= t_oos <= t_hasta):
        raise ValueError(
            f"Ventana inconsistente: desde={desde}, oos_desde={oos_desde}, hasta={hasta}"
        )

    out = re.sub(
        r'(<Setup\b[^>]*?)\bdateFrom="[^"]*"\s+dateTo="[^"]*"',
        rf'\1dateFrom="{desde}" dateTo="{hasta}"',
        xml,
    )
    out = re.sub(r'(<Chart\b[^>]*?)\bsymbol="[^"]*"', rf'\1symbol="{simbolo}"', out)
    spread_txt = f"{spread:g}"
    if re.search(r'<Chart\b[^>]*\bspread="[^"]*"', out):
        out = re.sub(r'(<Chart\b[^>]*?)\bspread="[^"]*"', rf'\1spread="{spread_txt}"', out)
    else:
        out = re.sub(r'(<Chart\b[^>]*?)(/?>)', rf'\1 spread="{spread_txt}"\2', out)

    oos_xml = (
        '<OutOfSample showGraph="true">\n'
        f'      <Range dateFrom="{oos_desde}" dateTo="{hasta}" type="oos" />\n'
        "    </OutOfSample>"
    )
    if re.search(r"<OutOfSample\b[^>]*>.*?</OutOfSample>", out, flags=re.S):
        out = re.sub(r"<OutOfSample\b[^>]*>.*?</OutOfSample>", oos_xml, out, flags=re.S)
    elif re.search(r"<OutOfSample\b[^>]*/>", out):
        out = re.sub(r"<OutOfSample\b[^>]*/>", oos_xml, out)
    return out


def configurar_rankings_xml(
    xml: str,
    objetivo_candidatas: int = 20000,
    apagar_todos_filtros: bool = False,
) -> str:
    """Apaga filtros de selección (PF, Ret/DD, etc.) y fija parada por cantidad."""
    if int(objetivo_candidatas) <= 0:
        raise ValueError("objetivo_candidatas debe ser > 0")

    if apagar_todos_filtros:
        out = xml.replace('<Condition use="true">', '<Condition use="false">')
    else:
        # Conserva únicamente AvgTradesPerMonth para evitar reglas vacías; apaga filtros de P&L
        out = re.sub(
            r'<Condition use="true">(\s*<Left-Side valueType="column">\s*'
            r'<Column-Value[^>]*column="(?!AvgTradesPerMonth\b)[^"]+")',
            r'<Condition use="false">\1',
            xml,
        )

    stop_tag = (
        f'<StopCondition type="passed-count" passedStrategies="{int(objetivo_candidatas)}" '
        'restartCount="0" days="0" hours="6" minutes="0" />'
    )
    if re.search(r"<StopCondition\b[^>]*/>", out):
        out = re.sub(r"<StopCondition\b[^>]*/>", stop_tag, out)
    else:
        out = re.sub(
            r"<StopCondition\b[^>]*>.*?</StopCondition>",
            stop_tag,
            out,
            flags=re.S,
        )
    return out


def configurar_crosschecks_embudo_xml(
    xml: str,
    desde: str = "2009.1.1",
    hasta: str = "2011.12.30",
    spread: float = 2.0,
    mercados_extra: list[str] | None = None,
) -> str:
    """Configura CrossChecks del Validador/Embudo <= 2011-12-30 sin filtros de descarte."""
    validar_fecha_techo_2011(desde)
    validar_fecha_techo_2011(hasta)
    out = re.sub(
        r'<CrossChecks use="\w+" evaluateAll="\w+">',
        '<CrossChecks use="true" evaluateAll="true">',
        xml,
    )
    for nom in re.findall(r"\n\s*<(\w+) use=\"\w+\"", out):
        uso = "true" if nom in ACTIVAR_EMBUDO else "false"
        out = re.sub(rf'(\n\s*<{nom}) use="\w+"', rf'\1 use="{uso}"', out)
    out = out.replace('<Condition use="true">', '<Condition use="false">')
    out = re.sub(
        r"<NumberOfSimulations>\d+</NumberOfSimulations>",
        "<NumberOfSimulations>200</NumberOfSimulations>",
        out,
    )
    bloque = re.search(
        r'(<RetestOnAdditionalMarkets.*?<Setups detailed="true">)(.*?)(</Setups>)',
        out,
        re.S,
    )
    if bloque and mercados_extra:
        modelo = re.search(r"<Setup .*?</Setup>", bloque.group(2), re.S)
        if modelo:
            setups = []
            for sym in mercados_extra:
                s = re.sub(
                    r'dateFrom="[^"]*" dateTo="[^"]*"',
                    f'dateFrom="{desde}" dateTo="{hasta}"',
                    modelo.group(0),
                    count=1,
                )
                s = re.sub(r'symbol="[^"]*"', f'symbol="{sym}"', s)
                s = re.sub(r'spread="[^"]*"', f'spread="{spread:g}"', s)
                setups.append(s)
            out = (
                out[: bloque.start(2)]
                + "\n        "
                + "\n        ".join(setups)
                + "\n      "
                + out[bloque.end(2) :]
            )
    return out


def parsear_metricas_oos_databank(
    databank_json: dict | str | Path,
    out_csv: Path | None = None,
) -> dict[str, float]:
    """Extrae `Sharpe Ratio (OOS)` (o fallback) por estrategia y escribe CSV compatible."""
    if isinstance(databank_json, (str, Path)):
        raw = json.loads(Path(databank_json).read_text(encoding="utf-8"))
    else:
        raw = databank_json

    db = raw.get("databank") if isinstance(raw.get("databank"), dict) else raw
    cols = db.get("columns", [])
    rows = db.get("rows", [])

    prioridades = (
        "Sharpe Ratio (OOS)",
        "Sharpe Ratio (IS)",
        "Ret/DD Ratio (OOS)",
        "Ret/DD Ratio (IS)",
    )
    idx = None
    for cand in prioridades:
        if cand in cols:
            idx = cols.index(cand)
            break
    if idx is None:
        idx = next((i for i, c in enumerate(cols) if "sharpe" in c.lower()), None)
    if idx is None:
        raise ValueError(f"Sin columna Sharpe/RetDD en databank: {cols[:10]}")

    metricas: dict[str, float] = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        nom = (row.get("strategy") or row.get("name") or "").strip()
        vals = row.get("values") or []
        if not nom or idx >= len(vals):
            continue
        val = vals[idx]
        if val in (None, ""):
            continue
        try:
            metricas[nom] = float(val)
        except (TypeError, ValueError):
            continue

    if out_csv is not None:
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        with open(out_csv, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["estrategia", "sharpe_oos"])
            for nom in sorted(metricas):
                w.writerow([nom, f"{metricas[nom]:.6f}"])
    return metricas


def simbolo_nulo(simbolo_real: str, semilla: int) -> str:
    """Devuelve el nombre canónico del símbolo placebo `barras` para SQX."""
    return f"NULO_{simbolo_real}_M1_b{int(semilla)}"


def mapa_corridas(prefijo: str, simbolo: str, n_nulos: int) -> dict[str, str]:
    """Mapa ordenado `{nombre_proyecto: simbolo_sqx}` (REAL primero, luego b1..bN)."""
    out = {f"{prefijo}_REAL": simbolo}
    for k in range(1, int(n_nulos) + 1):
        out[f"{prefijo}_NULO_b{k}"] = simbolo_nulo(simbolo, k)
    return out


def _existe_proyecto(nombre: str) -> bool:
    projs = llamar("list_projects", {})
    nombres = {p.get("name") for p in projs.get("projects", [])} if isinstance(projs, dict) else set()
    return nombre in nombres or f'"{nombre}"' in json.dumps(projs)


def _tarea_retest(nombre: str) -> tuple[str, str]:
    px = llamar("get_project_config", {"name": nombre})["projectXml"]
    m = re.search(r'<Task type="Retest" name="([^"]+)" taskXMLFile="([^"]+)"', px)
    if not m:
        raise RuntimeError(f"{nombre}: no tiene tarea Retest configurada")
    return m.group(1), m.group(2)


def preparar(args: argparse.Namespace) -> int:
    corridas = mapa_corridas(args.prefijo, args.simbolo, args.nulos)
    for nombre, sym in corridas.items():
        asegurar_memoria()
        if not _existe_proyecto(nombre):
            llamar("manage_project", {"action": "clone", "name": args.origen})
            llamar("manage_project", {"action": "rename", "name": f"{args.origen}(2)", "newName": nombre})
        data_xml = llamar("get_project_config", {"name": nombre, "taskFile": "Build-Task2.xml", "section": "Data"})["xml"]
        data_upd = configurar_data_xml(
            data_xml,
            simbolo=sym,
            desde=args.desde,
            hasta=args.hasta,
            oos_desde=args.oos_desde,
            spread=args.spread,
        )
        llamar("set_task_config", {"name": nombre, "taskFile": "Build-Task2.xml", "section": "Data", "xml": data_upd})

        rk_xml = llamar("get_project_config", {"name": nombre, "taskFile": "Build-Task2.xml", "section": "Rankings"})["xml"]
        rk_upd = configurar_rankings_xml(rk_xml, objetivo_candidatas=args.objetivo_candidatas)
        llamar("set_task_config", {"name": nombre, "taskFile": "Build-Task2.xml", "section": "Rankings", "xml": rk_upd})
        print("preparado", nombre, sym, flush=True)
    return 0


def correr(args: argparse.Namespace) -> int:
    preparar(args)
    corridas = mapa_corridas(args.prefijo, args.simbolo, args.nulos)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    metricas_globales: dict[str, float] = {}

    for nombre in corridas:
        if args.solo and nombre != args.solo:
            continue
        ruta_db = out_dir / f"DATABANK_{nombre}.json"
        if ruta_db.exists():
            print("ya listo (skip)", nombre, flush=True)
            metricas_globales.update(parsear_metricas_oos_databank(ruta_db))
            continue
        asegurar_memoria()
        llamar("run_project", {"name": nombre, "mode": "this-task-only", "task": TAREA_BUILD})
        t0 = time.time()
        st: dict = {}
        fallos_poll = 0
        try:
            while True:
                time.sleep(args.poll_seg)
                try:
                    st = llamar("get_project_status", {"name": nombre}) or {}
                    fallos_poll = 0
                except Exception as ex:  # noqa: BLE001
                    fallos_poll += 1
                    print(f"aviso poll {nombre} ({fallos_poll}/5): {ex}", flush=True)
                    if fallos_poll >= 5:
                        raise
                    continue
                generadas = int(st.get("strategiesGenerated") or 0)
                if generadas >= args.objetivo_candidatas:
                    break
                if not st.get("running") and (time.time() - t0) > 120:
                    break
                if (time.time() - t0) > args.timeout_min * 60:
                    break
        finally:
            # Siempre detiene explícitamente la corrida antes de leer el databank (un escritor a la vez)
            try:
                llamar("stop_project", {"name": nombre})
            except Exception as ex:  # noqa: BLE001
                print(f"aviso stop_project {nombre}: {ex}", flush=True)

        q = llamar("query_databank", {"name": nombre, "databank": "Results", "limit": 1000})
        ruta_db.write_text(json.dumps({"estado": st, "databank": q}, ensure_ascii=False), encoding="utf-8")
        try:
            llamar("manage_databank", {"action": "save_reports", "project": nombre, "databank": "Results", "folder": f"user/mcp-work/builder_v2/{nombre}"})
        except Exception as ex:  # noqa: BLE001
            print(f"aviso save_reports {nombre}: {ex}", flush=True)
        metricas_globales.update(parsear_metricas_oos_databank(q))
        print("listo", nombre, st.get("strategiesGenerated"), "generadas", flush=True)

    if metricas_globales:
        csv_path = out_dir / "metricas_oos.csv"
        with open(csv_path, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["estrategia", "sharpe_oos"])
            for k in sorted(metricas_globales):
                w.writerow([k, f"{metricas_globales[k]:.6f}"])
        print("escrito", csv_path, flush=True)
    return 0


def embudo(args: argparse.Namespace) -> int:
    """Corre el Validador/Embudo estrictamente dentro de <= 2011-12-30 de forma idéntica."""
    corridas = mapa_corridas(args.prefijo, args.simbolo, args.nulos)
    hermanos = args.hermanos or HERMANOS_DEFECTO.get(args.simbolo, [])
    for nombre, sym in corridas.items():
        if args.solo and nombre != args.solo:
            continue
        asegurar_memoria()
        tarea, tf = _tarea_retest(nombre)
        data_xml = llamar("get_project_config", {"name": nombre, "taskFile": tf, "section": "Data"})["xml"]
        data_upd = configurar_data_xml(
            data_xml,
            simbolo=sym,
            desde=args.oos_desde,
            hasta=args.hasta,
            oos_desde=args.oos_desde,
            spread=args.spread,
        )
        llamar("set_task_config", {"name": nombre, "taskFile": tf, "section": "Data", "xml": data_upd})

        cc_xml = llamar("get_project_config", {"name": nombre, "taskFile": tf, "section": "CrossChecks"})["xml"]
        cc_upd = configurar_crosschecks_embudo_xml(
            cc_xml, desde=args.oos_desde, hasta=args.hasta, spread=args.spread, mercados_extra=hermanos
        )
        llamar("set_task_config", {"name": nombre, "taskFile": tf, "section": "CrossChecks", "xml": cc_upd})

        rk_xml = llamar("get_project_config", {"name": nombre, "taskFile": tf, "section": "Rankings"})["xml"]
        rk_upd = configurar_rankings_xml(rk_xml, objetivo_candidatas=1000, apagar_todos_filtros=True)
        llamar("set_task_config", {"name": nombre, "taskFile": tf, "section": "Rankings", "xml": rk_upd})

        llamar("run_project", {"name": nombre, "mode": "this-task-only", "task": tarea})
        t0 = time.time()
        fallos_poll = 0
        try:
            while True:
                time.sleep(30)
                try:
                    st = llamar("get_project_status", {"name": nombre}) or {}
                    fallos_poll = 0
                except Exception as ex:  # noqa: BLE001
                    fallos_poll += 1
                    print(f"aviso poll embudo {nombre} ({fallos_poll}/5): {ex}", flush=True)
                    if fallos_poll >= 5:
                        raise
                    continue
                if not st.get("running") and (time.time() - t0) > 60:
                    break
                if (time.time() - t0) > args.timeout_min * 60:
                    break
        finally:
            try:
                llamar("stop_project", {"name": nombre})
            except Exception as ex:  # noqa: BLE001
                print(f"aviso stop_project embudo {nombre}: {ex}", flush=True)
        print("embudo_listo", nombre, flush=True)
    return 0


def extraer(args: argparse.Namespace) -> int:
    """Delega en tools/sqx_extraer_mecanismos.py para extraer mecanismos PROMOVER/REVISAR."""
    argv = ["--real", str(args.real_dir), "--nulos", *[str(p) for p in args.nulos_dirs]]
    if args.metricas:
        argv += ["--metricas", str(args.metricas)]
    if args.retornos:
        argv += ["--retornos", str(args.retornos)]
    argv += ["--out", str(args.out_md), "--json", str(args.out_json)]
    return EX.main(argv)


def _construir_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def _comunes_sqx(p: argparse.ArgumentParser) -> None:
        p.add_argument("--origen", default=ORIGEN_DEFECTO)
        p.add_argument("--prefijo", default="BUILDER_V2")
        p.add_argument("--simbolo", default="EURUSD_M1_dukas")
        p.add_argument("--nulos", type=int, default=5)
        p.add_argument("--desde", default="2003.6.1")
        p.add_argument("--oos-desde", default="2009.1.1")
        p.add_argument("--hasta", default="2011.12.30")
        p.add_argument("--spread", type=float, default=2.0)
        p.add_argument("--objetivo-candidatas", type=int, default=20000)

    p_prep = sub.add_parser("preparar", help="Prepara proyectos Builder V2 (IS + OOS <= 2011)")
    _comunes_sqx(p_prep)
    p_prep.set_defaults(func=preparar)

    p_cor = sub.add_parser("correr", help="Corre Builder V2 en serie con stop_project explícito")
    _comunes_sqx(p_cor)
    p_cor.add_argument("--out-dir", type=Path, default=DIR_DEFECTO)
    p_cor.add_argument("--solo", default=None)
    p_cor.add_argument("--poll-seg", type=int, default=30)
    p_cor.add_argument("--timeout-min", type=int, default=180)
    p_cor.set_defaults(func=correr)

    p_emb = sub.add_parser("embudo", help="Validador/Embudo Retest <= 2011-12-30 en REAL y NULOS")
    _comunes_sqx(p_emb)
    p_emb.add_argument("--hermanos", nargs="*", default=None)
    p_emb.add_argument("--solo", default=None)
    p_emb.add_argument("--timeout-min", type=int, default=180)
    p_emb.set_defaults(func=embudo)

    p_ext = sub.add_parser("extraer", help="Extrae mecanismos XML y calcula Lift Real vs Nulos")
    p_ext.add_argument("--real-dir", required=True, type=Path)
    p_ext.add_argument("--nulos-dirs", required=True, nargs="+", type=Path)
    p_ext.add_argument("--metricas", type=Path, default=DIR_DEFECTO / "metricas_oos.csv")
    p_ext.add_argument("--retornos", type=Path, default=None)
    p_ext.add_argument("--out-md", type=Path, default=DIR_DEFECTO / "MECANISMOS_CANDIDATOS.md")
    p_ext.add_argument("--out-json", type=Path, default=DIR_DEFECTO / "MECANISMOS_CANDIDATOS.json")
    p_ext.set_defaults(func=extraer)
    return ap


def main(argv: list[str] | None = None) -> int:
    ap = _construir_parser()
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
