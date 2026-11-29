# META_SIMULADOR_EDGELAB_V2: adenda al pre-registro: «diseñar en el pasado y medir hasta hoy» (2026-11-29)

Estado: PRE-REGISTRO (adenda), escrita y committeada **antes** de leer los meses HOLDOUT A5 del motor.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Etapa EF3.** Usa la misma apertura única de la familia `META_SIMULADOR_EDGELAB_V2` (no abre otra). **Pruebas:** 1 (la de §«Cómo se
  lee»), contada aparte en el registro global.
- Herramienta: `python tools/metasimu_v2_holdout.py diseno_pasado`, que exige que la apertura esté registrada en
  `HOLDOUT_VENTANAS.jsonl`.

Pedido de Nico (2026-11-29):
- «autorizo levantar K27 para la apertura del motor. la idea es obtener carteras para aplicar ya»;
- «simula el motor en distintos periodos, es decir, simula que con edgelab estamos en el pasado y diseñamos estrategias. luego fijate
  cuanto rindieron, como si estuvieramos en la situacion actual».

Antecedentes:
- `metasimu_v2_20261128/RESULTADO.md` §2, cadencia de regeneración: congelado desde 2010, −0,38; cada 12 meses, 0,32. Medido sólo en DESC+REP.
- `PREREGISTRO.md` de esta carpeta: regla congelada y apertura primaria.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K27: levantado por Nico para esta apertura;
- K49: una lectura;
- K60: sin TERMINAL ni EMBARGO;
- K65: IC y efecto mínimo detectable en todo NO_CONCLUYENTE.

Potencia previa: la serie «diseños de al menos un año de antigüedad» cubre 2011-01 → 2026-09. Son ≈ 189 meses, pero no independientes
de la serie primaria.
- Si su Sharpe real fuera el del motor regenerado (0,85), la potencia a α 0,05 sería ≈ 0,99.
- Con el congelado de 2010 (−0,38), la prueba es EN_CONTRA.
- El veredicto pesa menos que su descripción: la mayor parte de estos meses son DESC+REP ya mirados.

Diagnóstico de mecanismo: sin grilla. Una regla de selección (la del pre-registro), un tamaño fijado de antemano y una sola agregación.
- Se publican todos los orígenes.
- Episodios: el rendimiento de cada diseño por año desde su diseño (año 1, 2, 3, …), promediado entre orígenes.

## Qué se simula
1. **Diseñar en el pasado.** En cada origen Y (1-ene de 2010 … 2026), EdgeLab sólo conoce los días DESC+REP anteriores a Y. Elige la cartera
   con la regla pre-registrada (fechado + P1 Top-10 por t, pesos iguales).
2. **Tamaño ex ante.** Se apunta al 10 % de volatilidad anual, con el desvío diario de esa misma cartera en sus últimos 756 días DESC+REP
   anteriores a Y. No se usa información posterior.
3. **Medir hasta hoy.** La cartera de cada origen se mantiene **congelada** desde Y hasta el 2026-09-30.
   - Cuenta todos los días DESC, REP y HOLDOUT, abiertos por la apertura de la familia.
   - Nunca el EMBARGO ni el TERMINAL (≥ 2026-10-01).
4. **Se publica por origen:**
   - meses;
   - Sharpe;
   - retorno anual a ese tamaño y retorno acumulado hasta hoy;
   - caída máxima;
   - % de años positivos;
   - lo mismo sólo en sus meses HOLDOUT.
5. **Comparación con el motor regenerado.** Desde cada origen, la cadena «regenerar cada 12 meses» hasta hoy, con el mismo tamaño ex ante
   en cada regeneración.
6. **Cartera para aplicar hoy.** La selección vigente es la del origen 2026, diseñada sólo con DESC+REP anteriores a 2026. Se publica con
   regla, activo, marco temporal y dirección. Hasta el próximo origen (2027-01-01) es la que dicta la regla pre-registrada.

## Cómo se lee (decidido antes)
- **Prueba contada:** serie mensual «diseños de al menos 1 año»: en cada mes, el promedio de las carteras congeladas diseñadas 12 o más
  meses antes.
  - **SIGUE_RINDIENDO:** t ≥ 1,645.
  - **NO_CONCLUYENTE:** 0 < t < 1,645, con IC y efecto mínimo detectable.
  - **DECAE:** media ≤ 0.
- **Descriptivo, no decide:**
  - la curva por antigüedad del diseño;
  - el congelado contra el regenerado;
  - los meses HOLDOUT por origen.
- Nada de esto cambia K, el protocolo, el universo, el tamaño ni la cadencia del pre-registro primario.

## Justificación económica
Si la ventaja del motor está en el proceso (elegir dónde rinden hoy reglas conocidas), un diseño viejo debería decaer y la regeneración
debería sostenerlo. Si está en las reglas elegidas, un diseño viejo debería seguir rindiendo. La diferencia dice si hay que operar el
motor con regeneración o si alcanza con una cartera fija.

## Cómo podría refutarse
- **DECAE** (media ≤ 0 en los diseños de al menos un año): las carteras diseñadas no sobreviven, y el motor sólo sirve regenerado. Si
  además el regenerado da ≤ 0 en los meses HOLDOUT, no sirve.
- **Los meses HOLDOUT por origen,** mayormente negativos: lo que rindió en DESC+REP era selección sobre datos ya mirados.
