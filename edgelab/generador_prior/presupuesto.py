"""Asignador de presupuesto de pruebas (generador ronda 2, 2026-12-11).

Antes de gastar una prueba (y la REP de A5) pregunta tres cosas por candidata y las ordena:

  π  tasa base de la fuente: tipo de hipótesis (económica / mixta / regla técnica / otra) de
     `tools/tasa_base_v2.py`, o la tasa propia del origen cuando existe (transferencia misma clase 5/12,
     otra clase 0/6, PR 205). Se suaviza con Beta(1, 1) y se multiplica por un deflactor declarado,
     porque «seguir viva» no es «ventaja real» (0 promovidos): la tasa observada es una cota alta de π.
  β  potencia a un efecto útil, medida con el banco plantado (PR 210) o el mapa de potencia de este
     trabajo (`MAPA_POTENCIA.json`), nunca con los datos de la propia candidata.
  α  falso por familia del protocolo (banco: 0,01 cadena estándar; 0,05 t unilateral).

  κ  costo por evento contra bruto esperado por evento, los dos en desvíos del retorno del horizonte de tenencia:
     el bruto sale del paper o de una medición previa declarada, el costo de `edgelab/costos.py`.
     Si la candidata declara además `bruto_calibracion` (el bruto de la señal tal como la construye NUESTRO dato, medido en meses
     de calibración que el pre-registro saca de la muestra de prueba y cuenta dentro de sus k pruebas), la puerta usa el menor de
     los dos: la calibración sólo puede endurecer la puerta, nunca dejar pasar lo que el paper no deja. CARRY_FUTUROS (2026-12-12)
     pasó la puerta con el bruto del paper (≈ 0,35) y midió 0,05 contra 0,04 de costo: el salto del empalme medía mal el carry.

Con eso calcula el FDR de una confirmación, α(1−π) / (α(1−π) + βπ), y el valor por unidad de costo,
π·β·pago / costo. Decide, ANTES de mirar resultados (sólo el costo descarta; la potencia y el prior clasifican):

  COSTO_ALTO   el bruto esperado por evento no llega a MULT_COSTO veces el costo ida y vuelta: no se gasta la prueba;
               alargar la tenencia o buscar ejecución más barata antes (VOLUMEN_REVERSION 2026-12-11: en ZN y ZB el bruto
               fue 0,05 a 0,08 desvíos contra 0,12 a 0,13 de costo, y la prueba se gastó para aprender eso).
  VALOR_ESPERADO  β < 0,5: no se descarta, se clasifica. Una confirmación no puede ganarla, así que no se gasta
               como prueba de confirmación: su ruta es la cartera de ventajas débiles, que la juzga por valor esperado
               neto después de costos (Nico, 2026-12-12: «La mayoría no tendrá potencia y eso lo sabemos. Se puede ser
               rentable igual.»; enmienda MDE-A1). Sumar muestra (canasta de la misma clase, más historia DESC, más
               frecuencia) la pasa a CORRER. Hasta el 2026-12-12 esta categoría se llamaba SUBIR_N y frenaba.
  BAJA_PRIOR   con β suficiente, una confirmación seguiría siendo más probablemente falsa que real
               (FDR > 0,5): la fuente no alcanza; buscar hipótesis con mecanismo económico.
  CORRER       el resto, en orden de valor por costo, hasta agotar el presupuesto declarado.

No lee datos de mercado ni resultados: sólo metadatos declarados. Cada candidata que se corre cuenta en el
registro global como siempre (k pruebas).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

# Tasa «sigue en seguimiento» por tipo (TASA_BASE_V2.md, FACTORES.jsonl, 2026-12-11): (éxitos, n)
TASA_TIPO = {"economico": (21, 53), "mixto": (12, 30), "regla": (15, 98), "otro": (21, 102)}
# Tasas propias de un origen, que reemplazan la del tipo cuando existen: (éxitos, n)
TASA_ORIGEN = {
    "transferencia_misma_clase": (5, 12),   # PR 205
    "transferencia_otra_clase": (0, 6),     # PR 205
    "plantilla_terceros": (24, 100),        # tasa_base_fuentes v1, categorías que no dependen de la regex de Nico
}
DEFLACTOR = 0.25          # P(real | sigue en seguimiento): declarado, sin evidencia directa (0 promovidos)
BETA_MIN = 0.5
FDR_MAX = 0.5
MULT_COSTO = 2.0          # bruto esperado por evento ≥ 2 × costo ida y vuelta (declarado; los efectos se achican fuera de la muestra)


def potencia_a_alfa(beta: float, alfa: float, alfa_medida: float = 0.05) -> float:
    """Traslada una potencia medida a `alfa_medida` (unilateral) al nivel con que se confirmará de verdad, por aproximación
    normal: β(α) = Φ(δ − z₁₋α), δ = z₁₋α₀ + Φ⁻¹(β₀). El mapa y el banco miden a 0,05; una apertura gasta el nivel LORD++
    de su familia (0,004–0,011 en las aperturas de 2026), así que la potencia real es menor."""
    from statistics import NormalDist   # sin scipy: no está en el entorno declarado (tests/test_dependencias_lock.py)
    N = NormalDist()
    b = min(max(beta, 1e-6), 1 - 1e-6)
    d = N.inv_cdf(1 - alfa_medida) + N.inv_cdf(b)
    return float(N.cdf(d - N.inv_cdf(1 - alfa)))


def costo_evento_desvios(instrumento: str, precio: float, vol_retorno: float, escenario: str = "base") -> float:
    """Costo ida y vuelta de `edgelab/costos.py` expresado en desvíos del retorno del horizonte (vol_retorno, fracción del precio)."""
    from edgelab import costos
    return float(costos.friccion_rt_puntos(instrumento, escenario) / precio / vol_retorno)


def tasa_suavizada(exitos: int, n: int) -> float:
    return (exitos + 1) / (n + 2)


@dataclass
class Candidata:
    id: str
    tipo: str                       # economico | mixto | regla | otro
    potencia: float                 # β al efecto útil, medida antes (banco o mapa)
    origen: str = ""
    alfa: float = 0.05              # falso por familia del protocolo
    costo: float = 1.0              # unidades de cómputo y trabajo
    pago: float = 1.0               # valor relativo si es real (capacidad, frecuencia)
    k_pruebas: int = 1
    bruto_evento: float | None = None   # bruto esperado por evento, en desvíos del horizonte (fuente declarada en `nota`)
    bruto_calibracion: float | None = None  # bruto con nuestro dato en meses de calibración excluidos de la prueba (sólo endurece)
    costo_evento: float | None = None   # costo ida y vuelta por evento, en las mismas unidades (costo_evento_desvios)
    nota: str = ""
    calc: dict = field(default_factory=dict)


def prior(c: Candidata, deflactor: float | None = None) -> float:
    deflactor = DEFLACTOR if deflactor is None else deflactor
    s, n = TASA_ORIGEN.get(c.origen) or TASA_TIPO.get(c.tipo, TASA_TIPO["otro"])
    return tasa_suavizada(s, n) * deflactor


def fdr_confirmacion(alfa: float, beta: float, pi: float) -> float:
    a = alfa * (1 - pi)
    b = beta * pi
    return a / (a + b) if a + b > 0 else 1.0


def evaluar(c: Candidata, deflactor: float | None = None) -> Candidata:
    pi = prior(c, deflactor)
    fdr = fdr_confirmacion(c.alfa, c.potencia, pi)
    bruto = bruto_puerta(c)
    if bruto is not None and c.costo_evento is not None and bruto < MULT_COSTO * c.costo_evento:
        dec = "COSTO_ALTO"
    elif c.potencia < BETA_MIN:
        dec = "VALOR_ESPERADO"
    elif fdr > FDR_MAX:
        dec = "BAJA_PRIOR"
    else:
        dec = "CORRER"
    c.calc = dict(pi=round(pi, 4), fdr=round(fdr, 3), valor=round(pi * c.potencia * c.pago / max(c.costo, 1e-9), 5), decision=dec, bruto_puerta=bruto)
    return c


def bruto_puerta(c: Candidata) -> float | None:
    """Bruto que usa la puerta COSTO_ALTO: el menor entre el declarado (paper achicado) y el de calibración con nuestro dato."""
    vals = [b for b in (c.bruto_evento, c.bruto_calibracion) if b is not None]
    return min(vals) if vals else None


def ordenar(cands: list[Candidata], presupuesto_k: int | None = None, deflactor: float | None = None) -> list[Candidata]:
    """Evalúa y ordena: primero CORRER por valor; marca FUERA_DE_PRESUPUESTO lo que no entra en k pruebas."""
    for c in cands:
        evaluar(c, deflactor)
    orden = {"CORRER": 0, "VALOR_ESPERADO": 1, "BAJA_PRIOR": 2, "COSTO_ALTO": 3}
    cands = sorted(cands, key=lambda c: (orden[c.calc["decision"]], -c.calc["valor"]))
    usado = 0
    for c in cands:
        if c.calc["decision"] != "CORRER":
            continue
        if presupuesto_k is not None and usado + c.k_pruebas > presupuesto_k:
            c.calc["decision"] = "FUERA_DE_PRESUPUESTO"
        else:
            usado += c.k_pruebas
    return cands


def potencia_mapa(mapa: dict | str | Path, escenario: str, eventos_por_mes: float, efecto_desvios: float) -> float | None:
    """Busca la potencia medida en MAPA_POTENCIA.json (escenario, frecuencia y efecto exactos)."""
    if not isinstance(mapa, dict):
        mapa = json.loads(Path(mapa).read_text(encoding="utf-8"))
    for f in mapa.get("potencia", []):
        if f["escenario"] == escenario and abs(f["eventos_por_mes"] - eventos_por_mes) < 1e-9 and abs(f["efecto_desvios"] - efecto_desvios) < 1e-9:
            return float(f["potencia"])
    return None


def potencia_lapiz(n_desc: int, n_rep: int, efecto_fuente: float, sd: float, competidoras: int, publicado: bool | None = None,
                   ses_rep: int | None = None, mde_max: float | None = 0.1) -> tuple[float, dict]:
    """β de UNA candidata con lo que declara antes de correr (triage, 2026-12-12): el efecto de la fuente achicado (publicado −58 %,
    propio −26 %; `publicado=None` no achica, para un efecto que ya viene achicado) y la potencia de la cadena en dos etapas
    (`triage.potencia_previa`, medida contra el banco plantado: AUC 0,94 dentro de cada efecto, pendiente 0,98). Reemplaza la potencia
    promedio de la familia cuando la candidata declara n en DESC y REP y el desvío por evento. Devuelve (β, detalle para `nota`)."""
    from edgelab.generador_prior.triage import efecto_esperado, potencia_previa
    ef = efecto_fuente if publicado is None else efecto_esperado(efecto_fuente, publicado)
    k = potencia_previa(n_desc, n_rep, ef, sd, competidoras, ses_rep, mde_max)
    k["efecto_usado"] = ef
    return k["potencia"], k


def bruto_esperado(bruto_fuente: float, publicado: bool) -> float:
    """El bruto por evento que va a `Candidata.bruto_evento` para la puerta COSTO_ALTO, achicado como el efecto (McLean-Pontiff 2016)."""
    from edgelab.generador_prior.triage import efecto_esperado
    return efecto_esperado(bruto_fuente, publicado)


def tabla(cands: list[Candidata]) -> str:
    L = ["| candidata | tipo | origen | β | π | FDR | valor | decisión |", "|---|---|---|---|---|---|---|---|"]
    for c in cands:
        k = c.calc
        L.append(f"| {c.id} | {c.tipo} | {c.origen or '—'} | {c.potencia:.2f} | {k['pi']:.3f} | {k['fdr']:.2f} | {k['valor']:.4f} | {k['decision']} |")
    return "\n".join(L)
