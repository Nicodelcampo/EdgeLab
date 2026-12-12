# Enmienda MULTIPLICIDAD-A1 (BORRADOR, sin firmar): un presupuesto de falsos para el proyecto entero (2026-12-11)

Estado: BORRADOR. No rige. Cambia cómo se lee un veredicto, así que sólo rige si Nico la firma.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

## Problema
LORD++ controla los falsos dentro de cada familia (`libro_lord.py`), pero cada familia nueva arranca con su propia riqueza α = 0,05.
El registro tiene 381 familias. Si π (fracción de familias con ventaja real) es ≤ 0,05, el FDR de una confirmación aislada con la
cadena estándar es ≥ 0,55 (PR 210, tabla de prior). El proyecto no tiene un número que diga cuántas confirmaciones falsas espera.

## Propuesta
1. Un libro LORD++ de familias (`LIBRO_LORD_FAMILIAS.json`) por encima de los libros por familia. Abrir la REP o el holdout de una
   familia gasta un paso del libro global; el nivel que recibe la familia es el mínimo entre su nivel propio y el global.
2. Riqueza inicial 0,05 para el proyecto entero desde la firma. Una confirmación devuelve riqueza (LORD++), así que acertar no
   encarece las siguientes.
3. El asignador de presupuesto calcula la potencia a ese nivel antes de gastar (ya implementado) y, si no alcanza, la clasifica `VALOR_ESPERADO` (no la descarta, MDE-A1).

## Qué no cambia
Gates G0–G5, holdout y sus aperturas ya hechas, costos, LECTURA-A1. Las familias ya confirmadas o leídas conservan su veredicto.

## Costo
Niveles más chicos → hace falta más N por familia. Con la regla de canastas de la misma clase y el mapa de potencia, eso se
compensa sumando mercados o historia, no bajando la exigencia.

## Cómo podría refutarse
Si en 12 meses de forward las confirmaciones con el nivel actual sostienen su efecto a la tasa que predice su potencia, el FDR
real es bajo y el libro global sólo cuesta potencia.
