# Enmienda MDE-A1: la potencia se planea antes de la confirmación y clasifica; no frena ni descarta (2026-12-12)

Estado: VIGENTE — APROBADA por Nico el 2026-12-12 en el chat del proyecto («Firmo. Adelante», 00:26 UTC), en respuesta al pedido de firmar
el cambio de la puerta MDE80. Ajustada el mismo día por su mensaje de las 00:38 UTC («La mayoría no tendrá potencia y eso lo
sabemos. Se puede ser rentable igual.»): la potencia clasifica, no descarta. Cambia cómo se lee una confirmación (semántica de validación); rige para lo que se congele desde esa fecha.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345` (no cambia: la puerta no está en el North Star).

- **Código:** `edgelab/research/analizar_tabla.py` (`potencia_replica`, `congelar`, `confirmar`, `regla_de`).
- **Test:** `tests/research/test_mde_a1.py`; `tests/research/test_tablas.py` actualizado.
- **Razonamiento y medición:** `docs/research/generador_ronda2_20261211/PUERTAS_RAPIDAS.md` y `RONDA2.md` (PR 211);
  banco plantado `docs/research/BANCO_PLANTADO_RESULTADOS_20261211.md` (PR 210).

## 1. El problema

`analizar_tabla.confirmar` marcaba `SIN_POTENCIA` toda celda con MDE80 > 0,1 R, **después** de ver la confirmación.

- El banco plantado (PR 210) mide que esa puerta rechaza la celda plantada en el 70–93 % de los mundos aunque el efecto sea 0,25 R:
  en pseudo-REP una celda tiene 70–160 operaciones y su MDE80 queda en 0,13–0,23 R. Cumplirla pide ≈ 600 operaciones en REP.
- Con la puerta, la potencia a 0,10 R es 0,16; sin ella, 0,38. El falso por familia sin la puerta es 0,061 en el peor caso (0,010 con
  ella) y 0,015 en el mundo realista (0 con ella).
- Un freno puesto después de mirar no ahorra la prueba: la confirmación ya se gastó. La potencia sirve cuando decide **si** gastarla.
- LECTURA-A1 (firmada 2026-12-08) ya dice que el MDE se publica y sólo separa `NO_GANA` de `NO_CONCLUYENTE`. Esta puerta quedaba de antes.

## 2. Regla

1. **Antes de congelar (plan).** Cada hipótesis declara `efecto_desarrollo` (R neto por operación en desarrollo), `sd_op` y
   `ops_confirmacion` (operaciones esperadas en la ventana de confirmación). `potencia_replica` supone la **mitad** del efecto de
   desarrollo, nunca menos que 0,10 R (descuenta la maldición del ganador), con α unilateral = q/k (el umbral más exigente de BH q 0,10
   con k hipótesis). La potencia **clasifica, no frena**: con 0,5 o más la hipótesis queda `plan_replica = CONFIRMABLE`; por debajo
   queda `SOLO_VALOR_ESPERADO`, se congela igual y su ruta es la cartera de ventajas débiles (se juzga por valor esperado neto
   después de costos, no por una confirmación que no puede ganar). Sumar mercados de la misma clase, más historia o más frecuencia
   sigue siendo la forma de pasarla a CONFIRMABLE. Sin esos campos queda `SIN_DECLARAR`. La puerta de costo sí sigue descartando.
2. **Al confirmar (lectura).** El MDE80 se publica y no veta.
   - `CONFIRMADA`: nominada por BH q 0,10, ≥ 4/5 sub-bloques positivos y R neto > 0 (igual que antes).
   - `SIN_POTENCIA`: menos de 30 sesiones (no hay muestra para leer nada).
   - Si el extremo alto del IC 90 % (R neto + 1,645·EE) queda bajo 0,10 R: `EN_CONTRA` con R neto ≤ 0, `NO_GANA` con R neto positivo.
   - `NO_CONCLUYENTE`: el resto.
3. **Holdout.** `tools/tablas.py holdout` ya exige su plan de potencia (≥ 0,8, K27) antes de abrir; no cambia. Su lectura usa la misma
   función, así que también publica el MDE80 sin veto.

## 3. Qué no cambia

- BH q 0,10, sub-bloques, una sola confirmación por congelado, el registro global, el holdout y su protocolo, los costos canónicos.
- **Las campañas congeladas antes del 2026-12-12 se leen con su regla** (`regla_de` mira la fecha del congelado: `cadena_2026`).
  Esta enmienda no reabre veredictos.
- MULTIPLICIDAD-A1 (presupuesto de falsos entre familias) sigue en borrador; esta enmienda no la toca.

## 4. Cómo podría refutarse

Si el banco plantado con REP real (acción 2/7 del plan de generadores) mide un falso por familia > 0,05 en el mundo realista sin la
puerta, se vuelve a exigir un MDE, pero como plan (más operaciones antes de congelar), no como veto después.
