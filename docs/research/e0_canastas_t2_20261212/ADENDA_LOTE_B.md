# E0 por clase, lote B (yen y Europa) — adenda de implementación antes de correr (2026-12-12)

Estado: ADENDA DE MÉTODO al `PREREGISTRO.md` de esta carpeta. Escrita y committeada antes de correr el lote B sobre datos reales.
No cambia la regla, la decisión, la familia ni el número de pruebas (29, ya contadas en `IDEAS_BARATAS_T2`); sólo declara cómo se leen
los datos de yen y Europa, que el pre-registro dejaba para cuando existieran. Ninguna de estas elecciones se tomó mirando datos reales.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

## Fuentes (sólo filas DESC de A5, filtradas dentro del cuaderno)
| Mercado | Fuente | Reloj del archivo | Período |
|---|---|---|---|
| USDJPY | `nicolasbuttaro/edgelab-sqx-m1`, `USDJPY_M1_dukas-M1-.csv` | servidor (NY + 7 h), apertura del minuto | el del archivo |
| DAX | `nicolasbuttaro/edgelab-sqx-m1`, `DEUIDXEUR-M1-.csv` | UTC, apertura del minuto | el del archivo |
| EURJPY, GBPJPY, AUDJPY | salida del cuaderno `edgelab-m1-cruces-yen-hf` (PR 214), `m1/<SIM>_m1.parquet` | UTC (`ts_utc`), apertura del minuto | 2020-05 a 2026-02 |
| CAC | salida del cuaderno `edgelab-m1-indice-fra` (PR 214), `m1/FRAIDXEUR_m1.parquet`, columnas bid | UTC, apertura del minuto | 2016-01 a 2026-08 |

Los CSV se prefiltran por fecha (fechas DESC y el día anterior) antes de convertir precios; los parquet se leen con el filtro
`particion == "DESC"` de pyarrow y luego se verifica con `assert` que cada fecha operativa sea DESC. CHFJPY no está en `CLASES` de la
tanda 2, así que no se lee aunque el cuaderno lo haya bajado.

## Reloj y momentos del día
- Yen (mercado de 24 h, como los futuros del lote A): fecha operativa CME (+6 h, igual que `CC.fecha_operativa`) y los mismos
  momentos de Nueva York que el lote A (09:30, 14:00, 16:00 y el cierre del día).
- Europa (DAX, CAC): fecha y momentos locales (Europe/Berlin, Europe/Paris). La sesión de contado es 09:00–17:30 local; el resumen
  diario que usan las condiciones (o/h/l/c, rango, cierre) sale sólo de esa sesión, porque fuera de ella el índice de Dukascopy es un
  precio indicativo. Los cuatro puntos del panel son 09:00, 13:00 y 17:30 local y el último minuto del día local; una regla que entra en la
  apertura entra a las 09:00 local (las demás, en el último minuto del día local anterior) y la salida es a las 17:30 local del día k,
  como en el lote A. Las ventanas de 30 minutos del panel se aplican igual, trasladadas a la
  hora local (`edgelab/discovery/lectura_contado.py`, con tests).
- Un minuto ausente no se rellena: si el momento cae fuera de su ventana, ese día no tiene ese punto, como en el lote A.

## Costos (K33, declarados antes de medir)
`costos.py` no tiene componente medido para spot de yen ni índices de contado europeos. Se usan, como estimados declarados
(`costos.estimados_permitidos(MOTIVO_K33)`), las fricciones de ida y vuelta de la tanda 2 (`ideas_baratas_t1.py`, enmienda T2):
USDJPY 0,6e-4, EURJPY 1,2e-4, GBPJPY 1,8e-4, AUDJPY 1,6e-4 (fracción del precio), DAX 1,5 puntos y CAC 1,5 puntos. Las de yen se
pasan a puntos fijos con un precio típico declarado (USDJPY 150, EURJPY 165, GBPJPY 195, AUDJPY 98): 0,009, 0,0198, 0,0351 y
0,01568 yenes. No hay swap: la tenencia de 3 a 10 sesiones en spot de yen tiene costo de financiación que no se resta; si una
canasta de yen pasara, la REP lo restaría antes de leer (se declara acá para que no se agregue después de ver el resultado).

## Datos faltantes
- Un mercado sin datos al correr se omite de su canasta y se informa; una canasta sin ningún mercado con datos entra al BH con p = 1
  (pre-registro, §Decisión).
- Los cruces del yen sólo cubren 2020-05 a 2026-02: las canastas de yen tienen menos meses en esos contratos que en USDJPY. No se
  recorta USDJPY para igualar: la canasta es el conjunto de sus operaciones en todos los meses DESC con datos.
- Spot sin roll: el argumento `roll` de `ops_mercado` va vacío en el lote B.

## Qué no cambia
Reglas (`edgelab/discovery/e0_canastas.py`), E0 (`banco_tenencia.e0`, 2000 placebos, semilla 20261212 + orden), BH q 0,10 sobre las
29 con n ≥ 30, criterio de refutación y PREREGISTRO_REP.md sin leer la REP para lo que pase.
