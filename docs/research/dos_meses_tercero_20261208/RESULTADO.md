# DOS_MESES_TERCERO: lo que brilla en dos meses no gana en el tercero; lo poco que se conserva es elegir reglas que pagan menos fricción (resultado, 2026-12-09)

Estado: RESULTADO — EF2, pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (familia `DOS_MESES_TERCERO`, 10 pruebas, BH q 0,10). Sólo
meses DESC de A5; REP, HOLDOUT y TERMINAL sin leer. Datos: `RESULTADO.json`, `ORIGENES_U1.csv`, `ORIGENES_U2.csv`, `IC_U1.csv`.
Herramienta: `tools/dos_meses_tercero.py` (construir 5 min; analizar ≈ 50 min).

## Qué se corrió
- **U1:** 12.652 reglas H1 del Mini-Builder con operaciones (≈ 990 entradas × 14 futuros), 13,1 millones de operaciones, salida a 7 barras
  dentro de la sesión, R neto de costos canónicos. Pozo mediano por origen: 9.927 reglas con ≥ 5 operaciones en los dos meses.
- **U2:** 2.405 celdas D1 del catálogo v5 (stop, objetivo y salida por regla). Pozo mediano: 88 celdas.
- **Orígenes:** 35 tríos con datos en U1 y 39 en U2. Se elige con los meses 1–2 y se mide el mes 3.

## Resultado principal (U1, R neto por mes y por regla de la cartera TOP-10, mes 3)
| Nivel | Orígenes con selección | Reglas que pasan (mediana) | En los 2 meses | **Mes 3** | Mes 3 − regla promedio | Contra el azar del pozo (p) |
|---|---|---|---|---|---|---|
| N0 curva (R² ≥ 0,8, pendiente > 0) | 35 | 371 | +14,9 | **−1,31** (t −2,2) | +0,79 | 0,045 |
| N1 + ≥ 10 ops/mes y PF ≥ 1,3 | 35 | 104 | +14,4 | **−1,61** (t −2,4) | +0,49 | 0,15 |
| N2 + t ≥ 2, ambos meses +, ret/DD ≥ 3 | 35 | 15 | +14,2 | **−0,53** (t −0,6) | +1,57 (t 1,7) | 0,005 |
| N3 + BH y meseta en otros instrumentos | 2 | 0 | +19,7 | −3,8 en los 2 orígenes | — | — |
| N4 + costos dobles, Bonferroni, 12 meses previos | 1 | 0 | +18,3 | −6,0 en el único origen | — | — |
| Regla promedio del pozo | — | — | — | **−2,10** (97 % de meses negativos) | — | — |
| Las 10 peores curvas estables (cola contraria) | — | — | — | **−8,55** | — | — |

- **Lo que se ve increíble en dos meses (+14 a +20 R por mes) no se conserva:** en el mes 3 conserva entre −4 % y −40 % de lo que hizo en
  la ventana. Ningún nivel gana contra cero.
- **Pero no es azar puro:** la selección le gana a la regla promedio y al azar del mismo pozo (N0 p 0,045; N2 p 0,005), y las peores
  curvas siguen siendo mucho peores (−8,5). Hay persistencia relativa.
- **De dónde sale esa persistencia (descomposición en `IC_U1.csv`, 34 orígenes):**
  - IC de rango entre el neto de los dos meses y el neto del mes 3: **0,10 (t 5,9)**.
  - IC entre la fricción por operación (baja = mejor) y el neto del mes 3: **0,13 (t 6,7)**: más alto que el del propio backtest.
  - IC entre el bruto de los dos meses y el bruto del mes 3: **0,03 (t 1,8)**.
  - Es decir: los dos meses «predicen» sobre todo **qué reglas pagan menos fricción relativa a su movimiento**, algo que se sabe sin
    backtest. La persistencia de la ventaja bruta es mínima.
- **El rigor alto deja la ventana vacía:** con dos meses, N3 y N4 casi nunca encuentran nada (2 y 1 orígenes de 35). Las compuertas
  estadísticas serias no son compatibles con ventanas de dos meses: no hay N.
- **U2 (D1 de baja frecuencia):** sólo N0 selecciona (8 celdas por origen). Mes 3 −0,04 R/mes contra +0,58 en la ventana; IC −0,007; no le
  gana al azar (p 0,65). En D1, dos meses no contienen información.

Lectura en dos preguntas: U1_N0 y U1_N1 NO_GANA (Sharpe del mes 3 −1,29 y −1,38; IC 90 % debajo de lo útil) → DESCARTAR; U1_N2
NO_CONCLUYENTE contra cero (Sharpe −0,34, p 0,72) con fuente ACIERTO contra el azar (p 0,005) → `FORWARD_REGLA` por la tabla, pero su media
es negativa y su ventaja es fricción: no va al forward como estrategia (ver «Qué implica»); U2_N0 NO_CONCLUYENTE, EXPOSICION →
DESCARTAR en la práctica (−0,04 R/mes); U1_N3, U1_N4 y U2_N1–N4 SIN_POTENCIA_PREVIA (< 30 orígenes con selección). Ninguna pasa BH contra cero.

Frecuencia: la cartera TOP de U1 opera 14–17 veces por mes y regla en el mes 3; R neto por mes −1,31 (N0), −1,61 (N1), −0,53 (N2); 35
meses 3; meses positivos 40 %, 40 % y 37 %. N1 exige ≥ 10 operaciones por mes y rinde peor por mes que N0 y N2.
Diagnóstico de grilla: la perilla es el nivel de rigor (5 niveles anidados, número efectivo ≈ 3: N3 y N4 casi vacíos). Por origen pasan
394 reglas en N0, 22 en N2, 0,17 en N3 y 0,09 en N4 (medias). Pozo 5.592–10.982 reglas.
Episodios: N2 mejores meses 3: 2018-08 (+15,3), 2011-04 (+8,9), 2017-07 (+8,8); peores: 2013-10 (−12,1), 2015-07 (−7,4), 2009-12 (−6,5).
La diferencia contra la regla promedio es positiva en 2 de cada 3 orígenes (mediana +1,13 R/mes).

## Qué implica (para la declaración del trader)
- **«Backtest de los últimos dos meses predice el siguiente»:** en este universo, que es amplio (≈ 13.000 reglas intradía en 14 futuros),
  **no predice ganancia**. Predice **ranking relativo**, y ese ranking es mayormente fricción: las reglas que se mueven mucho respecto a su
  costo siguen ahí. Un trader con robots que elige así se queda con reglas de costo bajo relativo, y eso puede alcanzar si su universo ya
  es rentable en bruto. Si no lo es, como acá (bruto +0,11 R/mes contra 2,27 R/mes de fricción por regla), no alcanza.
- **El sobreajuste no se come todo, pero sí lo absoluto:** de +14 R/mes a −0,5/−1,6 R/mes.
- **Más rigor ayuda hasta N2 y después no hay datos:** la curva nivel → mes 3 mejora de N1 a N2 (−1,6 → −0,5). Con dos meses, las
  compuertas de multiplicidad dejan la cartera vacía.
- **Para EdgeLab:** la palanca que sí persiste es la fricción relativa (ya conocida: «stop grande frente a la fricción»). Un selector de
  ventana corta sirve para **descartar** (la cola contraria es −8,5), no para elegir ganadoras.

Aporte al referente: medido a escala, con ≈ 13.000 reglas y 35 orígenes as-of, que elegir por dos meses de curva no da ganancia en el
tercero y que lo que persiste es la fricción relativa. Eso cierra una vía de selección rápida y deja la fricción como el criterio que sí
predice.
