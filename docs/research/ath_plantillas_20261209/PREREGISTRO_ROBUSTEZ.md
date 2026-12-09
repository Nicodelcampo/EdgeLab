# ATH-PLANTILLAS: mesetas, permutaciones y Monte Carlo de las candidatas vivas (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO. Diagnóstico: NO selecciona ni cambia ninguna regla (las candidatas siguen con los parámetros de la plantilla).
- **Autor:** Claude, a pedido de Nico: «podés hacer análisis de mesetas, permutaciones, montecarlos con lo que ya hay».
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. **Familia:** `ATH_PLANTILLAS`. **Etapa:**
  diagnóstico de robustez sobre DESC (EF2); se cuentan las 51 celdas de la grilla aunque no elijan nada.
- **Herramienta:** `tools/ath_robustez.py`.

Antecedentes: «meseta vecindad parámetros permutación montecarlo drawdown» — F-TURTLES-ORO-MESETA-C (meseta en oro, variantes sin
confirmar); lote 1 y lote 2 de esta familia. Código: tools/ath_lote2.py, tools/ath_plantillas.py (FACTORES.jsonl, 2026-12-09)
Cambio respecto a falla previa: una celda buena aislada (pico) se lee como sobreajuste del autor de la plantilla; por eso se mide la
vecindad y no se elige la mejor celda.
Potencia previa: cada celda tiene el N de su regla en DESC (IBS ≈ 230, Donchian ≈ 370, TT ≈ 330); el diagnóstico es la forma de la
superficie (fracción de celdas positivas, posición de la celda de la plantilla), no la significancia de una celda.
Diagnóstico de mecanismo: la grilla ES el diagnóstico (no se nomina ninguna celda).
Frecuencia: la de cada regla.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4: sin selección; se publica la superficie completa.
- K60: sólo meses DESC (máscara A5).
K68: excluye — no se usa código de Carril 2; roll con edgelab.metasimu.roll_nt8.
Pregunta 1: no aplica (diagnóstico en DESC, no decide si se opera).
Pregunta 2: no aplica (los placebos de lote 1/2 ya respondieron la fuente).

## Grillas (DESC)
- **IBS-NQ:** umbral de entrada {0,05; 0,10; 0,15; 0,20; 0,25} × salida {0,4; 0,5; 0,6; 0,7} = 20.
- **Donchian-GC:** canal {100, 140, 175, 220, 260} H1 × stop {0,3; 0,4; 0,5; 0,6; 0,7} % (objetivo 2 × stop, trailing 0,2 × stop
  desde 1 × stop) = 25.
- **TT-NQ:** SMA {5, 7, 9, 12, 15, 20} = 6.
Lectura: **MESETA** si ≥ 70 % de las celdas tienen R neto > 0 y la celda de la plantilla no supera en más de 1 MDE a la mediana de sus
vecinas inmediatas; **PICO** si la plantilla es positiva y < 50 % de las celdas lo son.

## Permutaciones y Monte Carlo (DESC + REP, operaciones ya publicadas)
- **Permutación de signo por mes** (10.000): p de la media mensual contra el nulo simétrico (complementa los placebos de momento y
  dirección, que ya son permutaciones de la entrada).
- **Monte Carlo de la secuencia** (10.000 remuestreos por bloques de mes): distribución del máximo drawdown en R, de la racha perdedora
  más larga y de la probabilidad de un año (12 meses) negativo. Para dimensionar, no para decidir.

## Justificación económica y cómo podría refutarse
Una prima real (reversión de liquidez, continuación del oro) no depende de un umbral exacto: refuta la robustez si la superficie es un
pico o si menos de la mitad de las celdas son positivas.

## Registro
`tools/registro_global.py preregistrado ATH_ROBUSTEZ_20261209 ATH_PLANTILLAS 51 <este archivo>`.
