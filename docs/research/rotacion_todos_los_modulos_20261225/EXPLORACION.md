# ¿Más módulos y más frecuencia hacen cobrar y rotar más rápido? (2026-12-25)

Estado: EXPLORACION, sólo días DESC (junio 2019 a julio 2026). Nada confirmado. 9 armados × 2 planes × 3 niveles de ventaja.

**Respuesta.** Sólo hasta cierto punto. Sumar V ayuda; sumar todo lo que gana algo empeora. Con más operaciones se queman más cuentas, pero cobran menos.

Una cuenta Lucid Flex 50K (agregado de consistencia 50 %), 1 micro por módulo, reserva de 500 USD, 12 meses. Neto medio en USD.

| Módulos en la misma cuenta | Ops/mes | Sharpe | Neto, ventaja medida | Neto, mitad | Pierde, mitad | Quemadas / cobran en 24 m, mitad | Neto sin ventaja |
|---|---:|---:|---:|---:|---:|---:|---:|
| R+Z | 5 | 2,50 | 2.548 | 606 | 0,50 | 3,6 / 1,1 | −224 |
| T+R+Z | 24 | 2,72 | 5.545 | 1.579 | 0,38 | 10,1 / 2,2 | −71 |
| **T+R+Z+V** | 40 | 2,82 | **6.833** | **2.046** | 0,40 | 11,6 / 2,4 | −7 |
| T+R+Z+V+A20 | 59 | 2,31 | 5.478 | 1.457 | 0,59 | 11,1 / 1,4 | −92 |
| los de arriba + N | 68 | 2,41 | 5.996 | 1.578 | 0,60 | 11,6 / 1,4 | −148 |
| los 12 que ganan neto | 246 | 2,13 | 2.843 | 328 | **0,86** | 10,2 / 0,5 | −369 |

Con dos cuentas (1.000 USD), a mitad de ventaja: T+R+Z en las dos da 3.160 y pierde 0,38; T+R+Z en una y V+A20+N en la otra da 2.604 y pierde 0,31 (mediana 1.662 contra 1.274).
En Flex 150K, con 1.300 USD de reserva, los 12 juntos dan 1.758 a mitad y pierden 0,57: más del doble de plata para casi lo mismo que T+R+Z+V en 50K con 500.

## Por qué
- **La velocidad de cobro la da la ganancia por mes contra el tamaño de la caída, no la cantidad de operaciones.** W opera 98 veces por mes y gana 4,58 USD por operación; T opera 19 y gana 45.
- Los módulos flojos suman sacudón. La cuenta de 50K aguanta 2.000 USD de caída y 1.200 por día: con 12 módulos a 1 micro se rompe antes de llegar al objetivo. No hay tamaño menor a 1 micro.
- Sin ventaja, más frecuencia no rescata nada: las nueve dan cero o pierden.

## Límites
- Las reglas las eligió el vendedor viendo estos años: por eso decide la columna de la mitad. V, además, casi no suma en el estudio de módulos (t 1,1 sobre T+R+Z): la diferencia entre 1.579 y 2.046 no está probada.
- O quedó afuera: pasa la noche. T, N y Q no están verificados contra el producto.
- Los que ganan se eligieron con estos mismos datos.
- El mínimo del día importa mucho: sumando los mínimos de cada módulo (todos a la vez), T+R+Z+V da 235 a mitad; mirando sólo el cierre, 3.671. Acá va el camino minuto a minuto.
- T+R+Z da más que en `canon_props_intradia_20261225` (1.164) porque allá el mínimo es la cota pesimista y el período es otro.

Sigue: si Lucid acepta el robot, T+R+Z primero; V en papel al lado, y sumarlo sólo si en papel gana. No usar los 12.
