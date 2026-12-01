#!/usr/bin/env python3
"""Generador de estrategias con punto de partida válido (edgelab/research/generador_viable.py).

  python tools/generador_viable.py generar <plantillas.json> <INST,INST,...> <NOMBRE> [presupuesto=40] [carpeta M1NT8]
      → docs/research/gen_<nombre>/: VIABILIDAD.csv (todas las reglas, con cada compuerta y su motivo), VIABILIDAD.md, REGLAS.json
        (las elegidas), CAMPANA_<INST>.json, PREREGISTRO_BORRADOR.md; y edgelab/research/gen/<nombre>_<inst>.py (módulo `tablas`,
        listo para `tools/tablas.py preflight|lanzar ... M1NT8:<INST>:DESDE:HASTA` en Kaggle).
  python tools/generador_viable.py compuertas      # imprime las compuertas y sus umbrales

Después (cadena estándar): completar el borrador → commit → `registro_global.py preregistrado` (cuenta TODAS las generadas, también las
descartadas) → `tablas.py lanzar` en Kaggle (M1NT8) y `a5_campana.py calibrar_m1/lanzar_ticks/calibracion` → DESC → REP con potencia.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
from edgelab.research import generador_viable as G  # noqa: E402

DESDE, HASTA = 20080102, 20250731
MODULO = '''"""Generado por tools/generador_viable.py ({nombre}, {inst}). No editar: regenerar. Reglas elegidas y compuertas en
docs/research/gen_{nombre}/VIABILIDAD.md."""
from edgelab.research.generador_viable import eventos_de, EJECUCIONES  # noqa: F401

NOMBRE = "{slug}"
REGLAS = {reglas}
DEFINICIONES = [r["id"] for r in REGLAS if not r.get("control")]
CONTROL = {control}


def eventos(ctx):
    return eventos_de(REGLAS, ctx)
'''


def _py(x) -> str:
    """Literal de Python (no JSON: true/false/null no existen en Python)."""
    import pprint
    return pprint.pformat(x, width=140, sort_dicts=False)


def generar(plantillas, insts, nombre, presupuesto=40, carpeta="E:/EdgeLab-fundedsync/data/m1nt8", modo="agrupado"):
    import pandas as pd
    from externas_estructurales_a5 import cargar_ctx_m1nt8_rapido
    P = json.loads(Path(plantillas).read_text(encoding="utf-8")); insts = insts.split(","); presupuesto = int(presupuesto)
    reglas = G.expandir(P, insts)
    out = ROOT / f"docs/research/gen_{nombre.lower()}"; out.mkdir(parents=True, exist_ok=True)
    partes, dias, rets = [], {}, {}
    for inst in insts:
        rs = [r for r in reglas if r["inst"] == inst]
        if not rs: continue
        ctx = cargar_ctx_m1nt8_rapido(inst, DESDE, HASTA, Path(carpeta)); rets[inst] = G.retornos_diarios(ctx)
        V = G.viabilidad(rs, ctx, inst, familia=f"GEN_{nombre.upper()}")
        V["control"] = V.id.map({r["id"]: bool(r.get("control") or r["mecanismo"].startswith("control")) for r in rs})
        dias.update(V.attrs["dias"]); partes.append(V); print(inst, len(rs), "reglas;", int(V.viable.sum()), "viables", flush=True)
    V = pd.concat(partes, ignore_index=True); V.attrs["dias"] = dias
    V.loc[V.control, "viable"] = False
    if modo in ("agrupado", "exploratorio"):
        return _agrupado(V, rets, reglas, insts, nombre, plantillas, presupuesto, out, exploratorio=(modo == "exploratorio"))
    S = G.seleccionar(V, presupuesto=presupuesto)
    S.loc[S.control, "motivo"] = "control de exposición (no se nomina)"
    S.drop(columns=[]).to_csv(out / "VIABILIDAD.csv", index=False)
    elegidas = S[S.elegida].id.tolist()
    por_id = {r["id"]: r for r in reglas}
    (out / "REGLAS.json").write_text(json.dumps([por_id[i] for i in elegidas], indent=1, ensure_ascii=False), encoding="utf-8")
    gen = ROOT / "edgelab/research/gen"; gen.mkdir(exist_ok=True); (gen / "__init__.py").touch()
    for inst in insts:
        el = [por_id[i] for i in elegidas if por_id[i]["inst"] == inst]
        if not el: continue
        ctrl_ids = {r["mecanismo"]: r["id"] for r in reglas if r["inst"] == inst and (r.get("control") or r["mecanismo"].startswith("control"))}
        control = {}
        ctrl_por_plantilla = {r["id"].split("_" + inst)[0]: r["id"] for r in reglas if r["inst"] == inst and r.get("control")}
        for r in el:                                                        # una regla de lado fijo se compara con su control del instrumento
            c = ctrl_por_plantilla.get(r.get("control_de", ""))
            if c is None and r["lado"] in (1, -1) and "control_noche" in ctrl_ids and r.get("entrada") == "apertura": c = ctrl_ids["control_noche"]
            if c: control[r["id"]] = c
        todas = el + [por_id[c] for c in sorted(set(control.values()))]
        for r in todas:
            if r["id"] in control.values(): r["control"] = True
        mod = f"{nombre.lower()}_{inst.lower()}"
        (gen / f"{mod}.py").write_text(MODULO.format(nombre=nombre, inst=inst, slug=f"GEN-{nombre.upper()}-{inst}"[:30],
                                                     reglas=_py(todas), control=_py(control)), encoding="utf-8")
        camp = dict(modulo=f"edgelab.research.gen.{mod}", familia=f"GEN_{nombre.upper()}", preregistro=str((out / "PREREGISTRO.md").relative_to(ROOT)).replace("\\", "/"),
                    instrumentos=[inst], ventana=[DESDE, HASTA], calibracion=[[20250805, 20260331]], definiciones=[r["id"] for r in el],
                    ejecuciones=["P_obj_stop_fin"], control=control)
        (out / f"CAMPANA_{inst}.json").write_text(json.dumps(camp, indent=1, ensure_ascii=False), encoding="utf-8")
    _md(S, out, nombre, plantillas, len(reglas))
    _borrador(S, out, nombre, plantillas, reglas, por_id)
    print(f"{len(reglas)} reglas generadas; {int(S.viable.sum())} viables; {len(elegidas)} elegidas (presupuesto {presupuesto}) → {out}")


def _agrupado(V, rets, reglas, insts, nombre, plantillas, presupuesto, out, tope_mecanismo=2, exploratorio=False):
    """Modo agrupado: una prueba por mecanismo (plantilla + celda) en TODOS los instrumentos pedidos; un solo módulo instrumento-agnóstico
    y una sola campaña A5 multi-instrumento (como EXTERNAS-ESCALA)."""
    V.to_csv(out / "VIABILIDAD_POR_INSTRUMENTO.csv", index=False)
    A = G.agrupar(V, rets)
    A["completo"] = A.instrumentos.str.split(",").map(set) == set(insts)
    A["elegida"] = False; A["motivo"] = ""
    A.loc[~A.completo, "motivo"] = "no cubre todos los instrumentos de la campaña"
    A.loc[A.control, "motivo"] = "control de exposición (no se nomina)"
    A.loc[A.completo & ~A.control & ~A.G1_G2_G3_todos, "motivo"] = "falla G1/G2/G3 en algún instrumento"
    A.loc[A.completo & ~A.control & A.G1_G2_G3_todos & ~A.G4_agrupado, "motivo"] = "falla G4 agrupado (potencia)"
    cm = {}; n = 0
    # exploratorio (EF3 DESC, 2026-12-01): con compuertas honestas ningún mecanismo es confirmable solo (G4); se exploran en DESC los que
    # cubren costo y N en todos los instrumentos (G1–G3), con la confirmación declarada a nivel CANASTA y su REP SIN_POTENCIA_PREVIA
    elig = (A.G1_G2_G3_todos & ~A.control) if exploratorio else A.viable
    for i in A[elig & A.completo].sort_values("mde_R").index:
        mec = A.at[i, "mecanismo"]
        if n >= presupuesto: A.at[i, "motivo"] = "presupuesto"; continue
        if cm.get(mec, 0) >= tope_mecanismo: A.at[i, "motivo"] = "tope de mecanismo"; continue
        A.at[i, "elegida"] = True; cm[mec] = cm.get(mec, 0) + 1; n += 1
    A.to_csv(out / "VIABILIDAD.csv", index=False)
    base = {r["id"].replace(f"_{r['inst']}", "", 1): r for r in reglas if r["inst"] == insts[0]}
    el = [dict(base[g], id=g) for g in A[A.elegida].grupo]
    ctrl = {}
    for r in el:
        c = r.get("control_de")
        if c and c in base: ctrl[r["id"]] = c
    todas = el + [dict(base[c], id=c, control=True) for c in sorted(set(ctrl.values()))]
    for r in todas: r.pop("inst", None)
    (out / "REGLAS.json").write_text(json.dumps(todas, indent=1, ensure_ascii=False), encoding="utf-8")
    gen = ROOT / "edgelab/research/gen"; gen.mkdir(exist_ok=True); (gen / "__init__.py").touch()
    mod = nombre.lower()
    if el:
        (gen / f"{mod}.py").write_text(MODULO.format(nombre=nombre, inst=",".join(insts), slug=f"GEN-{nombre.upper()}"[:30], reglas=_py(todas), control=_py(ctrl)), encoding="utf-8")
        camp = dict(modulo=f"edgelab.research.gen.{mod}", familia=f"GEN_{nombre.upper()}", preregistro=str((out / "PREREGISTRO.md").relative_to(ROOT)).replace("\\", "/"),
                    instrumentos=insts, ventana=[DESDE, HASTA], calibracion=[[20250805, 20260331]], definiciones=[r["id"] for r in el],
                    ejecuciones=["P_obj_stop_fin_t"], control=ctrl)
        (out / "CAMPANA.json").write_text(json.dumps(camp, indent=1, ensure_ascii=False), encoding="utf-8")
    cols = ["grupo", "mecanismo", "n_lectura", "m_por_dia", "rho", "n_efectivo", "edge_requerido_max", "mde_R", "ventaja_creible_R", "prop_todos", "elegida", "motivo"]
    lin = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(str(r[c]) for c in cols) + " |" for _, r in A.sort_values(["elegida", "mde_R"], ascending=[False, True]).iterrows()]
    u = G.UMBRALES
    (out / "VIABILIDAD.md").write_text(chr(10).join([f"# Generador viable (modo agrupado): {nombre}", "",
        f"Estado: GENERADO (tools/generador_viable.py). Plantillas: `{plantillas}`. Instrumentos: {', '.join(insts)}.", "",
        f"- **Reglas por instrumento:** {len(reglas)} (detalle en VIABILIDAD_POR_INSTRUMENTO.csv); **mecanismos-celda:** {len(A)}; **elegidos:** {int(A.elegida.sum())}.",
        f"- **Compuertas:**",
        f"  - G1 fricción/riesgo, G2 ventaja requerida ≤ {u['edge_max_creible']} y G3 N, en TODOS los instrumentos;",
        f"  - G4 agrupado: MDE de la lectura REP+HOLDOUT con el N efectivo (correlación de mercado entre instrumentos) ≤ la ventaja creíble.",
        f"- **Modo:** {'EXPLORATORIO (EF3 DESC): se eligen las que pasan G1–G3; G4 es información; REP individual SIN_POTENCIA_PREVIA; la confirmación es de canasta' if exploratorio else 'confirmatorio (G1–G4)'}.", ""] + lin) + chr(10), encoding="utf-8")
    print(f"{len(reglas)} reglas; {len(A)} mecanismos-celda; {int(A.viable.sum())} viables; {int(A.elegida.sum())} elegidos → {out}")
    return A


def _md(S, out, nombre, plantillas, n_total):
    cols = ["id", "inst", "n_desc", "por_anio", "n_rep_esp", "n_hold_esp", "friccion_R", "friccion_R_micro", "edge_requerido", "mde_R",
            "prop_intradia", "riesgo_usd_micro", "elegida", "motivo"]
    lin = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in S.sort_values(["elegida", "mde_R"], ascending=[False, True]).iterrows():
        lin.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    u = G.UMBRALES
    txt = [f"# Generador viable: {nombre} — compuertas por regla (sin retornos con signo)", "",
           "Estado: GENERADO (tools/generador_viable.py). Plantillas: `" + str(plantillas) + "`.", "",
           f"- **Reglas generadas:** {n_total} (todas se cuentan como pruebas en el pre-registro).",
           f"- **Viables:** {int(S.viable.sum())}. **Elegidas:** {int(S.elegida.sum())}.",
           f"- **Aptas para prop firm** (planas antes de las 16:45 NY y riesgo de 1 micro ≤ {u['prop_riesgo_frac']:.0%} del DLL): {int((S.elegida & S.G5).sum())} de las elegidas.",
           f"- **Umbrales:**",
           f"  - fricción/riesgo ≤ {u['friccion_R']} R (micro ≤ {u['friccion_R'] * 1.5});",
           f"  - ventaja requerida (fricción / media |movimiento de la tenencia|) ≤ {u['edge_max_creible']};",
           f"  - n ≥ {u['n_min']} en DESC y esperado en REP y en HOLDOUT;",
           f"  - MDE de la lectura REP+HOLDOUT ≤ {u['edge_max_creible']} × media |R| (la ventaja creíble), al nivel LORD++ (potencia {u['potencia']});",
           f"  - duplicada si comparte más del {u['jaccard_max']:.0%} de (sesión, lado) con una elegida.", ""] + lin
    (out / "VIABILIDAD.md").write_text("\n".join(txt) + "\n", encoding="utf-8")


def _borrador(S, out, nombre, plantillas, reglas, por_id):
    """Pre-registro BORRADOR con las líneas obligatorias que `preflight.validar_preregistro` exige, completadas con lo que el generador sabe.
    Lo que no puede saber (antecedentes leídos, decisión) queda marcado «COMPLETAR» y la validación no lo deja contar hasta completarlo."""
    el = S[S.elegida]
    mecs = sorted(el.mecanismo.unique())
    pot = ", ".join(f"{r.id} n_lectura≈{int(r.n_rep_esp + r.n_hold_esp)} MDE {r.mde_R}" for _, r in el.iterrows())
    filas = []
    for _, r in el.iterrows():
        g = por_id[r.id]
        filas.append(f"| {r.id} | {g['mecanismo']} | {g.get('justificacion', '')} | {g.get('refutacion', '')} | {'sí' if r.G5 else 'no'} |")
    txt = f"""# GEN-{nombre.upper()}: {len(el)} reglas elegidas por el generador viable (pre-registro BORRADOR)

