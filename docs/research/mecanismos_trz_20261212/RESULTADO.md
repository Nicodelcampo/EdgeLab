# Lote 10: de qué pieza sale la ganancia de T, R, Z, SOM y Franklin, V por mercado, y lectura de régimen desde 2020 — resultado (2026-12-12)

Estado: RESULTADO EF2 (DESC). Familias `MECANISMOS_PIEZAS` (25 pruebas), `V_CURVA_ESTABLE` (14), `REGIMEN2020_PIEZAS` (16),
`V_CURVA_REGIMEN2020` (14) y `LOTE9_REGIMEN2020` (4), todas contadas en el registro global antes de correr.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pre-registros: `PREREGISTRO.md` (piezas y V) y `PREREGISTRO_REGIMEN.md` (régimen desde 2020, escrito antes de ver el lote 10).
Procedencia: piezas y V corrieron en Kaggle (cuenta principal) con el commit `dc8fccdd83ce809e3778469924e54229b163c60b`
(`edgelab-lote10-piezas-desc`, 3.118 s; `edgelab-lote10-v-desc`, 2.802 s). El commit `ff4c994d9` sólo mueve `_sim_velas` en línea
(K28) sin cambio de cálculo. La lectura de régimen corrió en `edgelab-lote10-regimen-desc` con el commit
`8486868e8b991f106cb136d73567acae37d6b42d`, leyendo dentro de Kaggle las tablas de operaciones DESC de los cuadernos de los lotes 9 y 10
(sha256 de entrada en el log: piezas `19ecc297…`, V `b85f27fc…`, lote 9 `25d7b323…`); ninguna tabla de operaciones se bajó a la nube de
Duet. El texto de ese cuaderno es el que genera `lote10_regimen.kernel` sin la rama de verificación de script generado, que estaba
inactiva (`GENERADO_MD5 = None`). Sólo días DESC de A5; nada desde la sesión del 2026-10-01.
Archivos: `RESULTADO_LOTE10_piezas.json`, `RESULTADO_LOTE10_v.json`, `RESULTADO_LOTE10_REGIMEN.json`.

## Lectura en dos preguntas

Lectura en dos preguntas: (1) ¿gana? T, R y Z ganan neto en DESC en NQ; SOM apenas (+0,023 R/op); Franklin no (la fricción se come el
bruto). V no tiene curva estable en ningún mercado, ni en toda la historia ni desde 2020. (2) ¿de dónde? En R y T la ganancia sale del
LADO (la señal acierta ese día y supera a estar comprado en la misma ventana); en Z sale de la SALIDA de fábrica; el stop no agrega en
ninguna de las cinco. Lo que se puede llevar a otras reglas y activos es el lado de R (y en menor medida el de T y SOM), no el stop.

## Piezas (familia MECANISMOS_PIEZAS, DESC 2008–2026; T desde 2021-02-10, Z desde 2018)

Diferencias pareadas en R del riesgo inicial, error agrupado por mes. BH q 0,10 sobre 23 pruebas con n ≥ 30 (el FILTRO de Z y el de
Franklin quedan fuera por n: 18 y 1 excluidas). Nominadas: R DIRECCION, R FILTRO, R SALIDA, R SENAL_DIA, SOM FILTRO, SOM SENAL_DIA,
T DIRECCION, Z SALIDA.

| Estrategia | ops | neto/op | SALIDA | STOP | SENAL_DIA (placebo de fecha) | DIRECCION | FILTRO |
|---|---|---|---|---|---|---|---|
| T NQ | 704 | +0,153 | +0,025 (t 0,97) | −0,033 (t −0,72) | +0,188 (t 1,79) | **+0,197 (t 2,16)** | −0,117 (t −1,33) |
| R NQ | 365 | +0,293 | −0,001 (t −2,66)¹ | −0,018 (t −0,22) | **+0,473 (t 2,43)** | **+0,524 (t 3,00)** | **+0,383 (t 2,48)** |
| Z NQ | 126 | +0,210 | **+0,308 (t 3,62)** | −0,118 (t −1,08) | +0,147 (t 0,63) | +0,020 (t 0,09) | +0,416 (n 18, fuera) |
| SOM NQ | 2.379 | +0,023 | +0,006 (t 0,50) | −0,002 (t −0,24) | **+0,103 (t 3,18)** | +0,052 (t 1,50) | **−0,074 (t −2,40)**² |
| Franklin NQ | 1.142 | −0,008 | −0,008 (t −0,34) | −0,029 (t −0,71) | +0,131 (t 1,61) | +0,035 (t 0,53) | (n 1, fuera) |

