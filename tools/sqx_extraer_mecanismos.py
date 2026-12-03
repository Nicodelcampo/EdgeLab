#!/usr/bin/env python3
"""Extractor objetivo de mecanismos recurrentes desde XML/.sqx de SQX Builder (2026-12-01).

Convierte estrategias generadas por el Builder (y opcionalmente filtradas por el Validador
dentro de <= 2011-12-30) en firmas estructurales canónicas sin parámetros finos, agrupa
clones por correlación diaria OOS y compara enriquecimiento (Lift + delta Sharpe OOS)
contra corridas nulas emparejadas.

Uso CLI:
  python tools/sqx_extraer_mecanismos.py \
    --real <carpeta_o_glob_real> \
    --nulos <carpeta_nulo_1> [<carpeta_nulo_2> ...] \
    [--metricas metricas_oos.csv] \
    [--retornos retornos_diarios_oos.csv] \
    [--out docs/research/builder_piloto_20261201/MECANISMOS_CANDIDATOS.md]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import zipfile
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd


_ORDEN_POR_KEY = {
    "EnterAtMarket": "MARKET",
    "EnterAtStop": "STOP",
    "EnterByStop": "STOP",
    "BuyStop": "STOP",
    "SellStop": "STOP",
    "EnterAtLimit": "LIMIT",
    "EnterByLimit": "LIMIT",
    "BuyLimit": "LIMIT",
    "SellLimit": "LIMIT",
}

_INDICADOR_MAP = (
    ("RSI", "OSC_RSI"),
    ("Stochastic", "OSC_STOCH"),
    ("CCI", "OSC_CCI"),
    ("Williams", "OSC_WPR"),
    ("Bollinger", "BB_BAND"),
    ("BBBar", "BB_BAND"),
    ("BBRange", "BB_BAND"),
    ("Keltner", "KC_CHANNEL"),
    ("KCBar", "KC_CHANNEL"),
    ("KCLower", "KC_CHANNEL"),
    ("KCUpper", "KC_CHANNEL"),
    ("MTKeltner", "KC_CHANNEL"),
    ("ADX", "ADX"),
    ("VWAP", "VWAP"),
    ("MACD", "MACD"),
    ("SuperTrend", "SUPERTREND"),
    ("ParabolicSAR", "PSAR"),
    ("PSAR", "PSAR"),
    ("MovingAverage", "MA_TREND"),
    ("EMA", "MA_TREND"),
    ("SMA", "MA_TREND"),
    ("LWMA", "MA_TREND"),
    ("Highest", "BREAKOUT_HL"),
    ("Lowest", "BREAKOUT_HL"),
    ("Donchian", "BREAKOUT_HL"),
    ("BiggestRange", "RANGE_EXP"),
    ("BarRange", "RANGE_EXP"),
    ("ATRRising", "ATR"),
    ("MTATR", "ATR"),
    ("BarHour", "TIME_SESSION"),
    ("BarDayOfWeek", "CALENDAR_DOW"),
    ("BarDayOfMonth", "CALENDAR_DOM"),
)


@dataclass(frozen=True)
class FirmaMecanismo:
    nombre: str
    orden: str
    indicadores: tuple[str, ...]
    salida: str
    simetria: str
    n_reglas_entrada: int
    lee_d1_shift0: bool
    firma: str


def _leer_xml_bytes(fuente: str | Path | bytes) -> tuple[str, bytes]:
    if isinstance(fuente, (bytes, bytearray)):
        return "<memoria>", bytes(fuente)
    p = Path(fuente)
    if p.suffix.lower() == ".sqx":
        with zipfile.ZipFile(p, "r") as z:
            for cand in ("strategy_Portfolio.xml", "strategy.xml"):
                if cand in z.namelist():
                    return p.stem, z.read(cand)
            xmls = [n for n in z.namelist() if n.lower().endswith(".xml")]
            if not xmls:
                raise ValueError(f"{p}: .sqx sin XML interno")
            return p.stem, z.read(xmls[0])
    return p.stem, p.read_bytes()


def _param_text(item: ET.Element, key: str) -> str | None:
    for pr in item.findall("Param"):
        if pr.attrib.get("key") == key:
            return (pr.text or "").strip()
    return None


def _formula_activa(param_el: ET.Element | None) -> bool:
    if param_el is None:
        return False
    f = param_el.find("Formula")
    if f is None:
        return False
    k = f.attrib.get("key", "")
    return bool(k) and not k.endswith(".None")


def _detectar_d1_shift0(root: ET.Element) -> bool:
    for item in root.iter("Item"):
        ch = _param_text(item, "#Chart#")
        sh = _param_text(item, "#Shift#")
        if ch is not None and ch != "0" and sh in ("Shift0", "0"):
            return True
    return False


def _extraer_indicadores(items: Iterable[ET.Element]) -> tuple[str, ...]:
    fams: set[str] = set()
    atr_periodos: set[str] = set()
    for item in items:
        key = item.attrib.get("key", "")
        if not key:
            continue
        if key in ("ATR", "AverageTrueRange"):
            atr_periodos.add(_param_text(item, "#Period#") or "DEFAULT")
            continue
        for pat, fam in _INDICADOR_MAP:
            if pat.lower() in key.lower():
                fams.add(fam)
                break
    if len(atr_periodos) >= 2:
        fams.add("ATR_COMP")
    elif len(atr_periodos) == 1:
        fams.add("ATR")
    if not fams:
        fams.add("PRECIO_PURO")
    return tuple(sorted(fams))


def parsear_firma_sqx(fuente: str | Path | bytes) -> FirmaMecanismo:
    """Extrae la firma estructural normalizada desde un `.sqx`, `.xml` o bytes XML."""
    nombre_def, raw = _leer_xml_bytes(fuente)
    root = ET.fromstring(raw)
    strat = root.find("./Strategy")
    nombre = (strat.attrib.get("name", "").strip() if strat is not None else "") or nombre_def

    ordenes: set[str] = set()
    dirs: set[int] = set()
    salidas: set[str] = set()
    if_items: list[ET.Element] = []
    n_entradas = 0

    for rule in root.findall(".//Event[@key='OnBarUpdate']/Rule"):
        if_el = rule.find("If")
        then_el = rule.find("Then")
        has_entry = False
        has_close = False
        has_signal_assign = False

        if then_el is not None:
            for item in then_el.iter("Item"):
                k = item.attrib.get("key", "")
                if k in _ORDEN_POR_KEY:
                    has_entry = True
                    ordenes.add(_ORDEN_POR_KEY[k])
                    d_txt = _param_text(item, "#Direction#")
                    if d_txt in ("1", "-1"):
                        dirs.add(int(d_txt))
                    for pr in item.findall("Param"):
                        pk = pr.attrib.get("key", "")
                        if pk == "#TrailingStop.TrailingStop#" and _formula_activa(pr):
                            salidas.add("TRAILING")
                        elif pk == "#ProfitTarget.ProfitTarget#" and _formula_activa(pr):
                            salidas.add("TP_AMPLIO")
                        elif pk == "#MoveSL2BE.MoveSL2BE#" and _formula_activa(pr):
                            salidas.add("BE")
                        elif pk == "#ExitAfterBars.ExitAfterBars#":
                            v = (pr.text or "").strip()
                            if v and "Cero" not in v and v != "0":
                                salidas.add("EOD_TIME")
                elif "ClosePosition" in k or "Exit" in k:
                    has_close = True
                elif "Assign" in k or k == "BooleanVariable":
                    has_signal_assign = True

        if has_entry:
            n_entradas += 1
            if if_el is not None:
                if_items.extend(list(if_el.iter("Item")))
        elif has_signal_assign and not has_close:
            if if_el is not None:
                if_items.extend(list(if_el.iter("Item")))
            if then_el is not None:
                if_items.extend(list(then_el.iter("Item")))
        if has_close and if_el is not None:
            keys_close = {it.attrib.get("key", "") for it in if_el.iter("Item")}
            if any("BarHour" in x or "BarMinute" in x or "Time" in x for x in keys_close):
                salidas.add("EOD_TIME")
            else:
                salidas.add("SIGNAL_EXIT")

    orden = "NONE" if not ordenes else (next(iter(ordenes)) if len(ordenes) == 1 else "MIXTA")
    if dirs == {1}:
        simetria = "LONG_ONLY"
    elif dirs == {-1}:
        simetria = "SHORT_ONLY"
    elif dirs == {1, -1}:
        simetria = "SIMETRICA"
    else:
        simetria = "DESCONOCIDA"

    if "EOD_TIME" in salidas:
        salida = "EOD_TIME"
    elif "TRAILING" in salidas:
        salida = "TRAILING"
    elif "TP_AMPLIO" in salidas:
        salida = "TP_AMPLIO"
    elif "SIGNAL_EXIT" in salidas:
        salida = "SIGNAL_EXIT"
    else:
        salida = "SL_ONLY"

    inds = _extraer_indicadores(root.iter("Item"))
    d1_shift0 = _detectar_d1_shift0(root)
    firma = f"{orden}|{'+'.join(inds)}|{salida}|{simetria}"
    return FirmaMecanismo(
        nombre=nombre,
        orden=orden,
        indicadores=inds,
        salida=salida,
        simetria=simetria,
        n_reglas_entrada=n_entradas,
        lee_d1_shift0=d1_shift0,
        firma=firma,
    )


def agrupar_por_correlacion(retornos_diarios: pd.DataFrame | None, nombres: list[str], umbral: float = 0.60) -> list[list[str]]:
    """Agrupa estrategias en componentes conexas cuando corr(OOS diario) > umbral.
    Si no hay tabla de retornos diarios, cada estrategia forma su propio clúster."""
    if not nombres:
        return []
    if retornos_diarios is None or retornos_diarios.empty:
        return [[n] for n in nombres]

    disp = [n for n in nombres if n in retornos_diarios.columns]
    faltan = [[n] for n in nombres if n not in retornos_diarios.columns]
    if len(disp) <= 1:
        return ([[disp[0]]] if disp else []) + faltan

    corr = retornos_diarios[disp].corr().fillna(0.0).to_numpy(dtype=float)
    visitado = [False] * len(disp)
    grupos: list[list[str]] = []
    for i in range(len(disp)):
        if visitado[i]:
            continue
        pila = [i]
        visitado[i] = True
        comp: list[str] = []
        while pila:
            u = pila.pop()
            comp.append(disp[u])
            for v in range(len(disp)):
                if not visitado[v] and corr[u, v] > umbral:
                    visitado[v] = True
                    pila.append(v)
        grupos.append(sorted(comp))
    return grupos + faltan


def _cargar_corrida(carpeta: Path, sharpe_map: dict[str, float]) -> list[dict]:
    archivos = sorted(list(carpeta.glob("*.sqx")) + list(carpeta.glob("*.xml")))
    filas = []
    for p in archivos:
        f = parsear_firma_sqx(p)
        filas.append({**asdict(f), "sharpe_oos": sharpe_map.get(f.nombre, sharpe_map.get(p.stem, np.nan))})
    return filas


def _resumir_corrida(filas: list[dict], retornos: pd.DataFrame | None, umbral_corr: float) -> tuple[dict[str, dict], int]:
    """Devuelve {firma: {n_raw, clusters, sharpe_clusters}} y total de clústeres válidos."""
    validas = [f for f in filas if not f["lee_d1_shift0"]]
    por_firma: dict[str, list[dict]] = defaultdict(list)
    for f in validas:
        por_firma[f["firma"]].append(f)

    out: dict[str, dict] = {}
    total_clusters = 0
    for firma, grupo in por_firma.items():
        nombres = [g["nombre"] for g in grupo]
        sh_lookup = {g["nombre"]: g["sharpe_oos"] for g in grupo}
        clusters = agrupar_por_correlacion(retornos, nombres, umbral=umbral_corr)
        sharpe_clusters = []
        for cl in clusters:
            vals = [sh_lookup[nm] for nm in cl if nm in sh_lookup and np.isfinite(sh_lookup[nm])]
            if vals:
                sharpe_clusters.append(float(np.median(vals)))
        total_clusters += len(clusters)
        out[firma] = {
            "n_raw": len(grupo),
            "clusters": len(clusters),
            "sharpe_oos_med": float(np.median(sharpe_clusters)) if sharpe_clusters else np.nan,
            "ejemplos": sorted(nombres)[:3],
        }
    return out, max(total_clusters, 1)


def enriquecimiento_vs_nulos(
    filas_real: list[dict],
    nulos_por_semilla: list[list[dict]],
    retornos_real: pd.DataFrame | None = None,
    retornos_nulos: list[pd.DataFrame | None] | None = None,
    umbral_corr: float = 0.60,
    umbral_lift: float = 2.0,
    min_clusters_real: int = 2,
) -> list[dict]:
    """Calcula enriquecimiento (Lift Real vs Nulos) y delta de Sharpe OOS por mecanismo."""
    if retornos_nulos is None:
        retornos_nulos = [None] * len(nulos_por_semilla)
    res_real, tot_real = _resumir_corrida(filas_real, retornos_real, umbral_corr)
    res_nulos = [_resumir_corrida(nf, ret, umbral_corr) for nf, ret in zip(nulos_por_semilla, retornos_nulos)]

    # Guardas de lookahead descartadas en real
    descartadas_shift0 = sum(1 for f in filas_real if f["lee_d1_shift0"])
    resultados = []
    for firma, dr in res_real.items():
        freq_real = dr["clusters"] / tot_real
        freqs_n = []
        sharpes_n = []
        for rn, tot_n in res_nulos:
            info_n = rn.get(firma)
            cl_n = info_n["clusters"] if info_n else 0
            # Suavizado de Laplace (0.5 / (tot + 1)) para evitar divisiones por cero si el nulo tuvo 0
            freqs_n.append((cl_n + 0.5) / (tot_n + 1.0))
            if info_n and np.isfinite(info_n["sharpe_oos_med"]):
                sharpes_n.append(info_n["sharpe_oos_med"])

        max_freq_n = max(freqs_n) if freqs_n else (0.5 / 1.0)
        med_freq_n = float(np.median(freqs_n)) if freqs_n else (0.5 / 1.0)
        lift_max = freq_real / max_freq_n
        lift_med = freq_real / med_freq_n
        max_sh_n = max(sharpes_n) if sharpes_n else np.nan
        sh_real = dr["sharpe_oos_med"]
        delta_oos = (sh_real - max_sh_n) if (np.isfinite(sh_real) and np.isfinite(max_sh_n)) else sh_real

        pasa_freq = dr["clusters"] >= min_clusters_real and lift_max >= umbral_lift
        # Sin Sharpe OOS real se decide sólo por frecuencia. Con Sharpe real y sin Sharpe de nulos, delta_oos = sh_real y se exige > 0
        # (hasta el 2026-12-03 PROMOVÍA mecanismos con Sharpe OOS < 0, p. ej. STOP|ATR+BB_BAND+RANGE_EXP|EOD_TIME).
        pasa_oos = (not np.isfinite(sh_real)) or (delta_oos > 0.0)
        if pasa_freq and pasa_oos:
            veredicto = "PROMOVER"
        elif dr["clusters"] >= min_clusters_real and lift_med >= umbral_lift:
            veredicto = "REVISAR"
        else:
            veredicto = "DESCARTAR"

        resultados.append({
            "firma": firma,
            "n_raw_real": dr["n_raw"],
            "clusters_real": dr["clusters"],
            "freq_real": round(freq_real, 4),
            "max_freq_nulo": round(max_freq_n, 4),
            "lift_vs_max": round(lift_max, 2),
            "lift_vs_med": round(lift_med, 2),
            "sharpe_oos_real_med": None if not np.isfinite(sh_real) else round(sh_real, 3),
            "max_sharpe_oos_nulo": None if not np.isfinite(max_sh_n) else round(max_sh_n, 3),
            "delta_oos": None if not np.isfinite(delta_oos) else round(delta_oos, 3),
            "veredicto": veredicto,
            "ejemplos": dr["ejemplos"],
            "nota_shift0_real": descartadas_shift0,
        })

    orden = {"PROMOVER": 0, "REVISAR": 1, "DESCARTAR": 2}
    resultados.sort(key=lambda x: (orden[x["veredicto"]], -x["lift_vs_max"], -x["clusters_real"]))
    return resultados


def generar_informe_md(resultados: list[dict], n_nulos: int, umbral_corr: float, umbral_lift: float) -> str:
    lineas = [
        "# Mecanismos candidatos extraídos del Builder SQX",
        "",
        f"- Corridas nulas comparadas: `{n_nulos}` | Umbral correlación OOS: `{umbral_corr:.2f}` | Lift mínimo vs max(nulos): `{umbral_lift:.1f}x`",
        "",
        "| Firma de mecanismo | Clústeres real (raw) | Freq real | Max freq nulo | Lift vs max | Sharpe OOS real | Max Sharpe nulo | Delta OOS | Veredicto | Ejemplos |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    for r in resultados:
        sh_r = f"{r['sharpe_oos_real_med']:.2f}" if r["sharpe_oos_real_med"] is not None else "—"
        sh_n = f"{r['max_sharpe_oos_nulo']:.2f}" if r["max_sharpe_oos_nulo"] is not None else "—"
        dl = f"{r['delta_oos']:+.2f}" if r["delta_oos"] is not None else "—"
        ej = ", ".join(r["ejemplos"])
        lineas.append(
            f"| `{r['firma']}` | {r['clusters_real']} ({r['n_raw_real']}) | {r['freq_real']:.3f} | "
            f"{r['max_freq_nulo']:.3f} | **{r['lift_vs_max']:.2f}x** | {sh_r} | {sh_n} | {dl} | "
            f"**{r['veredicto']}** | {ej} |"
        )
    return "\n".join(lineas) + "\n"


def _leer_metricas(path: Path | None) -> dict[str, float]:
    if path is None or not path.exists():
        return {}
    out: dict[str, float] = {}
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            nom = (r.get("estrategia") or r.get("name") or "").strip()
            val = r.get("sharpe_oos") or r.get("SharpeRatio_OOS") or r.get("sharpe")
            if nom and val not in (None, ""):
                try:
                    out[nom] = float(val)
                except ValueError:
                    pass
    return out


def _leer_retornos(path: Path | None) -> pd.DataFrame | None:
    if path is None or not path.exists():
        return None
    df = pd.read_csv(path)
    return df.select_dtypes(include=[np.number])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--real", required=True, type=Path, help="Carpeta con .sqx/.xml reales (Top-K OOS)")
    ap.add_argument("--nulos", required=True, nargs="+", type=Path, help="Carpetas de las corridas nulas")
    ap.add_argument("--metricas", type=Path, default=None, help="CSV opcional con columnas estrategia,sharpe_oos")
    ap.add_argument("--retornos", type=Path, default=None, help="CSV opcional con retornos diarios OOS por estrategia")
    ap.add_argument("--umbral-corr", type=float, default=0.60)
    ap.add_argument("--umbral-lift", type=float, default=2.0)
    ap.add_argument("--min-clusters", type=int, default=2)
    ap.add_argument("--out", type=Path, default=None, help="Ruta de salida Markdown")
    ap.add_argument("--json", dest="json_out", type=Path, default=None, help="Ruta opcional de salida JSON")
    a = ap.parse_args(argv)

    sh_map = _leer_metricas(a.metricas)
    ret_df = _leer_retornos(a.retornos)
    f_real = _cargar_corrida(a.real, sh_map)
    f_nulos = [_cargar_corrida(p, sh_map) for p in a.nulos]
    res = enriquecimiento_vs_nulos(
        f_real,
        f_nulos,
        retornos_real=ret_df,
        umbral_corr=a.umbral_corr,
        umbral_lift=a.umbral_lift,
        min_clusters_real=a.min_clusters,
    )
    md = generar_informe_md(res, len(a.nulos), a.umbral_corr, a.umbral_lift)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(md, encoding="utf-8")
    else:
        print(md)
    if a.json_out:
        a.json_out.parent.mkdir(parents=True, exist_ok=True)
        a.json_out.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
