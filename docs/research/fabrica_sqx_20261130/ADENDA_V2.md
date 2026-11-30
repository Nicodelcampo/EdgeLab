# FABRICA_SQX — adenda v2: catálogo ampliado a 71 familias y 440 estrategias, con las estrategias del documento del chat (2026-11-30)

Estado: PRE-REGISTRO (adenda) — EF3. Modifica [PREREGISTRO.md](PREREGISTRO.md) antes de generar nada. Ninguna operación se generó ni se
miró. **Pruebas:** +266, total 423 = 422 estrategias generadas (sin las 18 anclas, que ya existen) + 1 lectura REP de la canasta.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-11-30): «si no diseñaste las 100-200 es el momento. también incluí esas [`TODAS LAS ESTRATEGIAS DEL CHAT`]. la idea es
  tener una grandísima variedad y diversificación … en las de reglas ambiguas o valores desconocidos probá todas o varias opciones».

Cambio respecto a falla previa: el documento del chat trae reglas que EdgeLab ya refutó (F-PRERANGO-0812, F-REELS-20261108,
F-REELS-20261116-NO, F-IB-MADONNA-NO-DEFIENDE, F-ORB-EMA20-NQ-STOP-OPUESTO, F-HOBBIECODE-SUPERTREND-ORO, F-HOBBIECODE-GANN-HILO-ORO,
F-GAP-Y-RUPTURA-PREVIO-M1). Entran sólo como `medida_refutada` y **no cuentan para la prueba primaria**. Su réplica ya es conocida, así que
leerla otra vez no confirmaría nada. Se generan para que la canasta secundaria «todas» muestre cuánto aportan.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8, la misma del pre-registro (K27, K33/K34, K51, K55/K56, K58).

Potencia previa: la misma que el pre-registro (la prueba es la canasta en REP, ≈ 38 meses). Más familias nuevas aumentan la materia prima
de la selección, pero no los meses: el poder lo da el HOLDOUT A5 combinado con el forward (Stouffer), ya declarado.

Diagnóstico de mecanismo:
- 61 ideas: 46 nuevas, 9 variantes de algo medido y 6 refutadas; más 10 anclas.
- **En las reglas ambiguas** (sesión, stop, objetivo, filtro, sentido) la grilla prueba 2–3 opciones de cada dimensión dudosa. El resto
  queda en el valor base del creador (`fijos` en el catálogo). Así la grilla mide la meseta sin explotar.
- Número efectivo ≈ 61 mecanismos.

## Cambios respecto del pre-registro
- **Estado de cada estrategia** (`estado` en `config/fabrica_sqx/ideas.json`):
  - `nueva`: nunca medida;
  - `variante_de_medida`: el mecanismo ya se midió, la regla exacta no;
  - `medida_refutada`: en NO_REPETIR;
  - `ancla`: viva en EdgeLab.
- **Canasta primaria «nuevas»:** sólo `estado = nueva` (302 estrategias en 46 familias). Es la que decide en REP.
- **Canasta secundaria «todas»:** todo menos el placebo, descriptiva. Reemplaza a «con_anclas».
- **Placebo:** la misma regla de selección sobre los `NULO_*` de las estrategias nuevas.
- **Sin costo canónico (NG, familia G15):** se genera, pero no entra a la selección hasta que Nico apruebe su costo (`ingerir` la omite y lo
  informa). Los spreads estimados de CL, 6J, ZB y ZN siguen declarados como en el pre-registro.
- **Regla de selección sin cambios:** meseta, celda mediana, topes ≤ 2 por instrumento y ≤ 3 por arquetipo, K = 12, pesos 1/desvío. Los
  criterios de lectura y de refutación tampoco cambian.

Antecedentes:
- `python tools/antecedentes.py "fabrica de estrategias simples canasta seleccion simple" --familia META_SIMULADOR_EDGELAB_V2` (pre-registro).
- Cada estrategia refutada o variante cita su factor en el campo `antecedente` del catálogo.

## Justificación económica
- Cada familia tiene la suya en el catálogo (`justificacion_economica`).
- La del proceso es la del pre-registro: muchas primas chicas e independientes, seleccionadas con una regla simple y topes, se suman mejor
  que una sola. Más mecanismos distintos aumentan el N que de verdad diversifica.

## Cómo podría refutarse
Igual que en el pre-registro:
- la canasta «nuevas» con t ≤ 0 en REP;
- un placebo tan bueno como la canasta real en DESC;
- menos de 3 familias nuevas con meseta.

Además, si «todas» supera a «nuevas» sólo gracias a anclas y refutadas, el aporte de la fábrica es nulo: se declara.
