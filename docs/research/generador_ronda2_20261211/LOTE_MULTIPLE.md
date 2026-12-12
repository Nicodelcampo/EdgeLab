# Lotes múltiples: muchas ideas baratas por sesión de Kaggle (diseño, 2026-12-12)

Estado: PROPUESTO (diseño; ninguna prueba se cuenta con este documento).

## Por qué

1. **El cuello de botella es la sesión de Kaggle, no el cómputo.** Los lotes 4 y 5 tardan 1–3 minutos de CPU, pero cada uno ocupa
   una de las 5 sesiones de la cuenta principal y el 2026-12-12 el lote 5 esperó con las 5 ocupadas. Leer el M1 DESC es lo caro de cada
   corrida y es igual para todas las ideas.
2. **Lo que rinde es la cantidad de ideas reales por tanda** (hilo de la cartera de ventajas débiles, PRs 219 y 221): la puerta de costo
   y el efecto publicado encogido descartan casi gratis las falsas, así que conviene probar muchas ideas baratas y poco correlacionadas
   (distintos mercados, horarios y frecuencias) antes que pocas caras.

## Cómo

- Un solo script por tanda: carga una vez las series DESC que piden las ideas y corre k lectores, cada uno con su regla congelada, su
  canasta y su Pregunta 1 y 2 (LECTURA-A1). Cada idea sigue teniendo su pre-registro, su familia y su conteo en el registro global
  antes de correr; el lote sólo comparte la lectura de datos.
- Multiplicidad dentro de la tanda: BH q 0,10 sobre los p de las k ideas además de la lectura por idea, y el número de ideas de la
  tanda entra en `MULTIPLICIDAD-A1` si Nico la firma.
- Cada idea pasa antes por el asignador con el efecto publicado encogido (aviso del PR 217) y el costo con el desvío medido: lo que no
  llega a `CORRER` o `VALOR_ESPERADO` no entra a la tanda.
- Correlación: el asignador rechaza dentro de una tanda dos ideas del mismo mercado y la misma ventana horaria; se prefiere una por
  clase de activo y por franja (sesión asiática, europea, apertura de NY, cierre, mensual).
- Tamaño: el hilo de la cartera de ventajas débiles fijó ≈ 84 ideas por tanda (con 1 de cada 40 real, para ≈ 0,35 R/mes neto en el
  banco). El hilo «Releer fuentes y materia prima» arma la lista de 80–100 candidatas baratas; la tanda se arma con lo que deje en el PR 211.

## Herramienta (2026-12-12)

`tools/kaggle_lote_multiple.py` (pruebas: `tests/research/test_lote_multiple.py`):

- `validar IDEAS.json`: campos, mercado del dataset, condición del catálogo, causalidad (la entrada no puede ser anterior al reloj en que
  se conoce la condición), duplicados y reglas que sólo cambian la dirección.
- `criba IDEAS.json`: efecto publicado × 0,42 contra 2 × costo ida y vuelta en desvíos diarios. Mientras no haya tabla medida, usa
  `VOL_REFERENCIA.json` (declarada y conservadora; con ES da 0,049 desvíos contra 0,053 medidos en el lote 4). Cada tanda imprime la
  tabla medida (`mercados`: precio y desvío medianos) y la reemplaza.
- `armar IDEAS.json > lote.py`: un script de Kaggle que lee una vez el M1 DESC de los mercados usados, arma una fila por sesión con el
  precio a cada reloj NY pedido, calcula 24 condiciones causales (día de la semana, fin de mes, extremos y rachas de la sesión previa,
  NR7, expansión, máximos y mínimos de 10, distancia a la media, apertura fuera del rango previo, hueco, noche estrecha, signo de la
  noche) y lee cada idea: eventos, bruto, costo, R/mes neto, p por bootstrap, Sharpe con IC 90 %, MDE80, lectura LECTURA-A1, la misma
  ventana todos los días y el valor de la condición contra etiquetas permutadas por año. Cierra con BH q 0,10 sobre las k ideas, N
  efectivo de la tanda y la canasta a igual peso.
- Salida: el resumen entre RES_INICIO y RES_FIN (con la serie mensual de cada idea) y `lote_eventos.json` con el R neto y el día
  de cada operación, que es la entrada de `cartera_debil_uso.armar_cartera` (PR 221): la cartera débil decide por valor esperado con
  el π de cada idea y sólo deja afuera COSTO_ALTO.
- Unidad: desvío diario (retorno de la idea / desvío de las 20 sesiones previas), la R de estas reglas sin stop.
- K68: un evento cuya tenencia cruza la reapertura de una sesión con roll se descarta.
- Pruebas: señal plantada (lunes de ES, 0,3 desvíos) nominada sola por BH entre cinco ideas; causalidad por prefijo (cambiar los
  precios posteriores a las 09:30 de una sesión no cambia ninguna condición de esa sesión; la prueba atrapa una fuga plantada).

## Qué falta

- Armar la primera tanda (≈ 84 ideas) con la lista del hilo de materia prima, pasarla por `criba`, pre-registrarla y contarla en el
  registro global (una prueba por idea) antes de correr.
