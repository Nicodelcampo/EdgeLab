"""Encaje de una idea con las necesidades de Nico (config/necesidades.json), antes de diseñarla.

`evaluar` decide con números declarados (cuenta, operaciones por mes, operaciones en REP, potencia de REP, bruto necesario de
`movimiento`); `errores_preregistro` exige la línea «Encaje:» en los pre-registros desde `vigente_desde` y la vuelve a evaluar, así una
idea que no sirve para las cuentas de Nico no llega a gastar pruebas aunque el agente que la propone no lo haya pensado."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
ENCAJE_RX = r"^Encaje:\s*(.*)$"
FECHA_RX = r"^Fecha:\s*(\d{4}-\d{2}-\d{2})"
TITULO_RX = r"\A# Pre-registro: ([A-Za-z0-9_]+)"


def necesidades(root: Path | None = None) -> dict[str, Any]:
    return json.loads(((root or ROOT) / "config/necesidades.json").read_text(encoding="utf-8"))


def frecuencia_autorizada(texto: str, root: Path | None = None, camp_id: str | None = None) -> bool:
    """¿Nico autorizó esta campaña, por su nombre en el título o carpeta, por debajo de la frecuencia mínima? (`excepciones` de necesidades.json)"""
    exc = necesidades(root).get("excepciones", {})
    if camp_id and not camp_id.startswith("_") and exc.get(camp_id):
        return True
    m = re.search(TITULO_RX, texto)
    return bool(m and not m.group(1).startswith("_") and exc.get(m.group(1)))


def evaluar(cuenta: str, ops_mes: float, ops_rep: float | None = None, potencia_rep: float | None = None,
            bruto_sd: float | None = None, root: Path | None = None, frecuencia: bool = True) -> dict[str, Any]:
    """ENCAJA o NO_ENCAJA con los motivos; nada se calcula acá, sólo se compara lo declarado contra los mínimos.
    `frecuencia=False`: campaña que Nico autorizó por debajo de las operaciones por mes."""
    n = necesidades(root); m = n["minimos"]; motivos: list[str] = []
    for campo, valor in (("ops_mes", ops_mes), ("ops_rep", ops_rep), ("potencia_rep", potencia_rep), ("bruto_sd", bruto_sd)):
        if valor is not None and (not math.isfinite(valor) or valor < 0 or (campo == "potencia_rep" and valor > 1)):
            motivos.append(f"{campo} fuera de rango")
    if cuenta not in n["cuentas"]:
        motivos.append(f"cuenta «{cuenta}» desconocida; opciones: {', '.join(n['cuentas'])}")
    if frecuencia and ops_mes < m["ops_mes"]:
        motivos.append(f"{ops_mes:g} operaciones por mes < {m['ops_mes']} ({n['por_que']['ops_mes']})")
    if (ops_rep is None or ops_rep < m["ops_rep"]) and (potencia_rep is None or potencia_rep < m["potencia_rep"]):
        motivos.append(f"no se puede confirmar: REP con {ops_rep if ops_rep is not None else '?'} operaciones (mínimo {m['ops_rep']}) y potencia "
                       f"{potencia_rep if potencia_rep is not None else '?'} (mínimo {m['potencia_rep']})")
    exige = n["cuentas"].get(cuenta, {}).get("exige_movimiento", False)
    if exige and bruto_sd is None:
        motivos.append("falta el bruto necesario de `python -m edgelab movimiento` (cuenta intradía)")
    if bruto_sd is not None and bruto_sd > m["bruto_necesario_sd_max"]:
        motivos.append(f"hacen falta {bruto_sd:g} desvíos de bruto para dejar el doble del costo (máximo {m['bruto_necesario_sd_max']})")
    campos = [f"cuenta={cuenta}", f"ops_mes={ops_mes:g}"] + [f"{k}={v:g}" for k, v in (("ops_rep", ops_rep), ("potencia_rep", potencia_rep), ("bruto_sd", bruto_sd)) if v is not None]
    return dict(veredicto="NO_ENCAJA" if motivos else "ENCAJA", motivos=motivos, linea="Encaje: " + "; ".join(campos))


def leer_linea(texto: str) -> dict[str, str] | None:
    m = re.search(ENCAJE_RX, texto, re.M)
    if not m: return None
    return {k.strip(): v.strip() for k, _, v in (x.partition("=") for x in m.group(1).split(";")) if k.strip()}


def errores_preregistro(texto: str, root: Path | None = None, *, camp_id: str | None = None, exigir_rep_holdout: bool = False) -> list[str]:
    """Pre-registros con `Fecha:` desde `vigente_desde` (o `PREREGISTRO_REP/HOLDOUT` nuevos): exige «Encaje:» con números y que encaje."""
    if not ((root or ROOT) / "config/necesidades.json").exists(): return []     # repos de prueba sin necesidades declaradas
    n = necesidades(root); f = re.search(FECHA_RX, texto, re.M)
    es_rh = exigir_rep_holdout and bool(re.search(r"PREREGISTRO_(?:REP|HOLDOUT)", texto))
    if not es_rh and (not f or f.group(1) < n["vigente_desde"]): return []
    if es_rh and f and f.group(1) < n["vigente_desde"]: return []
    d = leer_linea(texto)
    if d is None:
        return ["falta la línea «Encaje: cuenta=…; ops_mes=…; ops_rep=…» (config/necesidades.json; se arma con `python -m edgelab encaje`)"]
    try:
        num = lambda k: float(d[k].replace(",", ".")) if k in d else None
        r = evaluar(d.get("cuenta", ""), num("ops_mes") or 0.0, num("ops_rep"), num("potencia_rep"), num("bruto_sd"), root, not frecuencia_autorizada(texto, root, camp_id=camp_id))
    except ValueError as ex:
        return [f"línea «Encaje:» ilegible ({ex})"]
    return [f"la idea no encaja con las necesidades de Nico: {x}" for x in r["motivos"]]


def errores_preregistro_archivo(path: Path, root: Path | None = None) -> list[str]:
    """Audita cualquier `PREREGISTRO*.md` (`PREREGISTRO.md`, `PREREGISTRO_REP.md`, `PREREGISTRO_HOLDOUT.md`), incluyendo corridas Colab/FX/binarias."""
    p = Path(path)
    texto = p.read_text(encoding="utf-8")
    es_rh = any(k in p.name.upper() for k in ("PREREGISTRO_REP", "PREREGISTRO_HOLDOUT"))
    return errores_preregistro(texto, root, camp_id=p.parent.name, exigir_rep_holdout=es_rh)


def auditar_preregistros_desde(fecha_corte: str = "2027-01-01", root: Path | None = None) -> list[str]:
    """Recorre `docs/research/*/PREREGISTRO*.md` con `Fecha: >= fecha_corte` y devuelve errores encontrados."""
    r = Path(root) if root else ROOT
    res_dir = r / "docs/research"
    if not res_dir.exists():
        return []
    out: list[str] = []
    for p in sorted(res_dir.glob("*/PREREGISTRO*.md")):
        txt = p.read_text(encoding="utf-8")
        m = re.search(FECHA_RX, txt, re.M)
        if not m or m.group(1) < fecha_corte:
            continue
        for err in errores_preregistro_archivo(p, r):
            out.append(f"{p.relative_to(r).as_posix()}: {err}")
    return out


def resumen(root: Path | None = None) -> str:
    n = necesidades(root); m = n["minimos"]
    cuentas = "; ".join(f"{k} ({', '.join(v['firmas'])})" for k, v in n["cuentas"].items())
    return (f"{n['prioridad']}\n  Cuentas: {cuentas}\n  Mínimos: ≥ {m['ops_mes']} operaciones/mes; REP ≥ {m['ops_rep']} operaciones o potencia ≥ "
            f"{m['potencia_rep']}; bruto necesario ≤ {m['bruto_necesario_sd_max']} desvíos (intradía). Antes de diseñar: `python -m edgelab encaje`.")


def verificar_medido(texto_prereg: str, ops_mes: float, ops_rep_esperadas: float, root: Path | None = None) -> list[str]:
    """Lo declarado no alcanza: con las operaciones que la regla hizo de verdad en DESC (por mes) y las que tendrá en REP (ops/mes de DESC
    × meses de REP; no mira resultados de REP), ¿sigue encajando? Sin línea «Encaje:» (pre-registros viejos) no aplica."""
    d = leer_linea(texto_prereg)
    if not d or not ((root or ROOT) / "config/necesidades.json").exists(): return []
    if any(not math.isfinite(v) or v < 0 for v in (ops_mes, ops_rep_esperadas)):
        return ["medido en DESC: frecuencia o proyección inválida"]
    if frecuencia_autorizada(texto_prereg, root): return []
    m = necesidades(root)["minimos"]; out = []
    if ops_mes < m["ops_mes"]: out.append(f"medido en DESC: {ops_mes:.2f} operaciones/mes (mínimo {m['ops_mes']}; declaradas {d.get('ops_mes', '?')})")
    if ops_rep_esperadas < m["ops_rep"]:
        out.append(f"medido en DESC: ≈ {ops_rep_esperadas:.0f} operaciones esperadas en REP (mínimo {m['ops_rep']}; declaradas {d.get('ops_rep', '?')})")
    return out


def proyectar_a5(operaciones_desc: int, desde: str, hasta: str) -> dict[str, Any]:
    """Meses completos AAAA-MM, incluidos los de cero señales. Sólo usa calendario."""
    from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_meses

    if isinstance(operaciones_desc, bool) or not isinstance(operaciones_desc, int) or operaciones_desc < 0:
        raise ValueError("Se requiere un conteo DESC entero no negativo")
    for fecha in (desde, hasta):
        if not re.fullmatch(r"[1-9]\d{3}-(0[1-9]|1[0-2])", fecha):
            raise ValueError("Usar meses AAAA-MM")
    if desde > hasta or int(hasta.replace("-", "")) >= HOLDOUT_PRIMERA_SESION_INT // 100:
        raise ValueError("Período invertido o fuera de desarrollo")
    meses = [bloque for anio in range(int(desde[:4]), int(hasta[:4])+1)
             for mes, bloque in a5_meses(anio).items() if desde <= f"{anio}-{mes:02d}" <= hasta]
    d, r = meses.count("DESC"), meses.count("REP")
    if not d:
        raise ValueError("El período no incluye meses DESC")
    return dict(meses_desc=d, meses_rep=r, ops_mes=operaciones_desc/d, ops_rep=operaciones_desc*r/d)


def proyectar_operaciones(archivo: Path, desde: str, hasta: str, filtros: list[str]) -> dict[str, Any]:
    """Cuenta una cartera swing DESC ya exportada. Un contrato por mercado, sin reentrada al salir."""
    import csv
    import gzip
    from datetime import date, timedelta
    from functools import lru_cache
    from edgelab.holdout import a5_bloque

    proyectar_a5(0, desde, hasta)
    variantes = {"regla", "regimen", "modo", "tope", "variante", "estrategia"}
    seleccion = {}
    for filtro in filtros:
        campo, _, valor = filtro.partition("=")
        if campo not in variantes or not valor or campo in seleccion:
            raise ValueError(f"Filtro inválido o repetido: {filtro}")
        seleccion[campo] = valor

    @lru_cache(maxsize=8192)
    def sesion(texto: str) -> date:
        if not re.fullmatch(r"[0-9]{8}", texto):
            raise ValueError("Fecha inválida, usar AAAAMMDD")
        dia = date.fromisoformat(texto)
        if not desde <= dia.isoformat()[:7] <= hasta or dia.weekday() >= 5 or a5_bloque(texto) != "DESC":
            raise ValueError(f"Sesión fuera del calendario DESC solicitado: {texto}")
        return dia

    abrir = gzip.open if archivo.suffix == ".gz" else open
    operaciones = []
    valores = {}
    with abrir(archivo, "rt", encoding="utf-8-sig", newline="") as f:
        lector = csv.DictReader(f, strict=True)
        columnas = lector.fieldnames or []
        if len(columnas) != len(set(columnas)) or not {"sesion", "salida", "mercado", "completo", *seleccion}.issubset(columnas):
            raise ValueError("Columnas repetidas o faltantes. Se requieren sesion, salida, mercado, completo y los filtros")
        for fila in lector:
            if None in fila or None in fila.values():
                raise ValueError(f"Fila irregular en línea {lector.line_num}")
            if any(fila[c] != v for c, v in seleccion.items()):
                continue
            for c in sorted(variantes.intersection(columnas)):
                if valores.setdefault(c, fila[c]) != fila[c]:
                    raise ValueError(f"Se mezclan variantes. Especificar --filtro {c}=VALOR")
            inicio, fin = sesion(fila["sesion"]), sesion(fila["salida"])
            mercado = fila["mercado"].strip().upper()
            estado = fila["completo"].lower()
            if not mercado or fin <= inicio or estado not in ("true", "false", "1", "0"):
                raise ValueError(f"Mercado, duración o estado inválido en línea {lector.line_num}")
            dia = inicio + timedelta(days=1)
            while dia < fin:
                if dia.weekday() < 5:
                    sesion(dia.strftime("%Y%m%d"))
                dia += timedelta(days=1)
            operaciones.append((inicio, fin, mercado, estado in ("true", "1")))
    if not operaciones:
        raise ValueError("La selección no tiene filas")
    activos = {}
    fechas = set()
    total = pico = 0
    for inicio, fin, mercado, completa in sorted(operaciones):
        activos = {m: t for m, t in activos.items() if t >= inicio}
        if mercado in activos:
            raise ValueError(f"Entrada duplicada o solapada en {mercado} el {inicio}")
        activos[mercado] = fin
        pico = max(pico, len(activos))
        if completa:
            fechas.add(inicio)
            total += 1
    datos = proyectar_a5(total, desde, hasta)
    return dict(datos, completas=total, incompletas=len(operaciones)-total, fechas=len(fechas),
                fechas_mes=len(fechas)/datos["meses_desc"], simultaneas=pico)
