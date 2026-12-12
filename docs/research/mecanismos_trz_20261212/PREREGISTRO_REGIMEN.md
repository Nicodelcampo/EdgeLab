# Lotes 9 y 10: lectura de régimen desde 2020 — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. Tres familias nuevas, hijas de las que leen la historia larga: `REGIMEN2020_PIEZAS` (16 pruebas, hija de
`MECANISMOS_PIEZAS`), `V_CURVA_REGIMEN2020` (14, hija de `V_CURVA_ESTABLE`) y `LOTE9_REGIMEN2020` (4, hija de `LOTE9_INTRADIA`). Etapa
EF2 (DESC). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/mecanismos-trz-20261212`. Código congelado: `tools/lote10_regimen.py` (VERSION `lote10_regimen_20261212`)
con sus tests (`tests/test_lote10_regimen.py`), committeado con este pre-registro.
Pedido: Nico, 2026-12-12 — «Ya llegamos a la conclusion de que no necesariamente un edge tiene que haber funcionado siempre» y «Es para
que lo tengas en cuenta no solo en esa, sino en las que correspondan». Cómo aplicarlo lo decido yo según el North Star y ATJ-24.
Momento: escrito mientras los dos cuadernos del lote 10 corren en Kaggle y antes de ver cualquier número suyo. Del lote 9 ya vi los
agregados de 2008–2026 (y de 2021 en T): esa lectura previa se declara acá y la ventana NO sale de esos números (ver abajo).

## Justificación económica
Un mecanismo puede pagar sólo cuando su costo en R es bajo frente al rango del mercado, o cuando la estructura del mercado lo habilita
(participación algorítmica, micros, horario extendido). En este repo eso está medido: la fricción relativa de NQ cayó de 0,045 a 0,006
del ATR (F-FRICCION-RELATIVA-REGIMEN) y T salta desde 2020 en NQ, ES y YM (F-T-REVISADO-EN-R). Una regla que pierde en 2008–2019 y gana
estable desde 2020 puede ser un edge vigente y operable: lo que importa al North Star es la expectativa neta de hoy, no la de 2010.

## Ventana y por qué esa
2020-01-01 a 2026-09-30, sólo meses DESC de A5 (46 meses). Fijada antes de mirar, por el quiebre medido de la fricción relativa y de T,
igual para todas las reglas y mercados (no una ventana por regla). No se busca el mejor punto de corte: eso es elegir por racha reciente,
que ya se midió que no le gana a la calidad estática (`regimen_corto_20261106/RESULTADO_HREG1_WALKFORWARD_20261107.md`,
F-DOS-MESES-TERCERO-SIN-GANANCIA). La lectura larga del lote 10 queda como estaba; esta es un segundo canal (ATJ-24: `total` y
`reciente`), no la reemplaza.

## Qué se mide
Sin simular de nuevo: desde las operaciones DESC que dejan los cuadernos (`OPS_LOTE10_piezas.csv.gz`, `OPS_LOTE10_v.csv.gz`,
`OPS_LOTE9_INTRADIA.csv`), filtradas a la ventana, con las mismas medidas del lote 10.
- `REGIMEN2020_PIEZAS`: SALIDA, STOP, SENAL_DIA y DIRECCION (definidas en `PREREGISTRO.md`) de R, Z, SOM y Franklin en NQ = 16. T no:
  ya se mide desde 2021-02-10, su lectura de siempre es de régimen. FILTRO no: las operaciones que el filtro saca no quedaron en el
  volcado (no medido, declarado).
- `V_CURVA_REGIMEN2020`: la curva mensual neta de V en los 14 mercados, dentro de la ventana = 14.
- `LOTE9_REGIMEN2020`: R en ES, R en YM, Z en ES y PRE_FOMC_INTRADIA (canasta de 4 micros) = 4. Las del lote 9 que se descartaron con
  historia larga. T en ES/YM ya era desde 2021 y salió por costo; la salida con el día de Franklin/T no es una regla que pueda ser edge.
- BH q 0,10 dentro de cada familia, sólo pruebas con n ≥ 30.
- Explicación (descriptiva, no es prueba): bruto y costo en R antes de 2020 y dentro de la ventana, para ver si cambió la señal o la
  fricción relativa.

## Criterio de edge de régimen (curvas: V y lote 9)
Las cinco a la vez, dentro de la ventana: nominada por BH; puerta de costo (bruto ≥ 2 × costo); años positivos ≥ 5 de 7 (años con ≥ 3
meses DESC); caída máxima ≤ 12 meses de media; R por mes sin el mejor mes > 0. En piezas: nominada por BH en la ventana.

## Regla de corte (para lo que pase a REP o forward)
Declarada ahora: monitor secuencial (`edgelab.funnel.secuencial.MonitorCandidato`) con futilidad a mu_util = 50 % del R por operación
del régimen (α 0,10) → se corta cuando la futilidad cruza; y corte duro si 12 meses seguidos de forward suman R < 0. Un edge de régimen
nunca sube de tamaño antes de EDGE_CONFIRMADO en forward.

## Cómo podría refutarse
- Ninguna nominada en ninguna familia: no hay edge de régimen en estas reglas con estos datos; queda la lectura larga.
- Nominada pero con la explicación «sólo bajó el costo y el bruto no cambió»: es fricción relativa, sigue siendo operable si pasa la
  puerta, pero no es una señal nueva; se registra así.
- Pasa el criterio pero falla REP en los meses REP más recientes sin usar (2020–2026): no hay régimen, era ruido de la ventana.

## Qué sigue
Una curva que cumple las cinco condiciones va a REP en meses REP 2020–2026 con su propio pre-registro y la regla de corte de arriba.
Una pieza nominada en régimen entra al paso 2 (transferencia) junto con las de la historia larga, marcada como de régimen.

Antecedentes: `python tools/antecedentes.py "edge de régimen reciente desde 2020 fricción relativa"`: F-FRICCION-RELATIVA-REGIMEN y
F-T-REVISADO-EN-R (PISTA_VIVA: el quiebre de 2020 que fija la ventana), F-A20-DESDE-2017 (EN_SEGUIMIENTO: el precedente de una meseta
sólo desde un quiebre, que fue a forward con vigilancia), F-DOS-MESES-TERCERO-SIN-GANANCIA (NO_REPETIR: elegir por la curva reciente),
F-STOP-GRANDE-FRENTE-A-FRICCION y F-FUNDEDSYNC-CAPA2-Y-VEREDICTO (PALANCA_DE_DISENO).
Cambio respecto a falla previa: una sola ventana fija para todo, declarada por evidencia anterior, sin elegir regla por su racha.

Potencia previa: 46 meses DESC en la ventana. Desvío ≈ 1 R por operación: R ≈ 140 operaciones → MDE80 ≈ 0,24 R; Z ≈ 90 → 0,30; SOM ≈
500 → 0,13; Franklin ≈ 370 → 0,15; lote 9 R en ES ≈ 95 → 0,29, PRE_FOMC ≈ 80 eventos → 0,31. V: MDE80 de la media mensual ≈ 2,5 × desvío
mensual / √46 ≈ 0,37 desvíos mensuales. Casi todo queda SOLO_VALOR_ESPERADO (MDE-A1): la potencia clasifica, no descarta; la que pase
sigue a REP.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC; las operaciones ya vienen filtradas en Kaggle y el código corta si hay
una sesión posterior al 2026-09-30), §3 (fricción propia de cada mercado, la misma del lote 10 y del lote 9), K68 (empalmes ya
excluidos en las operaciones de origen).
- K68: excluye — hereda la exclusión de empalmes de los lotes 9 y 10; no agrega operaciones.

Diagnóstico de mecanismo: no aplica — sin perillas ni grilla; un solo corte de fechas fijo para todas las pruebas. Episodios por mes
y dependencia del mejor mes van en el resultado.

Frecuencia: la de cada regla en su lote (V hasta 3 por día y mercado; R ≈ 3 por mes, Z ≈ 2, SOM ≈ 11, Franklin ≈ 8; lote 9 R ≈ 2 por
mercado, pre-FOMC 8 eventos por año). No se cambia; se compara en R neto por mes contra la canasta en papel (T + R + Z en NQ).

Pregunta 1: ¿gana en el régimen? curva neta mensual en 2020–2026 DESC, BH q 0,10 por familia, y el criterio de cinco condiciones.
Pregunta 2: ¿de dónde? placebo de fechas y dirección (las piezas), y la explicación bruto/costo antes y dentro de la ventana.
