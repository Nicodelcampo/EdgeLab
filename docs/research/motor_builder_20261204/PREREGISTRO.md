# MOTOR_BUILDER: ¿el Builder de SQX genera reglas que le ganan al azar fuera de muestra? (pre-registro, 2026-12-04)

Estado: PRE-REGISTRO — EF4 (confirmación de un proceso), lectura en los meses **REP** de A5 de 2012-01 → 2026-09, que nadie miró para
ningún símbolo de esta campaña. Familia nueva `MOTOR_BUILDER` (padre `BUILDER_V2_VALIDACION`). **Pruebas:** 1 (combinada entre símbolos).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-04): «validar de manera correcta el motor como capaz de obtener señal por encima del azar», con volumen y
  diversidad. Datos: sesión local (SQX), tarea F de `docs/infra/HANDOFF_SESION_LOCAL_20261130.md`. Análisis: nube.

Cambio respecto a falla previa: BUILDER_V2_VALIDACION midió cada mecanismo como edge propio (0/14) y, en una adenda exploratoria, vio que
las estrategias reales le ganan a las de los nulos en 2012–2026 DESC (Sharpe neto mediano +0,13 contra −0,14). Esa comparación (a) se hizo
después de mirar, (b) tenía 1 corrida real contra 5 nulas, así que su mejor p posible era 1/6, y (c) usaba sólo las estrategias de las
firmas promovidas. Acá: la unidad es la corrida, ≥ 19 nulos por símbolo, todas las estrategias que el motor entrega, varios símbolos, y
lectura sólo en meses REP.

Antecedentes:
- `docs/research/builder_v2_validacion_20261203/RESULTADO.md` (incluida la adenda) y F-BUILDER-V2-EURUSD-FUERA-DE-MUESTRA.
- `tools/sqx_builder_v2.py` (configuración del Builder con techo 2011-12-30) y `tools/sqx_nulo.py` (serie sintética, modo semanas).
- `docs/research/metasimu_v2_holdout_20261129/RESULTADO.md`: otro «motor» (selección de estrategias) validado como proceso.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K34: costos canónicos de `edgelab/costos.py` (EURUSD → 6E, USDJPY → 6J estimado permitido, XAUUSD → GC, NQ_M1_dukas → NQ);
  costos de SQX en 0.
- K58: datos de SQX en EST+07 → Nueva York = −7 h; se verifica sin retornos (0 aperturas en el fin de semana) antes de leer.
- K28: no hay simulador nuevo: las operaciones las genera SQX y acá sólo se agregan.
- Meses DESC: ya mirados en EURUSD (por eso no se usan); HOLDOUT A5 y TERMINAL sin leer.

Potencia previa: la adenda dio, en DESC de EURUSD, una diferencia de ≈ 0,27 de Sharpe entre la mediana real y la de los nulos, y una
dispersión entre corridas nulas de ≈ 0,15 (medianas b1…b5: −0,04 a −0,41). En REP (≈ 2/7 de los días de DESC) el ruido por corrida sube
≈ 1,9×, a ≈ 0,28: una corrida real queda sobre el percentil 95 de sus nulos con probabilidad ≈ 0,4 por símbolo. Con 4 símbolos combinados
(Fisher) la potencia sube a ≈ 0,75. Con 20 nulos por símbolo el p más chico posible es 1/21 ≈ 0,048 por símbolo.

Diagnóstico de mecanismo: sin grilla; el motor es el proceso congelado de BUILDER_V2 (mismos bloques, misma búsqueda genética, mismo techo
2011-12-30, mismos filtros). Por corrida se reportan: estrategias entregadas, clústeres (ρ diaria ≤ 0,60 en 2009–2011), operaciones por
mes y correlación entre las canastas reales de distintos símbolos (diversidad). Episodios: Sharpe de la canasta real por año en REP.

## Qué es «el motor» (congelado)
- Builder de SQX con la configuración de `tools/sqx_builder_v2.py` (IS 2003-06-01 → 2008-12-31, OOS interno 2009-01-01 → 2011-12-30).
- Salida del motor: las **200 estrategias con mayor Sharpe OOS 2009–2011** del databank de la corrida (empates por nombre). Sin extractor
  de firmas: el extractor usa los nulos para promover y no puede formar parte de lo que se compara contra ellos.
- Corrida real: el símbolo real. Corrida nula: `python tools/sqx_nulo.py crear <SIMBOLO> H1 <semilla> --modo semanas`, el mismo Builder sobre
  la serie sintética.

