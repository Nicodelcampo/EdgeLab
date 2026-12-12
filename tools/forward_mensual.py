"""Forward automático: foto mensual congelada de lo que se opera y estado de frescura de cada serie de forward.

`foto` escribe docs/forward/FOTO_<AAAAMM>.json: cartera vigente del motor (V3-T, `motor_v3_20261130`), nivel/tamaño de cada edge
(`docs/cartera/EDGES_PROBABLES.md` vía `tools/edges_probables.py`), reglas congeladas nuevas (Tesoros fin de mes), commit del código y
sha256 del libro de evidencia; y agrega una línea a docs/forward/REGISTRO_FORWARD.jsonl (append-only). Una foto no se reescribe: el
forward se mide siempre contra lo que se congeló ese mes.
`estado` lista la última fecha de cada salida de forward conocida y marca las que tienen más de `--dias` (7) de atraso.

Uso: python tools/forward_mensual.py foto [--mes AAAAMM] | estado [--dias 7]
Flujo completo: docs/forward/FLUJO_SEMANAL.md
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

DIR = ROOT / "docs/forward"
REGISTRO = DIR / "REGISTRO_FORWARD.jsonl"
LIBRO = ROOT / "docs/research/vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json"
MOTOR = ROOT / "docs/research/motor_v3c_20261208/RESULTADO.json"   # V3-C (K70): sin CME sin ajuste de roll ni H1; medio tamaño
# 2027 en adelante: la cartera que regenera `tools/motor_v3c_regenerar_20270101.py` el 1 de enero (V3-C, datos a 2026-09-30).
MOTOR_ANUAL = {2026: (MOTOR, "cartera_vigente_V3C_2026"),
               2027: (ROOT / "docs/research/motor_v3c_20261208/CARTERA_2027.json", "cartera_vigente_V3C_2027")}
SALIDAS = {
    "regimen_forward (T, R, Z-banda, SOM, Franklin, canasta T+R)": ("docs/research/regimen_forward_20261119", r"FORWARD_(\d{8})\.json"),
    "cartera v2/v3 (embudo, sólo vigilancia)": ("docs/research/cartera_20261116", r"FORWARD(?:_V3)?\.json"),
    "fotos mensuales": ("docs/forward", r"FOTO_(\d{6})\.json"),
    "forward con e-proceso (motor V3-C, Tesoros, fábrica de primas)": ("docs/research/forward_eproceso_20261211", r"FORWARD_(\d{8})\.json"),
}
TESOROS = dict(id="TESOROS_FIN_MES_LARGO", regla="comprar TLT/IEF (o ZN/ZF) al cierre del antepenúltimo día hábil del mes, vender al cierre "
               "del último", origen="docs/research/tesoros_fin_de_mes_20261130/RESULTADO.md")
# 2026-12-03: regla de cartera del Meta-Simulador V3, a forward SIN subir la confianza (es la mejor de 12 configuraciones sobre 16 años,
# P(OOS>0) 0,81, p10 del Sharpe −0,25). Se congela y se mide; no da tamaño.
METASIMU_V3 = dict(id="METASIMU_V3_C1_NEFF3", regla="canasta escalonada C1 1,0 / C2 0,6 / C3 0,25 / C4 0, N_eff objetivo 3 (rango 3–8), "
                   "regenerada cada 12 meses, 10 % de volatilidad causal", nivel="PISTA (sin tamaño)",
                   origen="docs/research/metasimu_confianza_v3_20261201/RESULTADO.md")

# 2026-12-08 (reencauce, `docs/research/reencauce_20261208/REENCAUCE.md`): familias de la fábrica de primas que pasaron su tamiz causal.
# Su HOLDOUT A5 tiene potencia 0,32–0,55 con N 48 meses (E8: no se gasta la apertura única); la ruta con potencia es el forward. Se
# congelan con el código del commit de la foto (función y parámetros por defecto) y se miden en exceso de caja. Sin tamaño (PISTA).
FABRICA_PRIMAS = [dict(id=i, regla=f"{mod}::{fn} con sus parámetros por defecto, 1x costos, exceso de caja", nivel="PISTA (sin tamaño)",
                       refuta="Sharpe del forward con IC 90 % debajo de 0,30 (lectura en dos preguntas, pregunta 1) o e-proceso por futilidad",
                       origen=o)
                  for i, mod, fn, o in (
                      ("FAM_CALENDARIO_FLUJOS", "edgelab/fabrica_primas_prop.py", "generar_familia_calendario",
                       "docs/research/fabrica_primas_prop_20261206/RESULTADO.md"),
                      ("FAM_ESTAC_METALES_ENERGIA", "edgelab/fabrica_primas_prop_v2.py", "generar_estacionalidad_commodities",
                       "docs/research/fabrica_primas_prop_v2_20261206/RESULTADO.md"),
                      ("FAM_CREDITO_FTQ_ROTACION", "edgelab/fabrica_primas_prop_v2.py", "generar_credito_ftq",
                       "docs/research/fabrica_primas_prop_v2_20261206/RESULTADO.md"),
                      ("FAM_GLOBAL_DUAL_MOM", "edgelab/fabrica_primas_prop_v2.py", "generar_global_dual_mom",
                       "docs/research/fabrica_primas_prop_v2_20261206/RESULTADO.md"),
                      ("FAM_BONOS_METALES_MOM_ACTIVO", "edgelab/fabrica_frecuente_prop_v4.py", "generar_bonos_metales_mom_activo",
                       "docs/research/fabrica_frecuente_prop_v4_20261206/RESULTADO.md"))]

# 2026-12-12: reversión tras un shock de rango en metales (GC, SI, HG), tenencia de 10 sesiones, a papel SIN subir la confianza
# (decisión del coordinador del proyecto sobre el PR 218, no un pedido literal de Nico). En DESC no pasó E0: placebo de momento p 0,038,
# neto p 0,138 (+0,13 desvíos por operación, IC 95 % −0,11 a +0,37), 0,9 operaciones por mes. Candidata débil de cartera; no cuenta
# como hallazgo y no da tamaño.
SHOCK_METALES = dict(id="E0_T2_SHOCK_REV_K10_METALES",
                     regla="edgelab/discovery/e0_canastas.py, canasta (SHOCK_REV, 10, METALES) con sus fronteras y costos canónicos",
                     nivel="PISTA (sin tamaño)",
                     refuta="IC 95 % del neto por operación debajo de +0,02 desvíos o e-proceso por futilidad",
                     origen="docs/research/e0_canastas_t2_20261212/RESULTADO_LOTE_A.md")


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception:
        return ""


def cartera_motor(mes: str) -> tuple[Path, str]:
    """Archivo y clave de la cartera del motor vigente en el mes AAAAMM. Sin la cartera del año (la del 1 de enero), no hay foto."""
    anio = int(str(mes)[:4])
    if anio not in MOTOR_ANUAL:
        raise SystemExit(f"no hay cartera del motor declarada para {anio}: agregarla a MOTOR_ANUAL tras regenerarla")
    f, k = MOTOR_ANUAL[anio]
    if not f.exists():
        raise SystemExit(f"falta {f.relative_to(ROOT)}: correr antes la regeneración anual del motor "
                         f"(python tools/motor_v3c_regenerar_{anio}0101.py)")
    return f, k


def foto(mes: str | None = None) -> dict:
    import edges_probables as E
    mes = mes or dt.date.today().strftime("%Y%m")
    destino = DIR / f"FOTO_{mes}.json"
    if destino.exists():
        raise SystemExit(f"{destino.name} ya existe: una foto no se reescribe")
    cfg = json.loads(E.CONFIG.read_text(encoding="utf-8"))
    libro = json.loads(LIBRO.read_text(encoding="utf-8"))
    edges = [dict(id=x["id"], nivel=x["nivel"], p_pos=round(x["p_pos"], 3), factor=round(x["factor"], 3), ejecucion=x["ejecucion"])
             for x in E.clasificar(libro, cfg) if x["nivel"] != "PISTA"]
    motor_f, motor_k = cartera_motor(mes)
    motor = json.loads(motor_f.read_text(encoding="utf-8"))[motor_k]
    f = dict(mes=mes, creada=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), commit=_commit(),
             sha_libro=_sha(LIBRO), sha_motor=_sha(motor_f), motor_origen=motor_f.relative_to(ROOT).as_posix(), edges=edges,
             motor_v3c=motor, reglas_nuevas=[TESOROS, METASIMU_V3, *FABRICA_PRIMAS, SHOCK_METALES])
    DIR.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(f, indent=1, ensure_ascii=False), encoding="utf-8")
    with REGISTRO.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(dict(mes=mes, archivo=destino.name, sha=_sha(destino), commit=f["commit"]), ensure_ascii=False) + "\n")
    print(f"foto {destino.relative_to(ROOT)}: {len(edges)} edges, motor {len(motor)} estrategias")
    return f


def estado(dias: int = 7, hoy: dt.date | None = None) -> list[dict]:
    hoy = hoy or dt.date.today()
    filas = []
    for nombre, (carpeta, rx) in SALIDAS.items():
        fechas = []
        for p in (ROOT / carpeta).glob("*.json"):
            m = re.fullmatch(rx, p.name)
            if m and m.groups():
                g = m.group(1)
                fechas.append(dt.datetime.strptime(g + ("01" if len(g) == 6 else ""), "%Y%m%d").date())
            elif m:
                fechas.append(dt.date.fromtimestamp(p.stat().st_mtime))
        ultima = max(fechas) if fechas else None
        atraso = (hoy - ultima).days if ultima else None
        filas.append(dict(serie=nombre, ultima=str(ultima) if ultima else "—", atraso_dias=atraso,
                          alerta=(atraso is None or atraso > dias)))
    for x in filas:
        print(f"{'ATRASADA' if x['alerta'] else 'ok':8s} {x['serie']}: última {x['ultima']} ({x['atraso_dias']} días)")
    return filas


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("foto"); a.add_argument("--mes")
    b = sub.add_parser("estado"); b.add_argument("--dias", type=int, default=7)
    x = ap.parse_args()
    foto(x.mes) if x.cmd == "foto" else estado(x.dias)


if __name__ == "__main__":
    main()
