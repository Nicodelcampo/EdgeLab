# Enmienda HOLDOUT-A6: aperturas del holdout más permisivas, con el costo cobrado en α y en peso de la evidencia (2026-12-09)

Estado: VIGENTE — FIRMADA por Nico el 2026-12-09 («Firmo HOLDOUT-A6, dale con la relectura y las primas»). Cambia el protocolo de apertura
del holdout (decisión humana). North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

Pedido de Nico (2026-12-09): «aunque es lo recomendable no puedo esperar forward así que hay que validar lo más posible con lo que tenemos»
y «quizás esa regla de 1 apertura es demasiado estricta por la situación en la que estamos, y se podría hacer un poco más permisiva sin
arriesgar tanta rigurosidad».

## 1. Qué protege la regla actual y qué cuesta

- **Una apertura por familia** protege contra elegir por el holdout: abrir, ver, ajustar, volver a abrir hasta que «dé».
- **Potencia ≥ 0,8 (E8/K27)** protege contra gastar la única apertura en una lectura que no decide nada.
- **El costo que pagamos hoy:**
  - una corrección de integridad posterior a la apertura (K69, K70) deja la familia sin forma de medirse en datos no usados;
  - las lecturas de potencia baja quedan prohibidas aunque, en el libro bayesiano (`vias_rentabilidad`, `edges_probables`), 51 meses
    limpios informan aunque no alcancen para decidir solos;
  - mecanismos parecidos que podrían combinarse se abren de a uno, sin potencia, o no se abren.

## 2. Propuesta (tres permisos, cada uno con su costo)

### A6-1. Relectura por integridad (hasta 2 relecturas por familia)
- Se permite volver a leer el holdout de una familia **sólo** si la versión nueva se define por una corrección de integridad registrada en
  `config/errores_afectados.json` (un K con la familia afectada) **antes** de leer, y la corrección no depende de nada visto en el holdout.
- **Costo en α:** la i-ésima lectura de la familia se prueba a α / 2^(i−1) (0,05 → 0,025 → 0,0125) y reserva su nivel en el libro LORD++.
- **Costo en peso:** en el libro de evidencia, una relectura entra con `h` + 0,15 por cada lectura anterior (la misma penalización que ya
  tiene el holdout frente al forward).
- Nunca se elige entre versiones por su resultado en el holdout: se opera la versión corregida, sea cual sea su número.

### A6-2. Lectura informativa sin potencia (sin decisión binaria)
- Se permite abrir con potencia < 0,8 si el pre-registro declara que la lectura **sólo alimenta la posterior del libro de evidencia**
  (Sharpe y meses), sin veredicto CONFIRMA/REFUTA ni cambio de tamaño por sí sola.
- Cuenta como la apertura de la familia (A6-1 rige para las siguientes).
- La potencia y el MDE se publican igual (K42).

### A6-3. Apertura combinada de familias del mismo mecanismo
- Varias familias con el mismo prior económico pueden abrirse juntas con **una prueba combinada** (Stouffer de las t o cartera de pesos
  iguales, declarado antes), si la potencia COMBINADA es ≥ 0,8.
- Las familias individuales se reportan con BH q 0,10 dentro del grupo; ninguna se promueve sola con potencia < 0,8.
- Consume la apertura de cada familia del grupo.

## 3. Qué no cambia
- El TERMINAL (≥ 2026-10-01) sigue siendo vigilancia y tamaño; lo lee sólo el runner pre-registrado.
- Registro de la apertura antes de leer (`holdout_ventanas.registrar_apertura`), regla congelada, sólo datos del holdout, auditoría.
- Prohibido usar el holdout para elegir dirección, parámetros, costos o candidatos.

## 4. Qué se activa al firmar
1. `holdout_ventanas.registrar_apertura` acepta `motivo="integridad:K<n>"` (exige el K en `errores_afectados.json` con la familia) y
   numera la lectura; `plan_potencia` usa α / 2^(i−1).
2. `registrar_apertura(..., informativa=True)` acepta un plan sin potencia y marca la lectura como «sólo posterior».
3. `registrar_apertura_combinada(familias, plan)` para A6-3.
4. `vias_rentabilidad.posterior` suma `h` por relectura.
5. Tests en `tests/research/test_holdout_a6.py`.

## 5. Primer uso previsto (si se firma)
- **Motor V3-C** (A6-1 por K69/K70, y A6-2): 51 meses de HOLDOUT A5, potencia 0,12. Sólo posterior, a α 0,025.
- **Fábrica de primas** (A6-3): las 5 familias que pasaron el tamiz, cartera de pesos iguales. Ninguna se abrió todavía. Se abre si la
  potencia combinada llega a 0,8; si no, se abre por A6-2.

## 6. Cómo podría refutarse
Si en 12 meses de forward las familias leídas con A6 rinden en promedio menos que las que esperaron al forward, o si la tasa de
«confirmaciones» por relectura supera a la de primeras lecturas sin que el forward las acompañe, los permisos están dejando pasar
selección y se vuelve a una apertura por familia.
