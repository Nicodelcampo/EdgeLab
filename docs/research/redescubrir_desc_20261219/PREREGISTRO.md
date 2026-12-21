# Pre-registro: redescubrir_desc_20261219 (`REDESCUBRIR_M1`, `4272` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-19
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `memoria_activa`: NO_REPETIR=[ninguno directo]; nodos_invalidados=[ninguna].
Cambio respecto a falla previa: primera prueba o separación estricta respecto a descartes previos
Potencia previa: MDE80 aproximado para un contraste mensual fijo al 1 %: 3,17/sqrt(28) = 0,60 sd del mes; inferencia orientativa (manifiesto de Astra).

## Justificación económica y cómo podría refutarse

- **Justificación económica:** Redescubrimiento retrospectivo: ¿el generador V8 elige IBS/Franklin/inicio de mes entre 4272 condiciones anónimas M1 en ES/NQ/YM/RTY? Diseño DESC 2016-21, una lectura DESC 2022-25 (plan de Astra REDESCUBRIR_DESC_PLAN.md)
- **Cómo podría refutarse:** si en DESC o REP rinde neto <= 0, se anula bajo costo adverso o no supera su placebo de momento.

K68: excluye — saltos de empalme roll_nt8 excluidos en futuros NT8
Diagnóstico de mecanismo: búsqueda declarada — 4 relojes × 6 ternas × 89 máscaras V8 × 2 lados = 4272 hipótesis; top 5 por min(t neto, t exceso sobre exposición), ≥ 60 fechas activas en diseño.
Pregunta 1: en la lectura DESC 2022–25 (una vez, sólo los 5 elegidos), neto mensual > 0 con bootstrap mensual SDK 9999, BH 10 % y Holm 5 %, adverso positivo y ≥ 30 fechas.
Pregunta 2: exceso sobre exposición fija, lado invertido y placebo de momento (rotar la señal conjunta dentro de cada mes, 9999); máximo p de los cuatro, Holm sobre cinco. Controles de redescubrimiento (IBS cola <10 %, ruptura rango+VWAP 10:00, inicio de mes): rango en el ranking de diseño y Jaccard con el top 5.
Encaje: cuenta=intradia_prop; ops_mes=8; ops_rep=270; potencia_rep=0.8; bruto_sd=0.06

Nota de encaje: prueba de capacidad del motor, no candidata a cartera; nada se promueve desde aquí y REP no se lee. `ops_mes` = frecuencia esperada del control IBS (cola < 10 %, ≈ 2 días/mes × 4 índices); `ops_rep` = 34 meses REP × 8 (hipotético); `potencia_rep` = 0,8 por construcción al MDE80 declarado, no estimada con un t de DESC.
Frecuencia: ≥ 60 fechas activas en diseño (≈ 0,8/mes mínimo); reporte en pb por capital nocional por mes.

## Ejecución

- Código de Astra, sin modificar, corrido desde su worktree `astra-componentes` (no se copia a esta rama):
  - `edgelab/discovery/redescubrir.py` sha256 `aecc864f070ca267b36dfdec5d92b240267642c1c3fae0fb5f0a2686c19247da`
  - `docs/research/REDESCUBRIR_DESC_PLAN.md` sha256 `cb332ccf179b7a1de2cd32b6c3a6a332bfd938dc6749441eca6cc9cc9733744d`
  - `edgelab/discovery/forma_m1.py` sha256 `f63ac034f8f9eadb1ccb10e2938d8276adaa1322480e7d1820bb6777d9b0057b`
  - `edgelab/discovery/gramatica_v8.py` sha256 `d5594636058e22d51c231b1fc0f2d0a591deb81773690645dacd8aea4f2c8617`
- Fases: `python -m edgelab.discovery.redescubrir diseno`, luego `lectura` (la segunda exige la firma de la primera).
- Datos: `E:/EdgeLab-fabrica/data/m1nt8`, sólo días A5 DESC (el código aborta si aparece otro bloque). Sin REP, HOLDOUT ni TERMINAL.
- No es ciego: el autor conoce IBS, Franklin y calendario. Mide reconocimiento, no causalidad.
- Movimiento contra costo (09:31–15:55, ES, `python -m edgelab movimiento`): desvío 82,1 pb, costo 2,6 pb, bruto necesario 0,06 sd (HAY_LUGAR).
