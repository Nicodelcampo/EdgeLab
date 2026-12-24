# Ruptura de la banda de ruido con salida que sigue al precio, NQ

Estado: EXPLORACION_DESC. Sólo DESC A5; REP y HOLDOUT sin abrir. Pista viva, NO confirmada.
Variantes: 5 reglas en 4 índices (2018-26) más 4 lecturas en 2006-17. Es familia de RQ5, con miles de pruebas previas. La idea sale de un Substack que probablemente la eligió mirando NQ.

**Regla A2.** Velas de 5 minutos, señales de 09:40 a 14:55 NY. Banda = apertura o cierre previo ± movimiento medio de esa hora en 14 días.
Entra si cierra fuera de la banda, a favor de la media de 16 velas y rompiendo el extremo de 8. Stop 2 ATR, arrastre 3,5 ATR, plana 15:55. A1 agrega eficiencia > 0,40.

R = stop inicial; t agrupada por día.
| NQ | A1 | A2 |
|---|---|---|
| 2018-26, neto por operación | +0,207 (t 3,6) | +0,185 (t 3,9) |
| 2006-17, bruto (años que esta exploración no había mirado) | +0,151 (t 3,9) | +0,124 (t 5,3) |
| 2006-17, contra lado al azar | +0,129 (t 4,2) | +0,087 (t 4,5) |
| 2006-17, neto con costo actual | −0,081 | −0,104 |
| desde 2025-09 (DESC), neto | −0,132 (65 ops) | +0,062 (88 ops) |

- El movimiento existe en NQ en los dos períodos; antes no cubría el costo porque el recorrido era mucho menor (costo 0,23 R contra ≈ 0,02 en 2025-26).
- No es general: en 2018-26 ES da +0,08 / +0,02 y YM y RTY pierden; en 2006-17 ES no tiene bruto (−0,008 / +0,020).
- Racha reciente de A1: ventana igual o peor en 3,7 % de los sorteos y 0,9 % de las ventanas históricas. A2 no muestra esa caída (23 %).
- Sin el 5 % de mejores operaciones queda en cero: depende de pocos días grandes.

**Aporte (Sharpe diario DESC).** A2 solo 1,73. R+Z 2,36 → 2,78 con A2 (2022-26: 2,33 → 2,66). R+T+Z 2,74 → 2,90, pero 2022-26 3,28 → 3,22.
Correlación con RQ5 0,48, T 0,36, R 0,28. Lo que esas cuatro no explican: t 2,5. Agrega si no se usa T; con T casi nada.
Un MNQ desde 2022: ≈ 198 USD por mes, peor día −1.461, peor racha 2.991 USD.

## Límites
- A2 se prefiere a A1 después de ver los datos: es una elección a descontar.
- R, T y Z son módulos elegidos por su vendedor; sus Sharpe están inflados.
- Falta: paridad NT8, llenado real de la salida, tope diario para cuentas prop y un pre-registro.

Los scripts leen datos y series intermedias fuera del repo.

## Actualización: datos corregidos y estrategia de NinjaTrader
- Con los M1 corregidos (se agregan 13.791 minutos que faltaban, no cambia ninguno): 1.106 operaciones, neto +0,184 R; 2022-26 +0,162.
- Versión elegida para seguir: A2 con tope diario tras la primera pérdida (ver `../swing_a_intradia_20261222/EXPLORACION.md`).
- `nt8/strategies/EdgeLabBandaNQ.cs`: el motor de señales, extraído del mismo archivo y corrido sobre los mismos M1, reproduce 1.105 de 1.106 operaciones sin tope; ningún lado distinto.
  En 26 el resultado difiere porque Python cobra el stop más lejano cuando los dos caen en la misma vela (R bruto 0,230 contra 0,233). Las 17 que sobran caen en feriados y medios días, salvo una, del 2020-03-12, donde faltaba un minuto.
- La estrategia completa compila contra las librerías de NT8 instaladas. Falta la paridad dentro de NT8 (sus velas y sus llenados). Se bloquea sola fuera de cuentas de simulación.

## Paridad dentro de NinjaTrader (Strategy Analyzer, NQ DEC26, M1, 2025-06-02 a 2025-08-28, sin tope diario, bruto)
- 46 operaciones de NT8. Arrancando nuestro cálculo el mismo día, 43 coinciden en minuto, lado y stop; la mayor diferencia de resultado es 0,25 puntos (un tick). Precios de entrada iguales.
- Quedan 3 de NT8 y 1 nuestra sin pareja: 07-01 (a nuestros datos les falta casi todo el día), 07-02 y 07-14 (probable arrastre de ese hueco en la banda de 14 días; no comprobado).
- La paridad prueba que la estrategia hace lo que medimos, no que gane: es un tramo que ya se usó para explorar. Falta probar el tope tras la primera pérdida y los llenados en vivo.

## Lectura de REP (2026-12-22)
No replicó: +0,005 R por operación, p 0,49. Ver `../banda_nq_rep_20261222/RESULTADO.md`. La pista queda cerrada.
