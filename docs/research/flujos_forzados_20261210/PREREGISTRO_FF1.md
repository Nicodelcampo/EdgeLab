# FF1 — rebalanceo de ETF apalancados al cierre (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO. 4 pruebas. Familia nueva `FLUJOS_FORZADOS` (registrada en `ESPACIO_HIPOTESIS.md`). Etapa EF2: DESC nomina (BH q 0,10
sobre 4), REP confirma. HOLDOUT A5 y TERMINAL no se tocan. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `tools/ff1_cierre_letf.py`.

Antecedentes: «cierre último media hora rebalanceo ETF apalancado momentum intradía» — sin factor previo en EdgeLab sobre esta ventana
condicionada al retorno del día (FACTORES.jsonl, 2026-12-11).
Cambio respecto a falla previa: hipótesis con pagador forzado identificado, no indicador.
Potencia previa: ~250 días/año; DESC ≈ 2.500 días por instrumento; MDE ≈ 1 pb por operación.
Diagnóstico de mecanismo: dosis-respuesta (el flujo es proporcional al retorno del día) — si sólo el signo importa y no la magnitud, no
es el rebalanceo.
Frecuencia: 1 operación por día (E1) o ~1/3 de los días (E2).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4 se publican las 4 celdas.
- K60 sólo meses DESC/REP.
K68: excluye — no se usa código de Carril 2.
Pregunta 1: ¿gana en REP con LECTURA-A1?
Pregunta 2: placebo de signo (permutación) y dosis-respuesta.

## Regla (congelada)
- r_dia = cierre de la vela de 15:29 NY / apertura 09:30 − 1 (precio ajustado por roll). Entrada al cierre de la vela 15:29 (= 15:30) en la
  dirección de r_dia; salida al cierre de la vela 15:59 (= 16:00).
- **E1**: todos los días. **E2**: sólo días con |r_dia| en el tercil superior de los 250 días previos (causal).
- Instrumentos NQ y ES (M1 de NT8). Costos canónicos (`edgelab/costos.py`), resultado neto en pb del precio.
- Canales: direccional (media neta) y no direccional (pendiente de r_ultimo sobre r_dia en todos los días, con su t).

## Justificación económica
Un ETF ×L debe comprar (L²−L)·r_dia de su activo al cierre para mantener el apalancamiento; no elige el momento y su tamaño es predecible.

## Cómo podría refutarse
Media neta ≤ 0 o p ≥ BH en DESC; NO_GANA en REP; pendiente dosis-respuesta ≤ 0; placebo de signo igual al real.
