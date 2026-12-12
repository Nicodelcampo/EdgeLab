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
- Tamaño: la cifra objetivo de ideas por tanda la deja el hilo de la cartera de ventajas débiles; hasta entonces, 6–10 ideas.

## Qué falta

- Escribir `tools/kaggle_lote_multiple.py` con la cabeza común del mapa de potencia (la misma que usan los lotes 4 y 5) y un registro de
  lectores; probarlo con señales plantadas como el lote 5.
- Armar la primera tanda con ideas del catálogo de mecanismos v5 y de `docs/research/literatura/` que no estén en NO_REPETIR.