¹ R SALIDA queda nominada pero vale −0,001 R por operación: la salida de fábrica de R y el cierre de las 16:00 son casi la misma
operación (error estándar 0,0004). Es significancia sin valor económico; no carga.
² SOM FILTRO nominada con signo negativo: el trailing a la EMA120 rinde 0,074 R/op MENOS que la misma entrada sostenida sin trailing
hasta el viernes 15:55 (pareada, 2.175 pares). Es una pista de diseño para SOM, elegida después de mirar: va a REP con pre-registro
propio antes de cambiar nada.

Lo que dice cada pieza:
- **Lado (SENAL_DIA y DIRECCION):** carga en R (las dos nominadas, ≈ +0,5 R/op) y en T (DIRECCION +0,20; el placebo de fechas
  +0,19 con t 1,79 no llega). En SOM el placebo de fechas carga (+0,10) pero el lado contra estar comprado no (+0,05, t 1,50). Es el
  mecanismo genérico del lote: la señal acierta el día, no la hora.
- **Stop:** no agrega en ninguna (todas entre −0,12 y −0,002, ninguna nominada; MDE80 0,03 en SOM, 0,11–0,13 en T y Franklin). En estas
  reglas el stop sirve para fijar el riesgo y la R, no para ganar.
- **Salida:** carga sólo en Z (+0,31 R/op), y es propia de esa regla (por el criterio pre-registrado, no se transfiere como mecanismo).
- **Filtro de R (VWAP 2,5 ATR):** carga (+0,38 R/op contra las que saca), propio de R.
- **Franklin:** ninguna pieza carga y el neto es ≈ 0 (costo 0,104 R/op contra bruto 0,096). Su bruto viene más de estar en la ventana
  (LARGO +0,098) que del lado.

MDE80 de las piezas no nominadas (≈ 2,8 × error estándar): T SALIDA 0,07, STOP 0,13, SENAL_DIA 0,30; Z STOP 0,31, SENAL_DIA 0,65,
DIRECCION 0,59; SOM SALIDA 0,03, STOP 0,03, DIRECCION 0,10; Franklin SALIDA 0,06, STOP 0,11, SENAL_DIA 0,23, DIRECCION 0,19. Las de Z
casi no tienen potencia (SOLO_VALOR_ESPERADO por MDE-A1): no se declaran nulas.

## V por mercado (familia V_CURVA_ESTABLE, DESC 2008–2026, 130 meses)

BH q 0,10 sobre 14 no nomina ningún mercado; ninguno cumple las cuatro condiciones. V opera sólo compras en los 14.

| Mercado | R/mes | t mensual | puerta de costo | nota |
|---|---|---|---|---|
| NQ (calibración) | +0,24 | 1,69 | no, al límite (bruto 0,041, costo 0,020) | años + 53 %, caída de 43 meses |
| SI | +0,19 | 0,22 | no (costo estimado) | 1 de 19 años positivo |
| ES | −0,06 | −0,51 | no | |
| RTY | −0,10 | −0,74 | no | |
| CL | −0,46 | −2,09 | no | |
| YM, EMD, GC, HG | −0,29 a −0,81 | | no | |
| 6E, 6B, NG, ZB | −0,75 a −1,83 | | no | |
| ZN | −3,48 | | no | costo 0,27 R/op (estimado) |

Fuera de NQ, V no tiene curva estable en ningún mercado: queda como regla del Nasdaq y no se lleva (condición de refutación del
pre-registro cumplida).

## Lectura de régimen desde 2020 (PREREGISTRO_REGIMEN.md, 46 meses DESC)

Criterio de Nico del 2026-12-12: un edge no tiene que haber funcionado siempre. Se leyó todo con una sola ventana fija para todos
(2020-01 a 2026-09, elegida por el quiebre de fricción/ATR y el salto de T de 2020; no por regla). Estable de régimen = BH q 0,10,
puerta de costo, ≥ 5 de 7 años positivos, caída ≤ 12 meses de ganancia media y positiva sin su mejor mes.

