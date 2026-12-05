# Pre-registro — METASIMU_BETA_TIMING: ¿el «edge del motor» es timing o exposición? (2026-11-28)

Estado: PRE-REGISTRO — antes de calcular ningún retorno de este módulo. Auditoría constructiva (M5) de `META_SIMULADOR_EDGELAB`.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

- **Etapa EF2.** **Familia:** `METASIMU_BETA_TIMING`, hija de `META_SIMULADOR_EDGELAB`. **Pruebas:** 3.
- Pedido de Nico: auditar el meta-simulador y mejorarlo a partir de su prompt («nuestro edge no es una estrategia, es el motor que las
  genera»; todo ciego al futuro).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K32: todo por EdgeLab;
- K60: la muestra es la declarada acá;
- K64: sólo meses DESC+REP de A5; HOLDOUT, EMBARGO y TERMINAL nunca se leen.

Antecedentes:
- `metasimu_edgelab_20261128/RESULTADO.md`, `M2_LEYES_N_Y_PROTOCOLOS.md` y `M3_PREDICTORES_DECAIMIENTO_REGIMEN.md`;
- `tools/antecedentes.py`: META_SIMULADOR_EDGELAB es la familia madre.

Cambio respecto a falla previa:
- El nulo del meta-simulador (`GEN_NULO`) conserva las ventanas activas y sortea el **signo**. Así una regla sólo comprada en un mercado
  alcista le gana al nulo sin tener timing: la ventaja medida mezcla timing con exposición.
- El catálogo de reglas y la marca `is_edgelab_prior` se escribieron en 2026 conociendo qué reglas funcionaron. Por ejemplo, los lados
  cortos de las reglas de reversión quedaron fuera del prior.
- Acá el nulo conserva **dirección, exposición, duración y rotación** y sólo destruye el momento: la posición se desplaza circularmente
  con 20 desfases ≥ 60 barras.
- Timing = retorno real − media de los 20 desplazados. Exposición = media de los desplazados.

Potencia previa:
- 7 orígenes (2012…2024) × 24 meses fuera de muestra, sin superposición: ≈ 165 meses DESC+REP.
- Un Sharpe de timing de 0,5 da t ≈ 1,9 con 165 meses; potencia ≈ 0,6 a α 0,05 de una cola. Se declara media-baja.

Diagnóstico de mecanismo: sin grilla nueva.
- Reglas, motor, costos y orígenes son los de `edgelab/metasimu` (código de Antigravity, sin cambios).
- Universo: las series de este entorno, CME D1 (ES, NQ, YM, RTY, GC) y CME H1 (ES, NQ, YM, GC); ETFs y FX H1 no están acá.
- Selección dentro de cada origen, sólo con datos DESC+REP anteriores a T_k (ventana creciente desde 2006):
  - TopK por t: K = 1, 5, 10, 25;
  - el promedio de todas las «no validadas» (0,8 ≤ t < 2,0).
- Se publica la descomposición timing/exposición de cada una.

## Pruebas (decididas antes)
1. **P1:** cartera Top-10 por t fuera de muestra (meses concatenados de los 7 orígenes): timing mensual > 0. CONFIRMA si t ≥ 1,645.
2. **P2:** promedio de las «no validadas» (0,8 ≤ t_IS < 2,0): timing > 0, mismo criterio.
3. **P3:** la diferencia entre el retorno total y el timing de la Top-10 (la parte de exposición) > 0. Si P3 confirma y P1 no, la ventaja
   del motor medida por el meta-simulador era exposición.
- BH q 0,10 sobre las 3.
- Descriptivo:
  - curva por K;
  - exposición media de lo elegido;
  - con un generador fechado (sólo reglas publicadas antes de T_k, `edgelab/metasimu/fechas_publicacion.py`), la misma Top-10.

## Justificación económica
Si el motor tiene ventaja, lo que elige debe acertar **cuándo** estar comprado o vendido, no sólo estar comprado en activos que subieron.
La exposición a una prima de riesgo se obtiene más barata con comprar y mantener. Sólo el timing justifica el motor.

## Cómo podría refutarse
- Timing ≤ 0 en P1 y P2 con exposición > 0 en P3: lo que el meta-simulador llamó edge del motor sería beta del período 2012–2026.
- Si P1 y P2 dan timing > 0 (t ≥ 1,645), el motor sí agrega timing y la tesis de N queda respaldada en lo que se puede medir acá.