Estado: BORRADOR — generado por `tools/generador_viable.py`; completar las líneas «COMPLETAR», commitear y recién ahí contar.
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `GEN_{nombre.upper()}`. **Plantillas:** `{plantillas}`. **Etapas:** EF2 (compuertas sin signo, hechas) → EF3 DESC → EF4 REP.
- **Pruebas:** {len(reglas)} generadas (todas cuentan; también las descartadas por las compuertas).
- **Corrida:** Kaggle `tools/tablas.py lanzar edgelab.research.gen.{nombre.lower()}_<inst> M1NT8:<INST>:20080102:20250731`.
- **Calibración:** `a5_campana.py calibrar_m1 / lanzar_ticks / calibracion` con `CAMPANA_<INST>.json`.

Antecedentes: COMPLETAR con `python tools/antecedentes.py "{' '.join(mecs)}" --familia GEN_{nombre.upper()}`. El generador ya rechazó los
mecanismos de `config/generador/no_repetir.json` (NO_REPETIR y contaminados).

Cambio respecto a falla previa:
- Ninguna regla llega a medirse si podía morir por costo, N o potencia. Las compuertas G1–G7 (VIABILIDAD.md) corren sin retornos con signo.
- Salida por hora en el motor (sin desfase por minutos faltantes).
- Decisiones causales: primera M1 de una ventana de 5 min.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8. Aplican:
- K27/K29/K42/K49: potencia; G3/G4 la exigen antes;
- K30: calibración;
- K33: spreads estimados;
- K48: CBOE del cierre previo y ATR de sesiones cerradas;
- K58: zona horaria real por reloj.

