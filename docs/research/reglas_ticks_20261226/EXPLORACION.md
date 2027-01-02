# Reglas nuevas nacidas de los ticks, con diez mercados juntos

Estado: EXPLORACION, sólo DESC. Nada nominado. Peso cero.
Frecuencia: no agrega operaciones; ninguna queda para operar.
Lectura en dos preguntas: ¿gana neto? Ninguna celda pasa el listón en ninguno de los tres grupos. ¿De dónde sale lo que parece ganar? Lo mejor de cada grupo es del tamaño que da el azar al buscar tanto.

Mercados: NQ, ES, YM, RTY, GC, 6E, 6J, 6B, ZB y MBT, 94 a 128 sesiones cada uno, ticks saneados y sin sesiones de cambio de contrato (`edgelab.sdk.ticks`). La extracción corrió en Kaggle en un cuaderno privado; la salida del NQ es idéntica a la calculada acá.

## Qué se miró
23 lógicas escritas antes de correr y 3 controles de precio, por 3 umbrales, 2 ventanas (Europa y NY) y 5 salidas: hasta 776 celdas por grupo. Placebo: las lecturas de otro día sobre el mismo precio, 40 veces. El listón es el mejor de toda la búsqueda.

| Grupo | Celdas con t > 1,96 | En el placebo | Mejor t | Listón | Pagan el costo |
|---|---|---|---|---|---|
| Los diez | 4,9 % | 4,5 % | 2,91 | 3,51 | 3 % |
| Índices | 7,1 % | 4,5 % | 3,02 | 3,66 | 39 % |
| Los otros seis | 5,5 % | 4,6 % | 3,26 | 3,51 | 3 % |

## Lo que más se acercó
**Índices, sesión de NY: cuando en la última hora costó menos mover el precio para un lado, después va para el otro.** A 30 minutos −0,028 y −0,047 ATR brutos con umbral de 90 y 95 %, contra 0,009 de costo; mismo signo en NQ, ES, YM y RTY, en las dos mitades y en las salidas de 15 a 120 minutos. Pero su t (3,0) es la mediana de lo que da el azar en la búsqueda, y en divisas, oro y bonos sale al revés o en cero. Queda anotada para volver a medirla tal cual cuando haya más sesiones de ticks; no para ajustarla.

Fuera de los índices el costo es varias veces lo que mueven estas lecturas.

Reproducir: `armar_kernel.py` arma el cuaderno de Kaggle y `reglas.py CARPETA 40` corre la búsqueda (un minuto).
