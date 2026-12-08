# Resultado — Ortogonalidad de mesetas amplias: misma regla, distintos parámetros, como canasta descorrelacionada

Estado: VIGENTE — corrida pre-registrada (`PREREGISTRO.md`). Datos: 105 cubos de régimen (`data/cubos_regimen/x`, R neto por
operación), partición A3: DESC 2025-08-05 → 2026-03-31, REP 2026-04-01 → 2026-09-30. Ningún holdout leído.

Fecha: 2026-12-08 · Herramienta: `tools/ortogonalidad_mesetas.py` · Datos: `RESULTADOS.json`

## Veredicto

**La descorrelación entre variantes de una misma regla es real, persiste y reduce un poco la pérdida por día, pero no convierte una
meseta en rentabilidad: en REP todas las canastas pierden, porque las mesetas de estas grillas no tenían ventaja fuera de muestra.**
Las tres pruebas pre-registradas (en Sharpe) no se cumplen; la lectura en Sharpe exagera la desventaja de las canastas (ver 3).

> Corrección del 2026-12-08 (revisión de sesgo pedida por Nico, `docs/research/REVISION_SESGO_20261208.md`): la primera versión decía
> que las canastas descorrelacionadas «rinden peor» que la mejor celda y que la descorrelación «amplifica el sobreajuste». Con media
> negativa, bajar la varianza hace el Sharpe más negativo aunque se pierda menos: por día, B2 pierde −0,023 y B3 −0,022 contra −0,027 de
> B0. Las pruebas P1 y P3 en Sharpe quedan como se pre-registraron, pero no prueban que diversificar empeore.

1. **La descorrelación sí se sostiene fuera de muestra.**
   - Pares de variantes con eventos disjuntos: correlación mediana 0,04 en DESC y 0,02 en REP. El 97 % de los pares con |corr| ≤ 0,45
     en DESC sigue así en REP (Spearman DESC→REP 0,51).
   - Pares solapados: 0,48 → 0,40.
   - «Misma entrada, otra salida»: 0,87 → 0,86. Cambiar la salida no diversifica; sólo cambiar qué eventos se toman.
2. **Pero la rentabilidad no se traslada.** Sharpe REP promedio por familia (37 familias con meseta):

   | Canasta | Qué es | Sharpe DESC (mediana) | Sharpe REP (media por familia, t) | R por día REP |
   |---|---|---:|---:|---:|
   | B0 | la mejor celda sola | 2,93 | −0,64 (t −2,90) | −0,023 |
   | B1 | toda la meseta (≤ 200 celdas) | 4,14 | −1,81 (t −5,74) | −0,025 |
   | B2 | hasta 5 variantes con |corr| ≤ 0,45 | 4,60 | −1,13 (t −4,09) | −0,020 |
   | B3 | como B2 con eventos disjuntos | 4,52 | −1,27 (t −4,50) | −0,017 |

   - P1 (B2 > B0): −0,49 de Sharpe, t −1,83, p 0,97. **En contra.**
   - P2 (B2 > canastas al azar de la misma meseta): +0,07, t 0,42, p 0,34. **Elegir por descorrelación no agrega nada.**
   - P3 (B3 > B2): −0,22, t −1,23, p 0,89. **En contra.**
   - MDE con potencia 0,8: 0,67, 0,41 y 0,44 de Sharpe. P1 y P3 apuntan en la dirección opuesta, no son nulos sin potencia.
3. **El Sharpe DESC de la canasta es engañoso, no dañino.** El Sharpe que predice la correlación DESC para B2 (mediana 4,7) cae a −1,0
   en REP porque la media de las celdas elegidas cae de positiva a negativa; la canasta no lo causa. En R por día, la diversificación hace
   lo esperable: B0 −0,027, B1 −0,026, B2 −0,023, B3 −0,022 (B2 pierde menos que B0 en 48 % de los cubos: una moneda, sin daño).
4. **La meseta es apenas mejor que el resto:** el 35 % de sus celdas son positivas en REP contra el 26 % de todas las elegibles.

Diagnóstico de grilla: 105 cubos de 47 familias; 60 cubos (37 familias) con meseta (≥ 5 celdas con R/op > 0 y t diario ≥ 1 en DESC,
tope 200). Número efectivo de variantes en la meseta, mediana 5,4. Unidad de inferencia: la familia.

Episodios: REP es un solo bloque de 6 meses, así que no hay sub-períodos para leer. Por cubo, B2 es positiva en REP en 19 de 60 (32 %) y
supera a B0 en 22 de 60 (37 %). Las positivas más altas (U1-YM-GRILLA-R 2,6; ASIA-CFD-NQ-R 2,4; OVERNIGHT-INV-ES-R 1,7) son casos
sueltos, sin patrón de familia.

## Qué cambia

- **Pregunta de Nico («¿se pueden aprovechar como estrategias decorrelacionadas las mismas reglas con distintos parámetros?»):**
  como diversificación de riesgo, sí: variantes que toman eventos distintos quedan descorrelacionadas fuera de muestra y bajan un poco la
  pérdida diaria. Como fuente de rentabilidad, no: si la regla no tiene ventaja, cinco versiones descorrelacionadas pierden casi igual. Es la misma lección que
  `firma_regimen_generador_20261208`: la rentabilidad la pone la materia prima, no la construcción de la canasta.
- **Dónde sí sirve:** sobre una regla con ventaja confirmada (Carril 2, OFI, CM4) se pueden sumar variantes con eventos disjuntos para
  aumentar N y bajar el riesgo. Cada variante se pre-registra y se confirma aparte; la descorrelación no reemplaza esa confirmación.
- **No sirve:** cambiar sólo la salida (correlación 0,87) ni elegir la canasta por Sharpe DESC combinado.
- **Alcance:** grillas de los cubos de régimen (intradía de futuros y CFD, 2025-08 → 2026-09, partición A3). No dice nada de mesetas en
  muestras largas de 18 años (A5) ni de reglas con ventaja ya confirmada.
