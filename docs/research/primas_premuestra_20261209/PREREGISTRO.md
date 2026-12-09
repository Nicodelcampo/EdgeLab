# PRIMAS_PREMUESTRA: la canasta de 5 primas en 2006-07 → 2010-12, meses DESC+REP que las fábricas nunca midieron (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO — EF4 (datos no usados para elegir: pre-muestra). Familia `PRIMAS_PREMUESTRA` (linaje: `PRIMAS_HOLDOUT_A6`, fábricas
de primas v1/v2/v4). **Pruebas:** 6 (canasta + 5 familias). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `python tools/primas_holdout_a6.py premuestra` (escribe `RESULTADO.json` en esta carpeta).
Autorización: Nico, 2026-12-09, «más estrategias rentables, más frecuencia … evitando tener que ir a forward»; corrida aprobada por el agente
(decisión del 2026-10-20). No abre ningún holdout.
Cambio respecto a falla previa: es evidencia de datos no usados sin forward ni holdout (pre-muestra), no un rescate ni una variante: las 5
reglas quedan exactamente como en `primas_holdout_a6_20261209`.

## Por qué estos datos no se usaron
Las tres fábricas (`fabrica_primas_prop`, `_v2`, `fabrica_frecuente_prop_v4`) cortan toda medición en `fecha_ini = 2011-01-01`
(`_sellar_a5`), y ningún RESULTADO de ellas cita 2006–2010. Los datos existen (ETF desde 2005-06, divisas desde 2005-05, HYG desde
2007-04, CME M1 de NT8 desde 2006). **Contaminación parcial declarada:** familias madre (`MACRO_RISK_PREMIA`, `MVC1`) se midieron 2006–2026
sobre los mismos ETF con mecanismos parecidos (crédito, tendencia), así que esta muestra no es virgen para el mecanismo: entra al libro como
`pre_muestra` con h 0,25 (como CM4 y OFI en spot).

## Qué se lee
- **Ventana:** meses DESC y REP de A5 entre 2006-07 y 2010-12. Los meses HOLDOUT y EMBARGO de esos años siguen sellados (no se leen).
- **Reglas:** las 5 de `tools/primas_holdout_a6.series_diarias` (roll ajustado por razón, 1x costos, exceso de caja), sin cambios.
- **Calentamiento:** cada familia entra desde su primer mes con retorno distinto de cero; la canasta es el promedio de las activas.
Pregunta 1: **primaria**, Sharpe de la canasta contra cero, α 0,05, una cola (`leer_familia`, q 0,05). Secundarias: cada familia con
≥ 12 meses, BH q 0,10 sobre las que entren. Meses no usados para elegir.
Pregunta 2: no aplica (primas por exposición; LECTURA-A1: la pregunta 1 decide).

## Potencia (antes de leer, con los números de DESC+REP 2011–2026 de `primas_holdout_a6_20261209/POTENCIA.json`)
Potencia previa: ≈ 40–45 meses; con la mitad del efecto de desarrollo (K27) potencia 0,27–0,29, con el efecto completo 0,66–0,70; MDE
≈ 1,36 de Sharpe. **Informativa:** no confirma ni refuta sola; alimenta la posterior.

## Cómo se usa (decidido antes)
- Libro de evidencia: `PRIMAS_CANASTA`, tipo `pre_muestra`, h 0,25, con el Sharpe y los meses de la canasta, cualquiera sea el signo.
- Cada familia sólo se publica; nunca se eligen familias por su número acá (la canasta es la de las 5).
- Si la canasta da ≤ 0 se publica igual y baja la posterior.

Antecedentes: «primas canasta» — `primas_holdout_a6_20261209/RESULTADO.md` (HOLDOUT 1,02), `fabrica_primas_prop*_20261206`,
`macro_risk_premia` (2006–2026), `vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json`.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §2 (A5: sólo DESC+REP), §3 (K66 exceso de caja, K68/K71 roll), §11 (dos preguntas).
Diagnóstico de mecanismo: sin grilla; 5 reglas fijas y una canasta de pesos iguales. Se publican Sharpe, t y mes de inicio por familia.
Frecuencia: posiciones diarias casi siempre activas; se compara por retorno por mes y % de meses positivos; sin variantes en competencia.

## Justificación económica
Las mismas primas con mecanismo documentado (rebalanceo de fin de mes y vísperas, estacionalidad de metales y energía, rotación por calidad
del crédito, momentum dual global, momentum de bonos y metales). Si son primas de riesgo, tienen que aparecer también antes de 2011, en un
período con crisis (2008) que la muestra de desarrollo no tiene.

## Cómo podría refutarse
Canasta con Sharpe ≤ 0 en los meses DESC+REP de 2006-07 → 2010-12: lo de 2011–2026 sería propio de ese período (por ejemplo, tasas cero
y compras del banco central) y la posterior de la canasta bajaría.
