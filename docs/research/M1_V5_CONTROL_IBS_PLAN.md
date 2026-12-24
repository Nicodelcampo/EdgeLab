# M1 V5: control real del buscador con IBS (plan previo a medir)

Estado: PLAN (2026-12-18), guardado antes de correr. Elegido por Nico: IBS como efecto real conocido.
Frecuencia: diaria (una operación IBS por señal; tenencia de 1 a 10 sesiones).
Lectura en dos preguntas: se completa en el resultado.

## Pregunta

En los mundos sintéticos, el buscador nuevo (`completo_ambos`: todo DESC para nominar más signo positivo en cada mitad) recupera 7 veces más ventajas que el actual (`base`: nominar en la primera mitad y replicar en la segunda). ¿Encuentra también una ventaja real que ya sabemos que existe?

## Control

- Regla congelada: IBS de `edgelab.generador_prior.forward_ideas_baratas.ops_ibs`, sin cambios.
  - Compra a las 15:55 NY si IBS < 0,10 y vende a las 15:55 del primer día con IBS > 0,5, con tope de 10 sesiones.
  - Medida en R por ATR20, neta de fricción canónica (`edgelab.costos`).
  - No opera ventanas con cambio de contrato (K68, `roll_nt8`).
- Familia de 5 columnas: IBS en ES, NQ, YM, RTY y EMD.
- Datos: meses DESC de A5 entre 2016 y 2025, leídos con `forma_m1.leer` (filtro DESC antes de pandas y huella SHA de cada archivo).
- Matriz: sesiones × 5; cada operación cuenta en su sesión de entrada. Las mitades se cortan por tiempo, en la sesión del medio.
- Buscadores:
  - `base`: elige con el nulo familiar de signos (máximo z, 399 sorteos, p ≤ 0,05) en la primera mitad y exige lo mismo para esa columna en la segunda.
  - `completo_ambos`: elige con el mismo nulo sobre todo el período y exige suma neta positiva en cada mitad.

## Qué cuenta como pasar

- Pasa si `completo_ambos` confirma alguna columna IBS. Se informa también qué hace `base`.
- Si `completo_ambos` no confirma, la mejora sintética queda en duda en el mercado real y no se propone llevar el buscador al embudo.

## Por qué no agrega pruebas

IBS ya está confirmado (pata IBS_US2 del Núcleo 3P). Su DESC ya fue leído: lote 6 de ideas baratas para ES, EMD, RTY y YM, y la regla original de NQ. Esto controla el buscador; no nomina una candidata ni decide la cartera. No se toca REP, HOLDOUT ni TERMINAL.

No se cambian regla, ventana, semillas ni umbrales después de ver resultados.
