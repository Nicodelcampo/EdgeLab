# USDJPY-RUPTURA-3H en REP — SIN_POTENCIA (mismo efecto que DESC, no significativo)

Estado: RESULTADO. Pre-registro: PREREGISTRO.md. Código: `tools/ath_rb_usdjpy.py --regla RUPTURA3H-USDJPY --bloque REP`.

| | REP (22 meses no mirados) |
|---|---|
| operaciones | 4.626 (210/mes, 10 horas) |
| R neto (1,2 pip, FTMO) / bruto / adverso (1,95 pip) | +0,070 / +0,128 / +0,034 |
| IC90 bootstrap por mes | [−0,022, +0,158], p 0,107 |
| MDE | 0,137 (> efecto de DESC 0,07) |
| meses positivos | 73 % |
| 2012–2017 / 2018–2026 | −0,043 (848) / +0,095 (3.778) |
| por lado | cortos +0,113 (2.145), largos +0,032 (2.481) |

**Desenlace: SIN_POTENCIA.** El efecto de REP es igual al de DESC (+0,07 R), pero las operaciones de un mismo día están muy correlacionadas
(10 horas sobre el mismo movimiento) y el bootstrap por mes deja un MDE de 0,14 R. No se confirma ni se mata.
Pregunta 2: no es la deriva alcista del USDJPY (los cortos rinden más que los largos). El efecto es más fuerte con el rango cerrando
04:00–07:00 servidor (Tokio → Londres) y desaparece desde las 09:00; esto es descriptivo, no se usa para elegir.
Antes de 2018 no aparece (−0,04 en 2012–2017): posible dependencia de régimen (era de divergencia de tasas BoJ/Fed).
Siguiente dato que decide: el forward (TERMINAL, desde 2026-10-01) con e-proceso; o más historia previa a 2016 en otra fuente.

## Líneas obligatorias (agregadas el 2026-12-12)

Calculadas después del resultado con `edgelab.research.diagnostico_grilla` y `edgelab.research.lectura_dos_preguntas` sobre los
`OPS_*` y JSON ya guardados (sin datos nuevos ni bloques sellados); no cambian el desenlace de arriba.

Lectura en dos preguntas: Pregunta 1 NO_CONCLUYENTE (REP 22 meses, Sharpe anual 0,92, IC 90 % −0,10 / 2,14, p 0,106, MDE 1,57); Pregunta 2 SIN_PLACEBO en REP (el lado no lo explica: los cortos rinden más; en DESC el placebo de hora mostró que es la ruptura en general, no la hora); prior económico: continuación intradía tras ruptura (RESULTADO_RB_USDJPY.md); `decidir` → `FORWARD_LO_MAS_SIMPLE`.

Frecuencia: 210.27 ops/mes, +14.687 R/mes (+0.070 R/op), t mensual 1.25, 73 % de meses positivos, 22 meses (REP; 10 horas correlacionadas, valen como pocas operaciones independientes).
