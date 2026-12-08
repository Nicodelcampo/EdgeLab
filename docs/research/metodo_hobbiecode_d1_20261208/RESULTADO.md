# METODO_HOBBIECODE_D1: resultado (2026-12-08)

Estado: RESULTADO — EF2. Pre-registro `PREREGISTRO.md` (commiteado antes de correr; registro global METODO-HOBBIECODE-D1-20261208, 2 pruebas).
La v1 se descartó por un error de unidad de fechas (µs contra ns; `DESCARTADA_V1.md`) y se relanzó sin otros cambios.
- Datos: sólo meses DESC de A5 (futuros D1 de sesión con roll ajustado, 2006 → 2025-07). REP, HOLDOUT A5 y TERMINAL sin leer.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Herramienta: `tools/metodo_hobbiecode.py --tf D1`. Datos: `RESULTADOS.json`.

## Veredicto: NO_LANZAR. Sin la fricción de H1 el proceso queda en cero, y pierde contra el placebo que conserva el lado

| Proceso (cartera de 10 reglas regenerada cada año 2011–2025) | Sharpe fuera de muestra | t | Orígenes positivos |
|---|---:|---:|---:|
| Con los filtros de hobbiecode (primario) | +0,09 | +0,27 | 7 de 15 |
| Sólo el t previo, sin filtros | +0,33 | +0,99 | 9 de 16 |
| Largo en todo, peso igual (referencia de beta) | −0,12 | −0,38 | |
| Placebos de dirección (media de 20) | −0,13 (sd 0,33) | | |
| Placebos de timing, mismo lado (media de 20) | +0,62 (sd 0,37) | | |

| Prueba | Diferencia real − placebo | p | q BH |
|---|---:|---:|---:|
| P1 contra placebo de DIRECCIÓN | +0,22 | 0,29 | 0,57 |
| P2 contra placebo de TIMING (mismo lado) | −0,53 | 0,95 | 0,95 |

1. **La fricción dejó de decidir, y aparece que no hay ventaja bruta.** 672.228 operaciones: bruto +0,003 R, fricción 0,035 R, neto −0,032 R
   (R = ATR(20) D1). Bajar la fricción de 0,21 a 0,035 R llevó el proceso de −1,47 a +0,09, no a positivo.
2. **El momento elegido es peor que uno al azar con el mismo lado.** El placebo de timing da +0,62 de media y el real queda en el percentil 5.
   Lo que le gana al azar de dirección (+0,22, sin significancia) es exposición: el universo es 80 % largo. Es la hipótesis «beta, no acierto».
3. **Los filtros de hobbiecode empeoran.** Con ellos +0,09; sin ellos +0,33. Casi ninguna regla pasa los 6 (0 o 1 por origen); el umbral
   relativo queda en 5 de 6 desde 2016.
4. **Sin potencia para un Sharpe 0,2–0,5** (MDE 0,84). Pero el nulo de timing no deja la lectura abierta: el proceso no supera ni a su placebo.

Frecuencia: ≈ 3,5 ops/mes en la cartera de 10 reglas (0,35 por regla y mes de DESC; tenencia de 7 sesiones sin solape) contra ≈ 77 ops/mes de
la H1; R neto medio del universo ≈ −0,11 R/mes por cartera en D1 contra ≈ −15 R/mes en H1 (R neto por operación × operaciones por mes, unidad
de 1 ATR por operación); t mensual del proceso +0,27 (105 meses) contra −4,44 en H1; meses positivos no reportados por el validador (Sharpe por
origen en «Episodios»). Comparadas por mes, ninguna de las dos frecuencias rinde: la más frecuente pierde por fricción y la menos frecuente no
tiene ventaja. Valores derivados de conteos y medias del universo, no de la serie de la cartera ponderada por volatilidad.

Diagnóstico de grilla: sin grilla de proceso; 990 reglas por instrumento en 14 futuros (13.860). Elegibles por origen 40 a 142 (2011 en
adelante; 2010 sin reglas con 60 operaciones previas). Activos distintos 6,0 de media; riesgo máximo por activo 0,28. Curva por antigüedad:
+0,25 a +0,30 en los años 1–2 desde el origen, negativa desde el año 8 (−0,45 a −1,09): reglas viejas empeoran, sin un nivel inicial que valga.
Sin valores extremos (0 operaciones con |R bruto| > 20).

Episodios: Sharpe por origen −2,4 (2016) a +2,1 (2019). Positivos 2011, 2013, 2017, 2019, 2021, 2024 y 2025; negativos fuertes 2016, 2020 y 2022.

## Qué queda

- Con este catálogo, el método de hobbiecode no encuentra ventaja ni en H1 ni en D1: en H1 por fricción, en D1 por falta de señal bruta.
- No cubre (alcance, no se amplía la muerte): la búsqueda genética de StrategyQuant, la salida agregada con Improve, CFD/FX de Darwinex y
  H4/H8. Lo que sus cuentas muestran (Sharpe 0,2–0,5) está por debajo del MDE de cualquier prueba de este tamaño.
- No se mira REP: nada pasó.
