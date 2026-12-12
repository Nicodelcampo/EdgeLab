# Mapa de potencia y N efectivo por clase: resultado (2026-12-11)

Estado: CALIBRACIÓN del proceso (plan escrito antes de correr: `PLAN_CALIBRACION.md`). No evalúa estrategias, no cuenta en el
registro global. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Corrida: Kaggle, notebook privado `nicolasbuttaro/edgelab-mapa-potencia-20261211` (versión 1, 816 s), dataset
`nicolasbuttaro/edgelab-nt8-m1-futuros`, sin internet. Script enviado tal cual: `script_kaggle_enviado.py` (md5
`87de1edd60cb41e2fd1cdf4f936f1e56`; es la versión compactada de `tools/kaggle_mapa_potencia_20261211.py`). Salida: `MAPA_POTENCIA.json`.
Frecuencia: no hay operaciones reales (simulación de potencia con señal plantada); la frecuencia es la variable del mapa, de 0,4 a 20 eventos/mes.

Lectura en dos preguntas: no aplica. Es una calibración del proceso, no evalúa ninguna estrategia ni gasta una prueba, así que no hay
salida de `decidir`.

Datos: 14 futuros CME (M1 sin ajustar, roll K68), sólo sesiones DESC de A5 entre 2008-02 y 2026-07 (3.060 sesiones, 130 meses DESC);
el script verifica que cada sesión leída sea DESC. Rendimiento diario cierre a cierre escalado por su volatilidad de 20 días.

## N efectivo por clase (correlación de los rendimientos diarios escalados)

| canasta | mercados | ρ media | N efectivo | ganancia de varianza |
|---|---|---|---|---|
| Equity_US | ES NQ YM RTY EMD | 0,85 | **1,28** | 1,16 |
| Rates | ZN ZB | 0,93 | **1,07** | 1,04 |
| FX | 6E 6B | 0,64 | 1,42 | 1,22 |
| Metals | GC SI HG | 0,49 | 1,90 | 1,51 |
| Energy | CL NG | 0,14 | 1,96 | 1,75 |
| una por clase | CL ES 6E GC ZN | 0,10 | 4,16 | 3,48 |
| las 14 | | 0,21 | 5,05 | 3,43 |

## Potencia (t unilateral 0,05 sobre sumas mensuales, 1.000 réplicas, efecto por evento en desvíos diarios, signo al azar)

| escenario | 1 evento/mes, 0,10 | 4 eventos/mes, 0,10 | 20 eventos/mes, 0,05 | 20 eventos/mes, 0,10 |
|---|---|---|---|---|
| un mercado (promedio de NQ, 6E, CL, GC, ZN) | 0,25 | 0,65 | 0,69 | 0,99 |
| misma clase, Equity_US | 0,26 | 0,65 | 0,69 | 1,00 |
| misma clase, Rates | 0,29 | 0,68 | 0,72 | 1,00 |
| misma clase, FX | 0,28 | 0,73 | 0,77 | 1,00 |
| misma clase, Metals | 0,33 | 0,76 | 0,80 | 1,00 |
| misma clase, Energy | 0,33 | 0,80 | 0,86 | 1,00 |
| las 14, efecto en todas | 0,61 | 0,99 | 1,00 | 1,00 |
| las 14, efecto sólo en Equity | 0,15 | 0,37 | 0,42 | 0,89 |
| las 14, efecto sólo en FX | 0,08 | 0,15 | 0,16 | 0,36 |
| nulo (las 14, sin efecto) | 0,055 | 0,050 | 0,050 | 0,062 |

Tabla completa (0,4 a 20 eventos por mes; 0,05, 0,10 y 0,20 desvíos) en `MAPA_POTENCIA.json`. El falso queda en el nivel.

Al nivel con que se confirma de verdad (LORD++ de la familia, 0,004–0,011 en 2026; `potencia_a_alfa`): 0,25 → 0,04–0,08;
0,65 → 0,27–0,38; 0,99 → 0,91–0,95.

## Qué dice para el generador

1. **La palanca es la frecuencia, no la canasta.** Pasar de 1 a 4 eventos por mes multiplica la potencia por 2,5; de 4 a 20 la
   lleva a ≈ 1. Sumar los 5 índices de EE. UU. no agrega casi nada (N efectivo 1,28) y ZN+ZB nada (1,07). Sólo Metals y Energy
   suman algo (≈ +0,08 a 1 evento/mes).
2. **Un mecanismo de ≤ 1 evento por mes no puede confirmarse con DESC + REP** (≤ 0,33 a 0,05; ≤ 0,13 al nivel LORD++). Esas ideas
   (calendario mensual, FOMC, fin de mes) van directo al forward con e-proceso o a sumar historia (pre-muestra), nunca a gastar la REP.
   El asignador lo hace solo: `SUBIR_N` (desde el 2026-12-12, `VALOR_ESPERADO`: clasifica, no descarta).
3. **Juntar clases sólo sirve si el mecanismo está en todas.** Si está sólo en una, la canasta de 14 tiene MENOS potencia que esa
   clase sola (Equity 0,26 → 0,15; FX 0,28 → 0,08). Coincide con la transferencia: otra clase 0/6. Las canastas se arman dentro de la
   clase del mecanismo, y la de varias clases sólo con un mecanismo que la teoría pone en todas (por ejemplo, flujos de fin de mes).
4. **Una transferencia dentro de Equity_US o Rates no es una réplica independiente.** Con ρ 0,85–0,93 es casi el mismo dato. Las 5/12
   transferencias a la misma clase que sobrevivieron (PR 205) valen como robustez a la implementación, no como evidencia nueva. El
   asignador debería pesar esas tasas por N efectivo.

## Cómo podría refutarse
Con efectos no constantes (régimen, decaimiento) la potencia es menor que la de esta tabla; con eventos que se concentran en pocos
días (noticias), la media recortada recupera parte (`EVALUADOR_NULLIUS.md`). Si un mecanismo de 1 evento/mes confirma en REP con
efecto de 0,10, lo más probable es que el efecto esté inflado (maldición del ganador), no que la tabla esté mal.
