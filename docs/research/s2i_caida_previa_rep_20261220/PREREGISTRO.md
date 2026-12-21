# Pre-registro — `s2i_caida_previa_rep_20261220` (`S2I_CAIDA_PREVIA_REP`, `2` pruebas)

Fecha: 2026-12-20
Estado: PRE-REGISTRO
North Star `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Etapa EF3 (`DESC` y **1 única lectura confirmatoria en `REP` de A5**, `m = 2` en `LibroLord`; `EMBARGO`, `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0, §1, §2, §3, §5.
Antecedentes: «S2I caida retroceso previo IBS_US CME_FULL lim025 C2_VZ LONDON Asia roja» — familias relacionadas: `IBS_SESION_SIGUIENTE` (`F-IBS-SESION-SIGUIENTE-PROP`), `C2VZ_INTRADIA` (`F-C2VZ-GLOBEX-HOLDOUT-A6`), `PRE_FOMC`. Nota de transparencia: las señales madre (`IBS` RTH fijo y `C2VZ_GLOBEX` `0,5 ATR`) ya leyeron fechas `REP`, pero nunca se midió en `REP` el mecanismo condicional de caída/retroceso previo (`lim025` en `CME_FULL` ni el contraste `Asia roja − Asia verde` en `LONDON`). Código: `edgelab/research/s2i_caida_previa_rep.py`.
Cambio respecto a falla previa: en vez de elegir subconjuntos de activos en `DESC` (`F-MACRO-INTRADIA-LIMPIA7P-REP`) o usar stops apretados de `0,5 ATR` (`C2VZ_GLOBEX`) o entradas de ruptura (`F-LENTE-TENDENCIA-ROMPE-REVERSION`), se hereda el universo completo (`ES, NQ, YM, RTY`) con stop homogéneo en `ATR20`, roll ajustado K68 y mecanismo coherente de retroceso/caída previa.
Potencia previa: en `DESC` (`144` meses `2006–2026`, `4` índices completos): P1 (`IBS_US CME_FULL lim025 st1.5`) obtuvo `704` ops (`4,89/m`), `Sh_d_1x = 0,72` (`2× = 0,50`), `p_mes = 0,005`, `p_placebo = 0,003`, `4/4` activos, `maxYr = 20 %`; P2 (`C2_VZ LONDON Asia roja vs verde`, `1,0 ATR`) obtuvo `719` ops (`4,99/m`), `Sh +0,51` (`4/4`) vs `−0,47` (`0/4`), diferencia `+0,0455 R/op`. En `REP` (`~44` meses A5) se esperan `~210` ops para P1 y `~450` sesiones para P2 (`potencia_rep >= 0,55`).
Diagnóstico de mecanismo: no aplica — 2 hipótesis congeladas sin grilla ni poda de activos.
Encaje: cuenta=intradia_prop; ops_mes=9.88; ops_rep=210; potencia_rep=0.55; bruto_sd=0.242
Frecuencia: `~4,89` ops/mes en P1 (`~210` ops en `REP`) + `~4,99` ops/mes en P2 (`~220` sesiones Asia roja y `~250` Asia verde en `REP`).

## Justificación económica
Cuando una prima swing de reversión o compresión de volatilidad (`IBS < 0,10` o `C2_VZ < -1`) está activa en índices bursátiles estadounidenses, la prima intradía no se distribuye de manera uniforme: se manifiesta con mayor fuerza tras una caída o barrida inicial (retroceso `−0,25 ATR` en `CME_FULL` para `IBS_US`, o sesión asiática negativa `18:05–03:00` antes de `LONDON` para `C2_VZ`) que limpia stops tardíos y mejora el punto de entrada sin violar la restricción flat `< 16:40 ET`.

## Cómo podría refutarse
Si en la lectura única de `REP` (`m = 2` en `LibroLord`): (1) P1 no supera `0` neto a `1×` o `2×` costos o `p_mes` no rechaza bajo Simes/LibroLord (o no supera al baseline fijo), y (2) P2 no sostiene diferencia positiva `Asia roja > Asia verde` con `p_unilateral` por permutación de días-cartera que rechace en `LibroLord`.

## Reglas congeladas (`m = 2` pruebas primarias en `LibroLord`)
- Universo completo sin podar: `ES` (`MES`), `NQ` (`MNQ`), `YM` (`MYM`), `RTY` (`M2K`), `M1_nonadj_utc` con ajuste de roll `suma` (`K68`, `< 2026-09-30 21:00Z`), `R` homogéneo sobre `ATR20` causal.
- **P1 (`P1_IBS_CME_LIM025_ST15`):** señal `IBS_prev < 0,10`, ventana `CME_FULL` (`18:05–15:55 ET`), orden límite en `open − 0,25 × ATR20`, stop conservador `1,5 × ATR20`. Test primario: `p_mes` unilateral en `REP` (+ reporte pareado `lim025 − fijo`).
- **P2 (`P2_C2VZ_LON_ASIA_ROJA_VS_VERDE`):** señal oficial `C2_VZ` (`0,5*(z6_iv + z6_vix9d) < -1`), ventana `LONDON` (`03:00–08:20 ET`), stop `1,0 × ATR20`. Test primario: contraste unilateral `Asia roja − Asia verde` por permutación de fechas independientes (`B = 1000`).
- **Diagnósticos secundarios (no entran a `LibroLord`):** `PRE_FOMC_CME` (`18:05–13:55`, `1,5 ATR`, `ES/NQ/YM`) incondicional y `víspera roja vs verde`, más canastas ortogonales `2P` (`IBS + PRE_FOMC`).
Pregunta 1: desempeño neto `1×/2×`, `Sharpe`, `p_mes`, `p_placebo` y contraste pareado `lim025 − fijo` de P1 en `REP`, junto con la decisión Simes de `LibroLord` sobre `m = 2`.
Pregunta 2: contraste causal `Asia roja − Asia verde` de P2 en `REP` (permutación por fecha independiente, `B = 1000`) y comportamiento fuera de `DESC` de los diagnósticos secundarios (`PRE_FOMC` y canasta `2P`).