- **Piezas desde 2020 (16 pruebas):** nominadas R DIRECCION (**+1,24 R/op, t 4,24**), R SENAL_DIA (**+0,68, t 2,69**) y Z SALIDA
  (+0,35, t 3,36). El lado de R pesa más desde 2020 que en toda la historia. En SOM y Franklin ninguna pieza carga desde 2020 (SOM
  SENAL_DIA +0,05, t 0,98).
- **V desde 2020 (14):** ningún mercado nominado ni estable. NQ es el que más se acerca (+0,72 R/mes, t 1,87, 6 de 7 años positivos,
  caída de 15 meses de ganancia media, positivo sin su mejor mes) pero no pasa BH ni la caída, y es calibración. SI pasa la puerta de
  costo pero depende de un mes (sin su mejor mes, −1,01 R/mes; 1 de 7 años positivo). Los demás pierden también en el régimen.
- **Revisión del lote 9 desde 2020 (4: R en ES, R en YM, Z en ES, PRE_FOMC intradía):** ninguno nominado ni estable. El cambio de
  régimen sí se ve en el costo: R en ES pasa de costo 0,23 R/op antes de 2020 a 0,08 desde 2020 y pasa la puerta de costo
  (bruto 0,196), pero su curva no es significativa (+0,26 R/mes, t 0,68, 4 de 7 años positivos, caída de 54 meses). Z en ES gana poco
  (+0,11 R/mes, t 0,54) y no pasa la puerta. Lo que el lote 9 descartó no se rescata por régimen.
- **Regla de corte** (para lo que pase a REP como edge de régimen): `MonitorCandidato` de `edgelab.funnel.secuencial` con utilidad
  mínima = 50 % del R/op del régimen, α 0,10, o 12 meses forward seguidos con R < 0. No se aplicó a nada en este lote porque nada quedó
  estable de régimen como estrategia entera.

## Diagnóstico y frecuencia

Diagnóstico de grilla: no hay grilla ni perillas; cada pieza es una sola modificación fija de la fábrica sobre las mismas operaciones
(las cinco pruebas de una estrategia comparten operaciones, así que el número efectivo de pruebas por estrategia es menor que 5). Por
eso no se corrió `tools/diagnostico_grilla.py`: no hay variantes que comparar.
Episodios: V y lote 9 desde 2020 reportan la media mensual sin su mejor mes (en el JSON de régimen); sólo NQ (V), R en ES y Z en ES
quedan positivos sin él. Para las piezas el error agrupado por mes ya descuenta meses dominantes, pero no se calculó «sin el mejor
mes» por pieza: queda pedido para el paso 2.
Frecuencia: T 18,5 ops/mes (neto +2,8 R/mes en DESC desde 2021), R 3,0 (+0,87 R/mes), Z 2,4 (+0,51 R/mes), SOM 18,3 (+0,41 R/mes),
Franklin 8,8 (−0,07 R/mes); V entre 10 y 17 ops/mes por mercado. Las piezas no cambian la frecuencia (miden la misma operación de otra
manera).

## Qué sigue

1. El paso 2 previsto (llevar el lado de R a ES, YM, RTY y EMD con salida al cierre y riesgo más ancho) NO se corre: al revisar
   antecedentes ya está medido. R en EMD y RTY da bruto ≈ 0 con potencia 0,93 (F-SENALES-ESTABLES-SOM-FRANKLIN), en ES e YM no pasa
   el costo (F-TRZ-MICROS-ES-YM-COSTO-R), la salida de R ya es casi el cierre (SALIDA −0,001) y ensanchar el stop no cambia el neto
   en puntos (F-VENTAJA-EN-PUNTOS-NO-ESCALA). El lado de R es, en la práctica, una pieza del Nasdaq: sostiene a R en NQ y su
   confirmación es el forward.
2. SOM sin trailing (sostener hasta el viernes): a REP con pre-registro propio.
3. V queda en NQ; no se lleva a otros mercados.
4. Franklin: sin pieza que llevar; no se gastan más pruebas en transferirla.

Aporte al referente: identifica qué parte de las mejores reglas intradía es ventaja (el lado que acierta el día, sobre todo en R) y qué
parte no (el stop), y cierra la búsqueda de V fuera del Nasdaq; muestra que el lado de R, la pieza que carga, no viaja fuera del Nasdaq, y deja una mejora concreta de SOM (sin trailing) para
la réplica.
