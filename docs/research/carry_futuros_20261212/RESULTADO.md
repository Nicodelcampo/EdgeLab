# CARRY_FUTUROS, resultado en DESC (2026-12-12)

Estado: RESULTADO. 1 prueba (familia `CARRY_FUTUROS`, contada en `TRIAL_REGISTRY_GLOBAL.jsonl` en b33026cd4 antes de correr). Etapa EF2.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

Pre-registro: `PREREGISTRO.md` (commit c9ef5b753). Corrida: Kaggle `nicolasbuttaro/edgelab-carry-futuros-20261212` (kernel 151439650),
cuenta principal, sin internet, dataset `edgelab-nt8-m1-futuros`. Script generado por `tools/kaggle_carry_futuros_20261212.py` en
c9ef5b753, md5 `05cd040b41655223e75806ec341f5723` (el mismo texto que se envió). Sólo meses DESC de A5: 144 meses, todos los mercados
terminan el 2026-07-31. Números crudos en `RESULTADO.json`.

Regla (la del pre-registro, sin cambios): signo de −salto/cierre previo del último empalme detectado antes del mes, vigente 140 días
(trimestrales), 105 (GC, SI, HG) o 50 (CL, NG); posición escalada por desvío de 20 días; neto = posición × retorno normalizado − media
fricción por pata con `edgelab/costos.py` (base y adverso). Canasta: igual peso entre 5 clases e igual peso dentro de cada clase.

Lectura en dos preguntas:

## Pregunta 1, ¿gana? (LECTURA-A1)

| Medida | Valor |
|---|---|
| Neto por mes (desvíos) | −0,189 (adverso −0,229) |
| t / p bootstrap unilateral | −0,92 / 0,82 |
| Meses positivos | 43,8 % |
| Sharpe anual (IC 90 %) | −0,27 (−0,71 a 0,18) |
| MDE80 por mes | 0,51 |
| Meses sin posición | 2 de 144 |

**NO_GANA**: el extremo superior del IC 90 % del Sharpe (0,18) queda debajo de 0,30. La potencia planeada con el Sharpe del paper
(0,56) era 0,58; la estimación cae del lado negativo, así que no se trata de falta de potencia sino de un efecto que en estos datos no
aparece con el tamaño útil.

Por clase (neto por mes): acciones EE. UU. +0,15, monedas +0,16, tasas −0,26, metales −0,45, energía +0,07. Por mercado va de SI −0,50
y ZN −0,46 a YM +0,31; dentro de la misma clase el signo cambia (ZN −0,46 y ZB +0,18; GC −0,29 y HG +0,23).

## Pregunta 2, ¿de dónde? (no mata)

| Control | Neto por mes |
|---|---|
| Largo siempre | +0,02 |
| Signo al azar (300 sorteos) | media −0,06, p 0,77 |
| Tendencia de 12 meses | −0,11 (corr. mensual con el carry 0,27, acuerdo de signo 60 %) |
| Dosis: sólo meses de carry alto (sobre la mediana) | +0,16 |

La regla no le gana al signo al azar (p 0,77) ni al largo siempre. No es tendencia disfrazada (acuerdo 60 %, la tendencia también
pierde). La dosis da +0,16 contra −0,19 de la canasta entera, que es lo esperable si el carry chico es ruido del salto de empalme; es
una sola lectura dentro de la pregunta 2 y no se elige con ella.

La causa operativa principal: el bruto por mercado y mes es 0,052 desvíos y el costo 0,041. El pre-registro esperaba un bruto cercano
a 0,35. El salto del empalme es una medida ruidosa del carry (mide un día de la curva, mezclado con el movimiento de ese día), y la
vigencia deja cerca de un 30 % de los meses sin señal en la mayoría de los mercados (RTY 72 %, HG 55 %, ZB 47 %).

Frecuencia: 14 mercados, 0,13 a 0,41 cambios de signo por mercado y mes (CL y NG los que más), posición casi todos los meses (2 sin
posición). No es una regla de baja frecuencia: tiene información por mes de sobra para decidir, y decidió.

Diagnóstico de grilla: no aplica (una sola regla congelada, sin perillas ni variantes).

## Decisión (la del pre-registro)

`NO_REPETIR` en FACTORES con el MDE: no volver a medir el carry calculado con el salto del empalme de M1 en DESC. Lo único que
justificaría otra prueba es un dato distinto (la curva entera con dos contratos vivos a la vez, no el empalme), como familia nueva con
su propio pre-registro. No se rediseña con otras vigencias, mercados ni pesos.

Lección para el generador: una hipótesis con prior académico fuerte puede morir por la medición. Antes de mandar a Kaggle, comparar el
bruto esperado de la señal tal como la construye nuestro dato (no el del paper) contra la fricción; acá un control barato de «bruto
por mercado y mes» en un año de desarrollo habría mostrado 0,05 contra 0,04 de costo.