Potencia previa: MDE de la lectura REP+HOLDOUT al nivel LORD++ con el desvío del R sin signo: {pot}.

Diagnóstico de mecanismo:
- Reglas fijas de {len(mecs)} mecanismos: {', '.join(mecs)}.
- Los pares cont/rev del mismo evento son los DOS canales de una población, no dos hallazgos.
- Se publican episodios por mes.

## Reglas elegidas (justificación económica | cómo podría refutarse)
| Regla | Mecanismo | Justificación económica | Cómo podría refutarse | Apta prop |
|---|---|---|---|---|
""" + chr(10).join(filas) + """

## Decisión
- **DESC:** BH q 0,10 sobre el R bruto; nominación con `a5.nominar` (calibra, R bruto > 0, ≥ 60 % de años positivos). Se publica también
  el neto con mini y con micro, y el contraste contra su control cuando la regla tiene lado fijo.
- **REP:** sólo las nominadas con potencia ≥ 0,80 en días (K49).
- **Prop firms:** las aptas (G5) se simulan después con `strategy_viability`/`mandate` contra el catálogo `config/propfirms`. Sólo las
  confirmadas, o marcadas SIN CONFIRMAR.

COMPLETAR: decisión de lanzar, y cualquier antecedente que cambie el diseño.
"""
    (out / "PREREGISTRO_BORRADOR.md").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "compuertas": print(G.__doc__); print(json.dumps(G.UMBRALES, indent=1))
    else:
        kw = {}
        if "--individual" in a: a.remove("--individual"); kw["modo"] = "individual"
        if "--exploratorio" in a: a.remove("--exploratorio"); kw["modo"] = "exploratorio"
        generar(*a[1:], **kw)