## Símbolos (H1)
EURUSD (reutiliza la corrida real y las 5 nulas de BUILDER_V2; faltan 15 nulas), USDJPY, XAUUSD y NQ_M1_dukas (1 real + 20 nulas cada
uno). Un símbolo entra a la prueba sólo si tiene ≥ 19 corridas nulas completas; si al cerrar hay menos de 2 símbolos, la prueba se reporta
como incompleta y no se lee.

## Prueba
- Cada estrategia entregada (real o nula) se corre en el símbolo **real** 2003-06 → 2026-09-29 (SQX, costos 0, 1 lote) y se toma su serie
  diaria neta (fricción canónica) en los días hábiles **REP** de A5 entre 2012-01-01 y 2026-09-29.
- Estadístico de la corrida: mediana del Sharpe anualizado de sus 200 estrategias.
- Por símbolo: p = (1 + #{nulas ≥ real}) / (1 + #nulas).
- **Prueba única:** Fisher sobre los p de los símbolos incluidos; el motor tiene señal si p_Fisher ≤ 0,05.
- Descriptivo: canasta por corrida (representantes de clúster), su Sharpe en REP y la correlación entre las canastas reales de los símbolos.

## Cómo se lee
- **p_Fisher ≤ 0,05** → el motor genera reglas por encima del azar fuera de muestra: se puede usar como fuente de ideas, con su cartera
  armada por diversidad entre símbolos y no por cantidad de estrategias.
- **p_Fisher > 0,05** → no se confirma; con la potencia declarada, un nulo no lo mata si la diferencia real − nula es positiva en la
  mayoría de los símbolos (NO_CONCLUYENTE).
- Pase lo que pase: no se elige ninguna estrategia ni símbolo con estos resultados; el motor no se ajusta.

## Justificación económica
Un buscador genético sobre datos reales puede encontrar estructuras persistentes (momentum intradía, rupturas que barren órdenes stop,
estacionalidad horaria) que una serie sintética sin estructura de más de un mes no tiene. Si el motor sólo ajusta ruido, lo que entrega
sobre datos reales no debería rendir fuera de muestra más que lo que entrega sobre ruido.

## Cómo podría refutarse
- Las corridas reales caen dentro de la distribución de sus nulas en REP (p_Fisher alto, diferencias ≈ 0 o negativas).
- La ventaja real − nula aparece sólo en EURUSD (el símbolo donde se diseñó el proceso) y no en los otros tres.

## Adenda pre-lectura (2026-12-05, sin haber leído REP)
- `NQ_M1_dukas` no entra porque su histórico disponible en SQX comienza en `2012-01-19` (sin barras `2003–2011` para el `BUILDER_V2`). La prueba queda con **3 símbolos** (`EURUSD`, `USDJPY`, `XAUUSD`), cumpliendo la condición pre-registrada (`≥ 2` símbolos con `≥ 19` nulas).
- En `EURUSD`, las `20` corridas nulas se componen de `b1..b5` (reutilizadas de `BUILDER_V2`, según pre-registro) más `s6..s20` (modo `semanas`).

## Adenda pre-lectura #2 (2026-12-06, sin haber leído `REP` de ningún símbolo)
- Con autorización explícita del usuario (2026-12-06), la prueba única combinada de Fisher (`1` prueba ya registrada en `TRIAL_REGISTRY_GLOBAL.jsonl`) se cierra sobre los **2 símbolos completos (`EURUSD` `21/21` y `USDJPY` `21/21`, `8.400` estrategias `.sqx` y `8.400` CSVs)**, cumpliendo el mínimo pre-registrado (`>= 2` símbolos con `>= 19` nulas).
- `XAUUSD` queda excluido de esta prueba primaria por fallo de exportación de `BUILDER_V2_REAL` (`0/200` CSVs tras pico de RAM `10,1 GB`) y avance parcial en curso (`s2/20`); si luego se completa y re-exporta, se analizará como réplica independiente fuera de muestra sin alterar el veredicto de esta prueba.
- Conversión canónica de fricción por operación (`edgelab/costos.py`): `EURUSD` usa `costos.friccion_rt_puntos("6E") / 0,0001` (`≈ 2,080` pips); `USDJPY` usa `costos.friccion_rt_puntos("6J") * (openPrice ** 2) / 0,01` (dentro de `costos.estimados_permitidos`, ajustando recíprocamente por cotización spot de cada operación, regla `K69`), reportando además el bruto (`0` pips) junto al neto (`CM-BRUTO-ADEMAS-DE-NETO`).
