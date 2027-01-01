"""CLI transaccional unificado de EdgeLab (`python -m edgelab`).

Subcomandos (la lista completa y viva sale de `python -m edgelab --help` y de `docs/RECURSOS_EDGELAB.md`):
  - `inicio`                Qué requiere atención, campañas a medio cerrar y pistas vivas. Primer comando de cada sesión.
  - `sueltos`               Trabajo medido que no está en esta rama: otros worktrees e informes de agentes fuera del repo; `--absorber` los trae.
  - `buscar`                Antecedentes de una idea + código que ya lo hace (+ índice FTS5).
  - `indexar-investigacion` Construye, audita y consulta `docs/research/research_index.sqlite` (FTS5/BM25 sin sellados).
  - `encaje`                Compara cuenta, operaciones/mes y bruto contra `config/necesidades.json`.
  - `contexto-ideas`        Genera `docs/research/CONTEXTO_PARA_PROPONER.md` para proponer ideas sin repetir.
  - `triage`                Evalúa una propuesta externa de ideas (encaje + choques `NO_REPETIR`).
  - `m1-a-parquet`          Convierte descargas M1 por contrato de NT8 a parquet canónico líder (sin sellado).
  - `puerta`                Puerta previa a una corrida.
  - `forja`                 Crea, mide, corta y junta estrategias sola, en Kaggle o acá (docs/FORJA.md).
  - `matriz`                Bruto esperado contra costo por mercado, mecanismo y hora (docs/MATRIZ_CONOCIMIENTO.md).
  - `movimiento`            Movimiento contra costo de un mercado o un par, sin mirar ganancias. Antes de pre-registrar.
  - `confirmar-sintetico`  Qué desempeño en sintético necesita el motor (requisito) o veredicto de un resultado real con n acotado.
  - `potencia`              Antes de abrir REP u HOLDOUT: t esperado y probabilidad de pasar con los meses que quedan.
  - `cerrar`                Arma RESULTADO.md, factor, MEDIDO/NO MEDIDO, índices, tests y commit desde `LECTURA.json`.
  - `cuenta`                Evalúa una serie diaria en cuentas prop por saldo (reglas en config).
  - `doctor-datos`          Audita disponibilidad de datasets locales sin tocar rutas selladas.
  - `nueva-campana`         Consulta antecedentes y crea `PREREGISTRO.md` validado.
  - `bloquear`              Valida, commitea aislado y registra pruebas (global o `--shard`).
  - `auditar`               Corre diagnóstico forense rápido sobre CSV/JSON de resultados.
  - `colab-run`             Lanza un script en Colab con `cloud_kit` y cierre seguro.
  - `sync-kaggle-catalog`   Actualiza `config/kaggle_catalog.json` con datasets privados vivos.
  - `cerrar-desc`           Audita un `RESULTADOS.json` `DESC` (fugas A5, BH-FDR y meseta).
  - `radar`                 Prioriza pistas vivas, familias saturadas y símbolos poco explorados.
  - `techo-fx`              Guía previa de costo FX prop (swap asimétrico) y `pBE` de binarias.
  - `recursos`              Mapa vivo de SDK, datasets, condiciones y ejecutores.

K68: excluye — el CLI no calcula retornos ni PnL sobre M1_nonadj_utc; sólo documenta la salida del subcomando m1-a-parquet.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab.research import diagnostico_grilla as DG
from edgelab.research.memoria_activa import detectar_colisiones
from edgelab.sdk.cartera import estres_episodios_mensual
from edgelab.sdk.datos import inventario_datos
from edgelab.sdk.gobernanza import bloquear_campana, plantilla_preregistro, verificar_preregistro

ROOT = Path(__file__).resolve().parents[1]


def cmd_doctor_datos(as_json: bool = False) -> int:
    items = inventario_datos()
    if as_json:
        print(json.dumps(items, indent=2, ensure_ascii=False))
        return 0
    print(f"{'ID':30} | {'EXISTE':6} | {'ITEMS':6} | {'ACCESO':28} | RUTA")
    print("-" * 110)
    for it in items:
        c = "-" if it["conteo_elementos"] is None else str(it["conteo_elementos"])
        print(f"{it['id'][:30]:30} | {('vacía' if it['conteo_elementos'] == 0 else 'sí' if it['existe'] else 'no'):6} | {c:6} | {it['acceso_agente'][:28]:28} | {it['ruta']}")
    return 0


def _correr(*args: str, mostrar: bool = True) -> tuple[int, str]:
    """Corre una herramienta existente de `tools/` desde la raíz del repo (el CLI no reimplementa ninguna)."""
    r = subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if mostrar: print((r.stdout + r.stderr).rstrip())
    return r.returncode, r.stdout + r.stderr


def _pr_sin_integrar(dias: int = 3, ventana: int = 90) -> list[str] | None:
    """PR abiertos hacia la rama viva, quietos hace más de `dias` y tocados en la `ventana`. None si no hay red o `gh`."""
    try:      # REST y no `gh pr list`: en la nube GitHub rechaza GraphQL y el aviso decía siempre «no se pudo consultar» (2026-12-30)
        r = subprocess.run(["gh", "api", "repos/{owner}/{repo}/pulls?state=open&base=foundation/f0b-compatibility-probe&per_page=100"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=10)
        if r.returncode: return None
        hoy = dt.date.today(); edad = lambda p: (hoy - dt.date.fromisoformat(p["updated_at"][:10])).days
        return [f"PR {p['number']} ({p['updated_at'][:10]}): {p['title'][:100]}" for p in json.loads(r.stdout) if dias < edad(p) <= ventana]
    except (OSError, ValueError, subprocess.TimeoutExpired): return None


def cmd_inicio(dias: int = 60) -> int:
    from edgelab.research import factores as FA
    from edgelab.sdk.cierre_campana import abiertas
    from edgelab.research import contexto_agentes as CA
    print(CA.resumen() + "\n"); sys.stdout.flush()      # primero lo que no se puede perder, por si lo demás tarda
    cod, txt = _correr("tools/estado.py", mostrar=False)
    print("ÁRBOL: " + ("todo alineado" if not cod else "requiere atención\n" + txt.split("REQUIERE ATENCIÓN:")[-1].strip("\n")))
    ab = abiertas(); desde = (dt.date.today() - dt.timedelta(days=dias)).strftime("%Y%m%d"); rec = [a for a in ab if a["fecha"] >= desde]
    print(f"\nCAMPAÑAS SIN CERRAR: {len(rec)} de los últimos {dias} días ({len(ab) - len(rec)} más viejas)")
    for a in rec: print(f"  {a['campania']}: {a['falta']}")
    viejos = _pr_sin_integrar()
    if viejos is None: print("\nPR SIN INTEGRAR: no se pudo consultar GitHub")
    elif viejos: print(f"\nPR SIN INTEGRAR hace más de 3 días: {len(viejos)} (lo medido ahí no está en esta rama; se unen con `git merge` + `tools/unir_registros.py resolver`)\n  " + "\n  ".join(viejos))
    from edgelab.research import sueltos as SU
    if s := SU.resumen(): print("\nTRABAJO SUELTO (medido y fuera de esta rama; registrarlo antes de proponer algo parecido):\n" + s)
    if (e := ROOT / "docs/sinapsis/ESTADO.json").exists():
        q = json.loads(e.read_text(encoding="utf-8")); print(f"\nSINAPSIS: {'prendida' if q['prendida'] else 'APAGADA'}, {q['estrategias']} estrategias, clima de índices {'aprueba' if q['clima']['aprueba'] else 'no pasa'}. Detalle: python -m edgelab sinapsis")
    es = FA.cargar()
    for est in ("EN_SEGUIMIENTO", "PISTA_VIVA"):
        s = sorted((e for e in es if e["estado"] == est), key=lambda e: e["fecha"], reverse=True); print(f"\n{est}: {len(s)} (últimas 5)")
        for e in s[:5]: print(f"  {e['fecha']} {e['id']} -> {e['siguiente'][:150]}")
    from edgelab.research.encaje import resumen
    print("\nNECESIDADES DE NICO (config/necesidades.json): " + resumen())
    print("\nFLUJO: encaje -> buscar -> nueva-campana -> bloquear -> puerta -> piezas -> armar --correr | confirmar -> cerrar --commit. Plan y traspaso: docs/FRENTES_20261221.md. Contexto: docs/ESTADO_VIVO.md; recursos: docs/RECURSOS_EDGELAB.md")
    return 0


def cmd_sueltos(absorber: list[str] | None, fuente: str, fecha: str | None, gancho: bool) -> int:
    from edgelab.research import sueltos as SU
    if gancho:      # fin de turno: sólo avisa si acá quedó una corrida terminada sin cerrar
        from edgelab.sdk.cierre_campana import abiertas
        ab = [a["campania"] for a in abiertas() if a["falta"].startswith("cerrar")]
        if ab: print(json.dumps({"systemMessage": "EdgeLab: corrida terminada sin cerrar: " + ", ".join(ab) + ". Cerrar con `python -m edgelab cerrar <id> --commit`."}, ensure_ascii=False))
        return 0
    if absorber:
        r = SU.absorber(absorber, fuente, fecha or dt.date.today().isoformat()); print(json.dumps(r, indent=1, ensure_ascii=False))
        print("Falta el juicio: resumir en EXPLORACION.md y registrar lo que valga con tools/factores.py."); return 0
    w, e = SU.en_worktrees(), SU.informes_externos()
    print(f"CAMPAÑAS EN OTROS WORKTREES: {len(w)}"); [print(f"  {x['campania']}: {x['falta']}\n    " + "\n    ".join(x["donde"])) for x in w]
    print(f"INFORMES FUERA DEL REPO: {len(e)}"); [print(f"  {x['fecha']} {x['fuente']}: {x['archivo']}") for x in e]
    return 0


def cmd_encaje(cuenta: str, ops_mes: float, ops_rep: float | None, potencia_rep: float | None, bruto_sd: float | None) -> int:
    from edgelab.research.encaje import evaluar, resumen
    r = evaluar(cuenta, ops_mes, ops_rep, potencia_rep, bruto_sd)
    print(resumen() + f"\n\n{r['veredicto']}")
    for x in r["motivos"]: print(f"  - {x}")
    print(("\nPegar en el pre-registro:\n" if not r["motivos"] else "\nNo diseñar esta idea así; cambiarla o descartarla. Línea: ") + r["linea"])
    return 0 if not r["motivos"] else 1


def cmd_buscar(idea: str, familia: str | None, largo: bool = False) -> int:
    from edgelab.research import memoria_corta as MC
    print(MC.pagina(idea)); sys.stdout.flush()
    if not largo and not familia:
        from tools.parciales import consultar
        from tools.antecedentes import palabras
        print("\n".join(consultar(palabras(idea))))
        _, c = _correr("tools/existente.py", "buscar", idea, "-k", "4", mostrar=False); print("\n== Código parecido (verlo: python -m edgelab codigo <módulo.función>) ==\n" + "\n".join(re.sub(r"\s{2,}", "  ", l.strip())[:190] for l in c.splitlines() if ".py:" in l))
        _, r = _correr("tools/antecedentes.py", idea, "--solo-ramas", mostrar=False); print("\n" + r.strip()); return 0
    a, _ = _correr("tools/antecedentes.py", idea, *(["--familia", familia] if familia else []))
    from edgelab.sdk.fichas import ya_medidas
    if fichas := ya_medidas(idea): print("\n== Fichas ya medidas (sólo DESC) ==\n" + "\n".join(fichas))
    # La ficha de antecedentes ya incluye los ocho resultados de existente.buscar.
    return a


def cmd_cerrar(camp_id: str, commit: bool = False) -> int:
    from edgelab.sdk.cierre_campana import cerrar
    git = lambda *a: subprocess.run(["git", "-c", "core.quotepath=off", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    antes = set(git("status", "--porcelain", "-uall").splitlines())
    r = cerrar(camp_id)
    if r["estado"] == "FALTA_LECTURA":
        print(f"Creada {r['lectura']}: completar la lectura y volver a correr. Se puede citar (primeras rutas):\n  " + "\n  ".join(r["citables"])); return 2
    print(f"{r['resultado']} generado; factor: {r['factor']}")
    if r["numeros_a_mano"]: print("AVISO, decimales escritos a mano (citarlos si salen de la corrida):", ", ".join(r["numeros_a_mano"][:25]))
    cod, _ = _correr("tools/cierre.py")
    if cod: print("\nNO SE COMMITEA: el cierre falló."); return 1
    if not commit: return 0
    lec = json.loads((ROOT / "docs/research" / camp_id / "LECTURA.json").read_text(encoding="utf-8"))
    # sólo entra lo de la campaña y lo que generó este comando; un cambio ajeno que ya estaba en el árbol queda afuera y se avisa
    propios = [f"docs/research/{camp_id}", *lec.get("herramientas", []), "docs/research/FACTORES.jsonl", "docs/research/LIBRO_LORD.json", "docs/research/HFT_ZONAS_ES_MEDIDO_Y_NO_MEDIDO.md"]
    propios += [x[3:] for x in git("status", "--porcelain", "-uall").splitlines() if x not in antes and x[:2].strip() in ("M", "A")]
    propios += [s for s in json.loads((ROOT / "config/indices.json").read_text(encoding="utf-8"))["salidas"] if (ROOT / s).exists()]
    git("add", "--", *dict.fromkeys(propios)); git("commit", "-m", f"research({camp_id}): {lec['factor']['estado']} - cierre de campaña")
    print(git("show", "--stat", "--format=%h %s", "HEAD")); resto = git("status", "--porcelain").strip()
    if resto: print("QUEDÓ SIN COMMITEAR (no es de esta campaña):\n" + resto)
    return 0


def cmd_cuenta(ruta: str, col: str, minimo: str | None, planes: list[str] | None, dias_anio: int, costo_plano: float, as_json: bool,
               bruto: str | None = None, estres_vivo: bool = False, estres_propio: bool = False, capital: float = 100_000.0) -> int:
    from edgelab.propfirm import cuenta as CU
    cat = CU.planes(); nombres = planes or list(cat); malos = [n for n in nombres if n not in cat]
    if malos: raise SystemExit(f"plan desconocido {malos}; hay: {', '.join(cat)}")
    df = pd.read_csv(ruta if Path(ruta).is_absolute() else ROOT / ruta)
    min_s = df[minimo] if minimo else None
    r = CU.evaluar(df[col], min_s, nombres, dias_anio=dias_anio, costo_plano_1x=costo_plano, bruto=df[bruto] if bruto else None)
    if estres_vivo:
        plan_el, vol_el, _ = r["elegido"].split("|")
        vol_num = float(vol_el.replace("vol", "")) / 100.0
        r["estres_vivo"] = CU.estres_ejecucion(df[col], min_s, cat[plan_el], vol_anual=vol_num, dias_anio=dias_anio, costo_plano_1x=costo_plano)
    if estres_propio:
        r["estres_propio"] = CU.estres_capital_propio(df[col], min_s, capital=capital, dias_anio=dias_anio)
    if as_json: print(json.dumps(r, indent=1, ensure_ascii=False)); return 0
    if not minimo: print("AVISO: sin mínimo del día; los límites diarios se miden al cierre y salen optimistas.")
    print(f"{r['dias']} días, vol anual 1x {r['vol_anual_1x']:.3f}. Por cuenta; media contraída a la mitad y, entre paréntesis, sin ventaja")
    print(f"{'plan':26} {'neto 12 m':>18} {'P(cobro 12 m)':>15} {'neto 24 m':>18} {'meses 1er cobro':>16}")
    for k, e in r["tabla"].items():
        if not k.endswith("|contraida"): continue
        z = r["tabla"][k.replace("contraida", "cero")]
        print(f"{k[:-10]:26} {e['neto12']:>9} ({z['neto12']:>6}) {e['p_retiro12']:>6} ({z['p_retiro12']:>5}) {e['neto24']:>9} ({z['neto24']:>6}) {str(e['meses_primer_retiro']):>16}")
        n = r["tabla"].get(k.replace("contraida", "bruto_cero"))
        print(f"{'':26} con una sola evaluación: {e['p_una12']} ({z['p_una12']})" + (f"; si la señal no vale nada: {n['p_retiro12']}, con una sola {n['p_una12']}, neto {n['neto12']}" if n else ""))
    print(f"elegido {r['elegido']}: {'APTA' if r['apta'] else 'NO APTA'} (P(cobro 12 m) >= 0,5 y neto mayor que cero y que sin ventaja)")
    if gp := r.get("guia_prop"):
        print(f"GUIA PROP ({gp['veredicto_guia']}, Sharpe 1x={gp['sharpe_1x']:.3f}): {gp['nota_guia']}")
    if ev := r.get("estres_vivo"):
        print(f"\nESTRES VIVO PROP ({ev['veredicto_estres']}): peor_lo_base={ev['peor_lo_base']:.4f}, shock_2x={ev['peor_lo_shock_x2']:.4f} vs lim_dia={ev['limite_dia_prop']:.4f}, factor_seguro_2x={ev['factor_tamano_seguro_x2']:.3f}, DLL_broker_sug={ev['dll_broker_sugerido']:.4f}")
        for nom, sc in ev["escenarios"].items():
            print(f"  {nom:28} neto12={sc['neto12']:>8} P12={sc['p_retiro12']:.3f} evals24={sc['evals24']:.2f} retiros24={sc['retiros24']:.2f}")
        print(f"  Nota: {ev['nota_estres']}")
    if ep := r.get("estres_propio"):
        print(f"\nESTRES CAPITAL PROPIO ${ep['capital']} ({ep['veredicto_propio']}): peor_dia_gap2.5x={ep['peor_dia_gap_x25_pct']:.4f}, factor_dd20={ep['factor_tamano_max_dd20']:.3f}, freno_mitad=-${ep['freno_mitad_usd']}, freno_pausa=-${ep['freno_pausa_usd']}")
        for nom, sc in ep["escenarios"].items():
            print(f"  {nom:28} neto24={sc['neto24_medio_usd']:>9} DD_med={sc['max_dd_mediano_pct']:.3f} DD_p95={sc['max_dd_p95_pct']:.3f} P(>15%)={sc['p_dd_gt_15']:.3f}")
        print(f"  Nota: {ep['nota_propio']}")
    return 0


def cmd_confirmar_sintetico(args) -> int:
    """Método de docs/research/METODO_CONFIRMACION_SINTETICA.md (edgelab.discovery.confirmacion_sintetica)."""
    from edgelab.discovery import confirmacion_sintetica as CS
    if args.modo == "requisito":
        out = CS.requisito(args.prior, args.fric, args.potencia)
    else:
        if not (args.sim and args.real):
            raise SystemExit("veredicto necesita --sim (JSON de mundos) y --real (npz con M y N)")
        from edgelab.discovery.recuperacion_dr2 import MECANISMOS
        objetivos = {m: v["objetivo"] for m, v in MECANISMOS.items()}
        out = CS.veredicto_desde_archivos(args.sim, args.real, args.alfa, args.t_mitad, args.prior, args.fric,
                                          args.compatible, objetivos, reps_placebo=args.reps)
    print(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    return 0


def cmd_movimiento(mercados: list[str], ventanas: list[str]) -> int:
    from edgelab.research import movimiento_costo as MC
    print(f"{'mercado':10} {'ventana':13} {'sesiones':>8} {'desvío pb':>10} {'costo pb':>9} {'bruto necesario':>16}  lectura")
    for m in mercados:
        for v in ventanas:
            r = MC.medir(m, v); print(f"{m:10} {v:13} {r['sesiones']:>8} {r['desvio_pb']:>10} {r['costo_pb']:>9} {r['bruto_necesario_sd']:>13} sd  {r['lectura']}")
    print("Bruto necesario = 2 costos, en desvíos del movimiento. No mira ganancias: no gasta pruebas. Más de 0,6 sd: buscar otra cosa."); return 0


def cmd_matriz(mercado: str | None, mecanismo: str | None, entrada: str | None, tope: int, con_examen: bool, ideas: str | None = None, sugerir: str | None = None) -> int:
    from edgelab.research import matriz as MZ

    if sugerir is not None:
        q = MZ.sugerir(ROOT, sugerir, mercado)
        for f in q[:tope]:
            print(f"{f['regla'][:28]:28s} {f['mercado']:4s} {float(f['ops_mes']):6.1f} ops/mes | probar {f['factor']} {f['lado']} | bruto {float(f['bruto']):+.3f} +{float(f['mejora_esperada']):.3f} costo {float(f['costo']):.3f} | t por mes {float(f['t_mes']):+.1f}, {'coinciden' if f['coincide'] == '1' else 'no coinciden'} las dos mitades")
        print(f"{len(q)} sugerencias (DESC, ATR20). Ordenan qué probar; la mejora real fue una cuarta parte de la medida al elegirlas."); return 0

    if ideas is not None:
        q = MZ.buscar_ideas(ROOT, ideas, mercado)
        for f in q[:tope]:
            print(f"#{f['idea']:>3} {f['nombre'][:78]:78s} | {float(f['ops_mes']):6.1f} ops/mes | bruto {float(f['bruto']):+.3f} costo {float(f['costo']):.3f} neto {float(f['neto']):+.3f} t {float(f['t']):+.2f} | {f['veredicto']}")
        print(f"{len(q)} ideas ya medidas (mejor variante de cada una, DESC, ATR20)."); return 0
    d = MZ.leer(ROOT)
    if con_examen:
        print("Error al predecir los años no vistos (menos es mejor): " + ", ".join(f"{k} {v:.1f}" for k, v in MZ.examen(d).items())); return 0
    filas, n = MZ.consultar(d, mercado, mecanismo, entrada, tope)
    if not filas:
        print("Sin casillas para ese pedido. Mercados: " + ", ".join(sorted(set(d["mercado"])))); return 1
    print("mercado  mecanismo     entra  sale   stop | ops/mes | bruto medido  esperado (±)   costo | neto esperado, ATR20")
    for f in filas:
        print(f"{f['mercado']:8s} {f['mecanismo']:12s} {f['entrada']}  {f['salida']}  {f['stop']:4s} | {f['ops_mes']:7.1f} | {f['medido']:+12.3f}  {f['esperado']:+.3f} ({f['sd']:.3f})  {f['costo']:.3f} | {f['neto']:+.3f}")
    pagan = sum(f["neto"] > 0 for f in filas)
    print(f"{n} casillas comparadas; {pagan} de las {len(filas)} mostradas pagan el costo. Bruto negativo = se opera al revés. Es una pista de DESC, no una confirmación."); return 0


def cmd_sinapsis(forzar: bool) -> int:
    from edgelab.sinapsis import red as SI
    print(SI.texto(SI.actualizar(ROOT, forzar), ROOT)); return 0


def _salud_local(args):
    from edgelab.sdk import salud_datos as sd
    print("Guía compartida de sanitización en docs/SANIDAD_DATOS.md")
    if args.mercado and args.mercado not in sd.Q.FUTUROS_16:
        print("Mercado no contemplado por el control NT8.")
        return 2
    if args.revisar:
        if args.mercado:
            fila = sd.futuro(args.mercado)
            print(json.dumps(fila, ensure_ascii=False))
            return int(bool(fila["fallas"]))
        informe = sd.revisar()
    else:
        informe = json.loads(sd.RUTA.read_text(encoding="utf-8"))
        if args.mercado:
            informe["futuros"] = [f for f in informe["futuros"] if f["que"] == args.mercado]
            informe["series"] = []
        else:
            cmd_doctor_datos()
        print("Referencia histórica de Claude. Ver conteos corregidos de 6J y NKD en docs/research/petroleo_45/SALUD45.csv.")
    print(sd.texto(informe))
    return int(any(f["fallas"] or "falta" in f for f in informe["futuros"] + informe["series"]))


def cmd_explorar(lote: str, todo: bool = False, compite: bool = True) -> int:
    from edgelab.sdk import competencia as CO, fichas as F
    d = ROOT / "docs" / "research" / lote
    if not (d / "FICHAS.json").exists(): print(f"falta {d.relative_to(ROOT).as_posix()}/FICHAS.json (formato: edgelab/sdk/fichas.py)"); return 1
    if compite and CO.toca(d):
        T = CO.correr(d, procesos=F.procesos_posibles()); print(CO.tabla(T) + "\n\nSe miden todas las sanas, como vinieron y retocadas (`_R`); lo propuesto quedó en PROPUESTAS.json. `--sin-competir` no toca nada.\n")
        if not T.pasa.any(): print("Ninguna vale la corrida: no se midió nada."); return 1
    r = F.explorar(d, dt.date.today().isoformat(), procesos=F.procesos_posibles(), tanteo=not todo); print((d / "TABLA.md").read_text(encoding="utf-8"))
    print(f"Operaciones guardadas: {r['operaciones_guardadas']} filas" if r["operaciones_guardadas"] else "Lote muy grande: operaciones sin guardar; correr aparte las fichas que interesen.")
    if (n := sum(t["sin_correr"] for t in r["tanteo"])): print(f"Tanteo: {n} variantes sin correr porque su primera ficha no cubre el costo en años pares (--todo las corre igual).")
    if r["ya_medidas"]: print("Ya medidas antes:", ", ".join(f"{k} ({v})" for k, v in r["ya_medidas"].items()))
    if not (d / "EXPLORACION.md").exists(): print(f"Falta la nota corta {d.name}/EXPLORACION.md: qué se miró, {r['variantes']} variantes, qué sigue.")
    print(); return cmd_sinapsis(False)          # la red absorbe lo recién medido y se reexamina sola


def cmd_confirmar(camp_id: str) -> int:
    from edgelab.sdk import fichas as F
    r = F.confirmar(ROOT / "docs" / "research" / camp_id, procesos=2); print("veredicto", r["veredicto"], "| nominadas", r["nominadas"], "| LORD", r["lord"])
    for b in ("DESC", "REP"):
        for k, x in r[b].items(): print(b, k, {c: x.get(c) for c in ("ops", "neto", "neto_adverso", "sharpe", "ic90", "p", "p_placebo", "lectura")})
    return 0


def cmd_potencia(t: float, meses: int, desde: str, hasta: str, alfa: float) -> int:
    from edgelab.research import lectura_dos_preguntas as L
    bl = L.meses_por_bloque(desde, hasta); print(f"meses por bloque {desde}..{hasta}: {bl}")
    for b in ("REP", "HOLDOUT", "REP+HOLDOUT"):
        n = sum(bl.get(x, 0) for x in b.split("+"))
        if not n: continue
        r = L.potencia_siguiente(t, meses, n, alfa)
        print(f"{b:12} {n:>3} meses: t esperado {r['t_esperado']:>5}  potencia {r['potencia']:.0%} (con la mitad del efecto {r['potencia_encogida']:.0%})  Sharpe mínimo detectable {r['mde']}")
    print(f"Sharpe DESC implícito {L.potencia_siguiente(t, meses, 12)['sharpe_desc']}. Potencia baja (< 50 %): un nulo no dice nada; antes de abrir, sumar meses o eventos con un pre-registro propio.")
    return 0


def cmd_nueva_campana(camp_id: str, familia: str, idea: str, n_pruebas: int = 1) -> int:
    carpeta = ROOT / "docs" / "research" / camp_id
    carpeta.mkdir(parents=True, exist_ok=True)
    prereg = carpeta / "PREREGISTRO.md"
    if prereg.exists():
        raise SystemExit(f"Ya existe {prereg}")

    col = detectar_colisiones(idea, familia=familia, root=ROOT)
    no_rep = ", ".join(x["id"] for x in col.get("colisiones_no_repetir", [])[:5]) or "ninguno directo"
    inv = ", ".join(col.get("nodos_invalidados", [])[:5]) or "ninguna"

    txt = plantilla_preregistro(
        titulo=f"{camp_id} (`{familia}`, `{n_pruebas}` pruebas)",
        fecha=dt.date.today().isoformat(),
        etapa="EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).",
        antecedentes=f"`memoria_activa`: NO_REPETIR=[{no_rep}]; nodos_invalidados=[{inv}].",
        potencia_previa="por completar con estimación `potencia_lapiz` antes de bloquear (`DESC+REP`, ≥ 60 ops).",
        justificacion_economica=idea,
        como_refutarse="si en DESC o REP rinde neto <= 0, se anula bajo costo adverso o no supera su placebo de momento.",
        pregunta_1=f"serie neta mensual en DESC y REP con BH (q = 0,10) sobre {n_pruebas} pruebas.",
        pregunta_2="exceso frente a placebo de momento (B = 400) y contribución marginal sobre la cartera vigente.",
        frecuencia="declarar ops/mes esperadas y reporte de R/mes antes de correr.",
        root=ROOT,
    )
    t_enc = "Encaje: por completar con `python -m edgelab encaje --cuenta … --ops-mes … --ops-rep …` (config/necesidades.json)"
    txt = txt.replace("\nFrecuencia:", "\n" + t_enc + "\nFrecuencia:", 1) if "\nFrecuencia:" in txt else txt + "\n" + t_enc + "\n"
    prereg.write_text(txt, encoding="utf-8")
    errs = verificar_preregistro(prereg, exigir_commit=False, root=ROOT)
    print(f"creado {prereg.relative_to(ROOT).as_posix()} (errs={errs})")
    return 1 if errs else 0


def cmd_bloquear(camp_id: str, familia: str, n_pruebas: int, shard: bool = False) -> int:
    rel = f"docs/research/{camp_id}/PREREGISTRO.md"
    dest = bloquear_campana(camp_id, familia, n_pruebas, rel, shard=shard, root=ROOT)
    print(f"bloqueado {camp_id} -> {dest}")
    return 0


def cmd_auditar(ruta: str) -> int:
    p = Path(ruta)
    if not p.is_absolute():
        p = ROOT / p
    if not p.exists():
        raise SystemExit(f"Archivo inexistente: {p}")
    if p.suffix == ".json":
        data: Any = json.loads(p.read_text(encoding="utf-8"))
        print(json.dumps(data, indent=2, ensure_ascii=False)[:1500])
        return 0
    df = pd.read_csv(p)
    col_r = "R" if "R" in df.columns else ("r_neto" if "r_neto" in df.columns else df.select_dtypes(include=[np.number]).columns[-1])
    col_m = "mes" if "mes" in df.columns else "entrada"
    df_ep = pd.DataFrame({"R": df[col_r].astype(float), "mes": (df[col_m].astype(int) // 100 if col_m == "entrada" else df[col_m]).astype(str)})
    ep = DG.episodios(df_ep, valor="R", mes="mes")
    s_m = df_ep.groupby("mes")["R"].sum()
    print(ep["linea"])
    print(json.dumps(estres_episodios_mensual(s_m), indent=2))
    return 0


def construir_parser() -> argparse.ArgumentParser:
    """Única definición de los comandos; `tools/mapa_recursos.py` la lee para que un comando nuevo aparezca solo en la documentación."""
    ap = argparse.ArgumentParser(prog="python -m edgelab", description="CLI transaccional unificado de EdgeLab.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_ini = sub.add_parser("inicio", help="Primer comando de la sesión: qué requiere atención, campañas sin cerrar y pistas vivas.")
    p_ini.add_argument("--dias", type=int, default=60)

    sub.add_parser("contexto", help="Lo que no se puede perder: en qué se está, lo último medido, decisiones de Nico y lecturas gastadas.")
    p_dat = sub.add_parser("datos", help="¿Tenemos este dato? Busca en los datasets (PC y Kaggle) y en los pedidos de todas las ramas."); p_dat.add_argument("palabras", nargs="*", help="sin palabras: la lista entera, con el lector de cada uno y su último control"); p_dat.add_argument("--revisar", action="store_true", help="revisa velas, reloj, cambio de contrato y huecos sin modificar la referencia")
    p_ano = sub.add_parser("anotar", help="Deja en el repo en qué se está, una decisión de Nico o una lectura gastada.")
    for o in ("--en-curso", "--sigue", "--mejora", "--decision", "--gastada"): p_ano.add_argument(o)

    p_bus = sub.add_parser("buscar", help="Una página para plantear bien una idea: lo más parecido ya medido, fichas, piezas, código y ramas abiertas.")
    p_bus.add_argument("idea")
    p_bus.add_argument("--familia")
    p_bus.add_argument("--largo", action="store_true", help="además, familias, documentos y ventanas gastadas (16 KB)")

    p_pue = sub.add_parser("puerta", help="Puerta previa a una corrida: estado, memoria, pre-registro y conteo.")
    p_pue.add_argument("camp_id")
    p_pue.add_argument("--modulo")

    p_cer = sub.add_parser("cerrar", help="Cierra una campaña desde LECTURA.json: RESULTADO.md, factor, MEDIDO/NO MEDIDO, índices, tests y commit.")
    p_cer.add_argument("camp_id")
    p_cer.add_argument("--commit", action="store_true")

    p_cta = sub.add_parser("cuenta", help="Evalúa una serie diaria (DESC/REP) en cuentas prop por saldo: config/propfirms/cuentas_saldo_fijo.json.")
    p_cta.add_argument("serie")
    p_cta.add_argument("--col", required=True, help="resultado neto diario, fracción del saldo a 1x")
    p_cta.add_argument("--minimo", help="mínimo del día con posiciones abiertas, misma unidad")
    p_cta.add_argument("--plan", action="append", help="repetible; sin esto, todos")
    p_cta.add_argument("--dias-anio", type=int, default=252)
    p_cta.add_argument("--costo-plano", type=float, default=0.0, help="costo a 1x de cerrar y reabrir al pasar de fase o cobrar")
    p_cta.add_argument("--bruto", help="columna antes de costos: agrega el caso de una señal que no vale nada")
    p_cta.add_argument("--estres-vivo", action="store_true", help="estrés de ejecución prop: noticias que atraviesan stops (2×/3×), slippage y DLL sugerido")
    p_cta.add_argument("--estres-propio", action="store_true", help="estrés de capital propio swing: gaps overnight, correlación/decaimiento y Cisne Negro")
    p_cta.add_argument("--capital", type=float, default=100_000.0, help="capital propio en USD para --estres-propio (default 100000)")
    p_cta.add_argument("--json", action="store_true")

    p_enc = sub.add_parser("encaje", help="Antes de diseñar: ¿la idea sirve para las cuentas de Nico? (config/necesidades.json)")
    p_enc.add_argument("--cuenta", required=True, help="intradia_prop, swing_prop, cripto_prop o capital_propio")
    origen = p_enc.add_mutually_exclusive_group(required=True)
    origen.add_argument("--ops-desc", type=Path, help="CSV o CSV.gz swing DESC con sesion, salida, mercado y completo")
    p_enc.add_argument("--filtro", action="append", default=[], help="selección de --ops-desc, por ejemplo regla=union (repetible)")
    origen.add_argument("--conteo-desc", type=int, help="cantidad de operaciones DESC en todo el período")
    p_enc.add_argument("--periodo-a5", nargs=2, metavar=("DESDE", "HASTA"), help="meses AAAA-MM inclusivos, incluso sin operaciones")
    origen.add_argument("--ops-mes", type=float, help="operaciones por mes esperadas (regla o canasta)")
    p_enc.add_argument("--ops-rep", type=float, help="operaciones esperadas en los meses REP")
    p_enc.add_argument("--potencia-rep", type=float, help="potencia de la lectura REP con el efecto esperado")
    p_enc.add_argument("--bruto-sd", type=float, help="bruto necesario de `movimiento` (desvíos)")

    p_ctx = sub.add_parser("contexto-ideas", help="Necesidades, lo ya muerto, lo vivo y el costo de hoy: para proponer o pegar en un deep research.")
    p_ctx.add_argument("--write", action="store_true", help="escribe docs/research/CONTEXTO_PARA_PROPONER.md")

    p_m1 = sub.add_parser("m1-a-parquet", help="Descarga por contrato de NT8 (m1_history) -> data/m1nt8/<SYM>_M1_nonadj_utc.parquet (líder, sin sellado).")
    p_m1.add_argument("simbolos", nargs="+"); p_m1.add_argument("--origen", default="E:/DatosNT8/m1_history")

    p_tri = sub.add_parser("triage", help="Propuesta de ideas externa (JSON): encaje + choques con NO_REPETIR por idea, antes de gastar pruebas.")
    p_tri.add_argument("propuesta"); p_tri.add_argument("--write", action="store_true", help="escribe TRIAGE_<propuesta>.md al lado")

    p_cs = sub.add_parser("confirmar-sintetico", help="Confirmar con n real acotado usando potencia y falsos del motor en sintético.")
    p_cs.add_argument("modo", choices=["requisito", "veredicto"])
    p_cs.add_argument("--prior", type=float, required=True, help="tasa base de ventajas reales en esta etapa")
    p_cs.add_argument("--fric", type=float, required=True, help="fricción en R por operación")
    p_cs.add_argument("--potencia", type=float, default=.25, help="requisito: potencia supuesta del motor")
    p_cs.add_argument("--sim", nargs="*", default=[], help="veredicto: JSON de recuperacion_dr2 (nulos y plantados)")
    p_cs.add_argument("--real", help="veredicto: npz con M y N (sesiones × columnas) del caso real")
    p_cs.add_argument("--alfa", type=float, default=.05)
    p_cs.add_argument("--t-mitad", type=float, default=0.)
    p_cs.add_argument("--reps", type=int, default=2000, help="repeticiones del placebo real")
    p_cs.add_argument("--compatible", action="store_true", help="el tramo real cae en la banda del banco DR")
    p_mov = sub.add_parser("movimiento", help="Cuánto se mueve un mercado o un par contra lo que cuesta; antes de pre-registrar una idea intradía.")
    p_mov.add_argument("mercados", nargs="+", help="GC, o SI:GC para la diferencia entre dos")
    p_mov.add_argument("--ventana", action="append", required=True, help="repetible, hora NY: 10:00-15:55")

    p_forja = sub.add_parser("forja", help="Fábrica automática de estrategias intradía contra su doble falso: vuelta, correr, estado o local (docs/FORJA.md).")
    p_forja.add_argument("orden", nargs="*", default=["estado"])
    p_mat = sub.add_parser("matriz", help="Matriz de conocimiento: bruto esperado contra costo por mercado, mecanismo y hora. Antes de proponer una idea de precio.")
    p_mat.add_argument("--mercado"); p_mat.add_argument("--mecanismo", help="RUPT, SIGUE o LARGO (se acepta el comienzo)"); p_mat.add_argument("--hora", help="entrada, HH:MM de Nueva York")
    p_mat.add_argument("--tope", type=int, default=12); p_mat.add_argument("--examen", action="store_true", help="comprueba si lo aprendido predice los años no vistos")
    p_mat.add_argument("--ideas", help="busca entre las ideas ya medidas por palabras (\"\" las lista todas); se combina con --mercado")
    p_mat.add_argument("--sugerir", help="qué factor probar en qué regla (texto de la regla o del factor; \"\" las lista todas); se combina con --mercado")
    p_conf = sub.add_parser("confirmar", help="Única lectura de REP de una campaña de fichas pre-registrada y contada: reserva LORD++, mide y decide.")
    p_conf.add_argument("camp_id")
    p_sin = sub.add_parser("sinapsis", help="Red que aprende sola de todas las operaciones intradía guardadas: se reexamina, muestra qué estados mueven a más estrategias y se apaga si reprueba.")
    p_sin.add_argument("--forzar", action="store_true", help="Recalcula aunque no haya corridas nuevas.")
    p_exp = sub.add_parser("explorar", help="Mide en DESC un lote de fichas (señal × ventana × salida) sin escribir código: docs/research/<lote>/FICHAS.json. Con tres ideas intradía o más, antes compiten.")
    p_exp.add_argument("--sin-competir", action="store_true", help="mide todas las ideas tal como vinieron")
    p_exp.add_argument("lote"); p_exp.add_argument("--todo", action="store_true", help="Sin tanteo: corre todas las variantes aunque la primera de su grupo no cubra el costo.")

    from edgelab import cli_piezas
    cli_piezas.registrar(sub)
    p_pot = sub.add_parser("potencia", help="Antes de abrir REP u HOLDOUT: t esperado y probabilidad de pasar con los meses que quedan.")
    p_pot.add_argument("--t", type=float, required=True, help="t medido en DESC")
    p_pot.add_argument("--meses", type=int, required=True, help="meses DESC con los que se midió")
    p_pot.add_argument("--desde", required=True, help="AAAA-MM del primer mes con datos")
    p_pot.add_argument("--hasta", default="2026-09", help="AAAA-MM del último mes antes de TERMINAL")
    p_pot.add_argument("--alfa", type=float, default=0.10)

    p_dat.add_argument("--mercado",type=str.upper,help="Limitar a un futuro del SDK")
    p_doc = sub.add_parser("doctor-datos", help="Audita datasets locales sin tocar sellados.")
    p_doc.add_argument("--json", action="store_true")

    p_nc = sub.add_parser("nueva-campana", help="Genera PREREGISTRO.md validado con antecedentes.")
    p_nc.add_argument("camp_id")
    p_nc.add_argument("--familia", required=True)
    p_nc.add_argument("--idea", required=True)
    p_nc.add_argument("--n-pruebas", type=int, default=1)

    p_blq = sub.add_parser("bloquear", help="Valida, commitea y registra pruebas (global o shard).")
    p_blq.add_argument("camp_id")
    p_blq.add_argument("--familia", required=True)
    p_blq.add_argument("--n-pruebas", type=int, default=1)
    p_blq.add_argument("--shard", action="store_true")

    p_aud = sub.add_parser("auditar", help="Diagnóstico forense de episodios y Sharpe sobre CSV/JSON.")
    p_aud.add_argument("ruta")

    p_col = sub.add_parser("colab-run", help="Ejecuta un script Python en Colab con cloud_kit y cierre seguro.")
    p_col.add_argument("job")
    p_col.add_argument("--session", default="edgelab-job")
    p_col.add_argument("--out")
    p_col.add_argument("--remote-out", default="/content/resultados.json")
    p_col.add_argument("--timeout", type=int, default=1200)
    p_col.add_argument("--high-mem", action="store_true")

    p_kcat = sub.add_parser("sync-kaggle-catalog", help="Sincroniza config/kaggle_catalog.json con datasets privados vivos de Kaggle.")
    p_kcat.add_argument("--write", action="store_true")
    p_kcat.add_argument("--simbolo", help="Consulta únicamente las fuentes autorizadas de este símbolo.")

    p_cd = sub.add_parser("cerrar-desc", help="Audita un RESULTADOS.json DESC: fugas A5, BH-FDR y meseta vecina.")
    p_cd.add_argument("carpeta")
    p_cd.add_argument("--top", type=int, default=10)
    p_cd.add_argument("--write-md", action="store_true")
    p_cd.add_argument("--json", action="store_true")

    p_rad = sub.add_parser("radar", help="Resume pistas vivas, familias saturadas y símbolos Kaggle sin explorar.")
    p_rad.add_argument("--cuenta", help="Prioriza por texto de cuenta/familia (p. ej. fx, prop, binarias, swing).")
    p_rad.add_argument("--top", type=int, default=8)
    p_rad.add_argument("--json", action="store_true")

    p_tfx = sub.add_parser("techo-fx", help="Guía previa de costo FX prop (swap asimétrico) y pBE de binarias.")
    p_tfx.add_argument("--simbolo", required=True)
    p_tfx.add_argument("--sesion", default="solape_ldn_ny")
    p_tfx.add_argument("--dias-hold", type=float, default=0.0)
    p_tfx.add_argument("--lado", type=int, default=1, choices=[1, -1])
    p_tfx.add_argument("--tie", default="refund", choices=["refund", "loss"])
    p_tfx.add_argument("--empate-pct", type=float, default=0.0)
    p_tfx.add_argument("--json", action="store_true")

    p_su = sub.add_parser("sueltos", help="Trabajo medido que no está en esta rama (otros worktrees, informes de agentes fuera del repo) y cómo traerlo.")
    p_su.add_argument("--absorber", nargs="+", metavar="ARCHIVO", help="Copia estos informes y lo que citan a docs/research/externo_<fuente>_<fecha>/ con su sha256.")
    p_su.add_argument("--fuente", default="antigravity"); p_su.add_argument("--fecha", help="AAAA-MM-DD (hoy por defecto)")
    p_su.add_argument("--gancho", action="store_true", help="Modo fin de turno (hook Stop).")
    p_rec = sub.add_parser("recursos", help="Mapa vivo de SDK, datasets, condiciones y ejecutores.")
    p_rec.add_argument("--json", action="store_true")

    p_idx = sub.add_parser(
        "indexar-investigacion",
        help="Construye, audita o consulta el índice FTS5 local docs/research/research_index.sqlite (sin sellados).",
    )
    p_idx.add_argument("--build", action="store_true", help="Reconstruye el índice FTS5 local.")
    p_idx.add_argument("--audit", action="store_true", help="Muestra auditoría de carpetas huérfanas, preregistros abiertos y factores.")
    p_idx.add_argument("--query", help="Consulta BM25 en el índice FTS5.")
    p_idx.add_argument("--limit", type=int, default=10, help="Máximo de resultados para --query.")
    p_idx.add_argument("--kind", help="Filtra --query por tipo (md, json, factor, trial, rama).")
    p_idx.add_argument("--json", action="store_true", help="Imprime salida en JSON.")

    return ap


def main(argv: list[str] | None = None) -> int:
    args = construir_parser().parse_args(argv)
    if args.cmd in {"inicio", "contexto", "buscar", "explorar", "datos", "donde", "exige"}:
        from tools.relevo import aviso
        if pendientes := aviso():
            print(pendientes, file=sys.stderr)
    from edgelab import cli_piezas
    if args.cmd in cli_piezas.COMANDOS:
        return cli_piezas.despachar(args)
    if args.cmd == "inicio":
        return cmd_inicio(args.dias)
    if args.cmd in ("contexto", "datos", "anotar"):
        from edgelab.research import contexto_agentes as CA
        if args.cmd == "anotar": CA.anotar(args.en_curso, args.sigue, args.mejora, args.decision, args.gastada); print("anotado en config/contexto_agentes.json"); return 0
        if args.cmd == "datos" and (args.mercado or args.revisar or not args.palabras): return _salud_local(args)
        print(CA.datos(args.palabras) if args.cmd == "datos" else CA.resumen()); return 0
    if args.cmd == "buscar":
        return cmd_buscar(args.idea, args.familia, args.largo)
    if args.cmd == "puerta":
        return _correr("tools/puerta_corrida.py", "--prereg", f"docs/research/{args.camp_id}/PREREGISTRO.md", "--exigir-contada",
                       *(["--modulo", args.modulo] if args.modulo else []))[0]
    if args.cmd == "cerrar":
        return cmd_cerrar(args.camp_id, commit=args.commit)
    if args.cmd == "cuenta":
        return cmd_cuenta(args.serie, args.col, args.minimo, args.plan, args.dias_anio, args.costo_plano, args.json, args.bruto,
                          estres_vivo=args.estres_vivo, estres_propio=args.estres_propio, capital=args.capital)
    if args.cmd == "sueltos":
        return cmd_sueltos(args.absorber, args.fuente, args.fecha, args.gancho)
    if args.cmd == "encaje":
        if args.filtro and not args.ops_desc:
            print("--filtro requiere --ops-desc")
            return 2
        if args.conteo_desc is not None or args.ops_desc or args.periodo_a5:
            if args.ops_mes is not None or not args.periodo_a5 or args.ops_rep is not None:
                print("Usar --conteo-desc o --ops-desc con --periodo-a5, sin --ops-rep")
                return 2
            import csv
            from edgelab.research.encaje import proyectar_a5, proyectar_operaciones
            try:
                if args.ops_desc:
                    datos = proyectar_operaciones(args.ops_desc, *args.periodo_a5, args.filtro)
                    print(f"Operaciones completas: {datos['completas']}. Fechas: {datos['fechas']} ({datos['fechas_mes']:.2f}/mes). "
                          f"{datos['incompletas']} incompletas excluidas del conteo. Máximo simultáneo con incompletas: {datos['simultaneas']}.")
                    print("El conteo de contratos no mide independencia ni rentabilidad.")
                else:
                    datos = proyectar_a5(args.conteo_desc, *args.periodo_a5)
            except (ValueError, OSError, EOFError, csv.Error) as error:
                print(error)
                return 2
            args.ops_mes, args.ops_rep = datos["ops_mes"], datos["ops_rep"]
            print(f"Calendario A5: {datos['meses_desc']} meses DESC, {datos['meses_rep']} meses REP. Proyección sin leer REP.")
        return cmd_encaje(args.cuenta, args.ops_mes, args.ops_rep, args.potencia_rep, args.bruto_sd)
    if args.cmd == "contexto-ideas":
        from edgelab.research import contexto_ideas as CI
        if args.write: print(f"escrito {CI.escribir().relative_to(ROOT).as_posix()}")
        else: print(CI.markdown())
        return 0
    if args.cmd == "m1-a-parquet":
        from edgelab.research import m1_history as M1
        for s in args.simbolos: print(json.dumps(M1.a_parquet(s, Path(args.origen)), ensure_ascii=False))
        return 0
    if args.cmd == "triage":
        from edgelab.research import triage_ideas as TR
        f = Path(args.propuesta); md = TR.markdown(f, TR.triage(f))
        if args.write: (f.parent / f"TRIAGE_{f.stem}.md").write_text(md, encoding="utf-8", newline="\n")
        print(md); return 0
    if args.cmd == "confirmar-sintetico":
        return cmd_confirmar_sintetico(args)
    if args.cmd == "forja":
        from edgelab.forja import mando
        return mando.cli(args.orden)
    if args.cmd == "matriz":
        return cmd_matriz(args.mercado, args.mecanismo, args.hora, args.tope, args.examen, args.ideas, args.sugerir)
    if args.cmd == "movimiento":
        return cmd_movimiento(args.mercados, args.ventana)
    if args.cmd == "confirmar":
        return cmd_confirmar(args.camp_id)
    if args.cmd == "sinapsis":
        return cmd_sinapsis(args.forzar)
    if args.cmd == "explorar":
        return cmd_explorar(args.lote, args.todo, not args.sin_competir)
    if args.cmd == "potencia":
        return cmd_potencia(args.t, args.meses, args.desde, args.hasta, args.alfa)
    if args.cmd == "doctor-datos":
        return cmd_doctor_datos(as_json=args.json)
    if args.cmd == "nueva-campana":
        return cmd_nueva_campana(args.camp_id, args.familia, args.idea, args.n_pruebas)
    if args.cmd == "bloquear":
        return cmd_bloquear(args.camp_id, args.familia, args.n_pruebas, shard=args.shard)
    if args.cmd == "auditar":
        return cmd_auditar(args.ruta)
    if args.cmd == "colab-run":
        cr_args = ["tools/colab_runner.py", args.job, "--session", args.session, "--remote-out", args.remote_out, "--timeout", str(args.timeout)]
        if args.out:
            cr_args += ["--out", args.out]
        if args.high_mem:
            cr_args.append("--high-mem")
        return _correr(*cr_args)[0]
    if args.cmd == "sync-kaggle-catalog":
        from edgelab.research import kaggle_catalog as KC
        if args.simbolo:
            print(json.dumps(KC.consultar_simbolo(args.simbolo, ROOT), indent=2, ensure_ascii=False))
            return 0
        cat = KC.sincronizar_catalogo(write=args.write, root=ROOT)
        print(f"Catálogo Kaggle: {cat['total_datasets_kaggle']} datasets vivos, {len(cat['simbolos'])} símbolos" + (f" -> {KC.CATALOG_PATH}" if args.write else ""))
        return 0
    if args.cmd == "cerrar-desc":
        from edgelab.research import cerrar_desc as CD
        rep = CD.analizar_carpeta_desc(args.carpeta, top=args.top, root=ROOT)
        md = CD.formatear_markdown(rep)
        if args.write_md:
            p_dir = Path(args.carpeta) if Path(args.carpeta).is_absolute() else (ROOT / "docs" / "research" / args.carpeta)
            (p_dir / "AUDITORIA_DESC_AUTO.md").write_text(md, encoding="utf-8", newline="\n")
        print(json.dumps(rep, indent=2, ensure_ascii=False) if args.json else md)
        return 1 if rep["alertas_fuga"] else 0
    if args.cmd == "radar":
        from edgelab.research import radar as RD
        rad = RD.construir_radar(cuenta=args.cuenta, top=args.top, root=ROOT)
        print(json.dumps(rad, indent=2, ensure_ascii=False) if args.json else RD.formatear_radar(rad))
        return 0
    if args.cmd == "techo-fx":
        from edgelab.research import techo_fx as TFX
        info = TFX.calcular_techo_fx(args.simbolo, sesion=args.sesion, dias_hold=args.dias_hold, lado=args.lado, tie=args.tie, empate_pct=args.empate_pct, root=ROOT)
        print(json.dumps(info, indent=2, ensure_ascii=False) if args.json else TFX.formatear_techo_fx(info))
        return 0
    if args.cmd == "indexar-investigacion":
        from edgelab.research import research_index as RI

        out_idx: dict[str, Any] = {}
        if args.build or (not args.audit and not args.query):
            out_idx["build"] = RI.construir_indice(ROOT)
        if args.audit:
            out_idx["audit"] = RI.auditar_memoria(ROOT)
        if args.query:
            out_idx["query"] = args.query
            out_idx["results"] = RI.buscar_indice(
                args.query,
                root=ROOT,
                limit=args.limit,
                kind=args.kind,
                auto_build=True,
            )
        if args.json:
            print(json.dumps(out_idx, indent=2, ensure_ascii=False))
        else:
            if "build" in out_idx:
                b = out_idx["build"]
                print(
                    f"Índice FTS5 construido: {b['doc_count']} docs ({b['by_kind']}) -> {b['db_path']} | "
                    f"huérfanas={b['orphan_dirs_count']}, preregistros_abiertos={b['open_preregs_count']}"
                )
            if "audit" in out_idx:
                au = out_idx["audit"]
                print(
                    f"Auditoría memoria: subdirs={au['total_subdirs']}, "
                    f"preregistros_abiertos={au['open_preregs_count']}, "
                    f"carpetas_huerfanas={au['orphan_dirs_count']}, "
                    f"factores_activos={au['factores_por_estado']}"
                )
            if "results" in out_idx:
                print(f"Resultados para «{args.query}» ({len(out_idx['results'])}):")
                for r in out_idx["results"]:
                    print(f"  [{r['kind']}] {r['path']} ({r['family']} | {r['status'] or '-'}) — {r['title'][:90]}")
        return 0
    if args.cmd == "recursos":
        import edgelab.sdk as sdk_pkg
        from edgelab.research import catalogo_condiciones as CC
        datos = {
            "sdk": list(sdk_pkg.__all__),
            "datasets": inventario_datos(),
            "condiciones_base": len(CC.CONDICIONES),
            "condiciones_perfil_rvol": list(CC.CONDICIONES_PERFIL_RVOL),
            "directorio_md": "docs/RECURSOS_EDGELAB.md",
        }
        if args.json:
            print(json.dumps(datos, indent=2, ensure_ascii=False))
        else:
            print("SDK: edgelab.sdk.{" + ",".join(datos["sdk"]) + "}")
            print(f"Datasets declarados: {len(datos['datasets'])} | Condiciones: {datos['condiciones_base']} + {len(datos['condiciones_perfil_rvol'])} perfil/RVOL")
            print("Directorio completo: docs/RECURSOS_EDGELAB.md | Quickstart: docs/SDK_QUICKSTART.md")
        return 0
    return 2
