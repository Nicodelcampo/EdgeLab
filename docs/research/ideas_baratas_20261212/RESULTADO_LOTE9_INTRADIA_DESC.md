# Lote 9: estrategias intradía que no son IBS, lectura DESC (2026-12-12)

Estado: RESULTADO DESC (EF2) de la familia `LOTE9_INTRADIA` (6 pruebas registradas; 5 medidas acá, C2VZ_GLOBEX__STOP_ANCHO sólo forward).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Pre-registro: `PREREGISTRO_LOTE9.md` (definición
`edgelab/generador_prior/lote9_intradia.py`, VERSION `lote9_intradia_20261212`). Script: `tools/lote9_intradia_desc.py`. REP no se leyó.

**Ninguna de las cinco gana, y ninguna nueva pasa la puerta de costo (bruto ≥ 2 × costo). BH q 0,10 sobre las 5: ninguna nominada.**
Lo que ya funciona en intradía (T en NQ) sigue funcionando en estos mismos meses DESC (+0,153 R/op, t mensual 3,65); llevarlo a otros
mercados o cambiarle la salida no agrega nada.

Unidad: R neto por operación (riesgo inicial de cada operación), fricción canónica del micro (MES 1,155, MYM 7,49, MNQ 1,9775, MGC 0,692
puntos por viaje). Días: 2.765 sesiones DESC de A5 entre 2008-01-01 y 2026-09-30, filtradas en Kaggle antes de leer, con assert por fila;
días de empalme excluidos (46 en ES, YM y NQ; 65 en GC).

| estrategia | ops | ops/mes | bruto R | costo R | neto R/op | R/mes | t mes | meses + | sin el mejor mes | puerta 2× | lectura |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T__ES_YM (canasta, desde 2021-02) | 1.379 | 36,3 | +0,081 | 0,076 | +0,005 | +0,19 | 0,14 | 47 % | −0,34 | no | sale por costo |
| · T en ES | 699 | 18,4 | +0,093 | 0,074 | +0,019 | +0,34 | 0,46 | 58 % | +0,07 | no | |
| · T en YM | 680 | 17,9 | +0,068 | 0,077 | −0,009 | −0,15 | −0,18 | 42 % | −0,54 | no | |
| R_ATRPHASE__ES_YM (canasta) | 605 | 4,7 | +0,184 | 0,154 | +0,030 | +0,14 | 0,33 | 38 % | −0,05 | no | sale por costo; YM decide en contra |
| · R en ES (ya medido antes: dato, no descubrimiento) | 260 | 2,0 | +0,346 | 0,172 | +0,174 | +0,35 | 1,53 | 41 % | +0,25 | sí | |
| · R en YM | 345 | 2,7 | +0,061 | 0,140 | −0,079 | −0,21 | −0,89 | 35 % | −0,30 | no | |
| Z_BANDA__ES (desde 2018) | 113 | 1,9 | +0,081 | 0,102 | −0,021 | −0,04 | −0,20 | 45 % | −0,12 | no | sale por costo; neto ≤ 0 |
| FRANKLIN_T__SALIDA_CON_EL_DIA (diferencia pareada) | 1.024 | 7,9 | — | 0 | +0,002 | +0,02 | 0,65 | — | +0,01 | — | sobrevive por la letra, sin valor práctico |
| PRE_FOMC_INTRADIA (4 micros) | 319 | 2,5 | +0,001 | 0,036 | −0,035 | −0,09 | −1,43 | 25 % | −0,10 | no | refutada: neto < 0 y peor que la madre |
| referencia: madre pre-FOMC 24 h, mismos eventos | 319 | 2,5 | +0,066 | 0,036 | +0,030 | +0,07 | 0,66 | 31 % | +0,04 | no (1,8×) | |
| referencia: T en NQ, mismos meses | 704 | 18,5 | +0,178 | 0,025 | +0,153 | +2,83 | 3,65 | 66 % | +2,42 | sí | ya conocida |

IC 90 % del R por mes: T__ES_YM −1,98 a +2,36; R_ATRPHASE__ES_YM −0,56 a +0,83; Z_BANDA__ES −0,37 a +0,29; salida con el día −0,03 a
+0,07; PRE_FOMC_INTRADIA −0,19 a +0,01. Todos cruzan cero; ninguno tiene el piso sobre cero.

## Por qué no transfiere T (la lectura que importa)

El bruto de T en ES (+0,093 R) y YM (+0,068 R) es la mitad del de NQ (+0,178 R), y el costo en R es el triple (0,074–0,077 contra 0,025):
el rango de apertura de ES y YM, medido en ticks del micro, es chico frente a su viaje. Es el mismo mecanismo que F-FRICCION-RELATIVA-
REGIMEN, visto entre mercados en lugar de entre épocas: la ruptura de apertura paga donde la fricción relativa es baja, y hoy eso es NQ.
El placebo de momento lo confirma en ES: la misma ventana en días sin señal y del mismo lado pierde −0,18 R bruto, así que la señal sí
ordena (+0,09 contra −0,18), pero no alcanza a pagar el viaje.

## Pregunta 2 (placebos, no matan)

- Dirección invertida: negativa en todas las celdas (T ES −0,17 R/op, T YM −0,14, R ES −0,52, R YM −0,20, Z ES −0,18), como se espera de
  una señal con algo de contenido bruto y costo de ida y vuelta en los dos sentidos.
- Momento (misma ventana, días sin señal, mismo lado): T ES −0,26 R, T YM 0,00, R ES −0,01, R YM −0,35, Z ES −0,25.
- Exposición (la franja horaria comprada todos los días): entre −0,06 y −0,15 R. Ninguna estrategia nueva supera su exposición por
  más que el costo.

## Refutaciones del pre-registro, una por una

- T__ES_YM y R_ATRPHASE__ES_YM: canasta de dos con neto por mes > 0 pero ambas fallan la puerta de costo, que se aplica antes de mirar el
  neto → salen. T y R quedan en NQ. R en ES (+0,174 R/op) era dato conocido, no descubrimiento: no se agrega como pata nueva.
- Z_BANDA__ES: neto ≤ 0 → Z queda sólo en NQ.
- FRANKLIN_T__SALIDA_CON_EL_DIA: diferencia pareada +0,0025 R/op (> 0, así que por la letra sobrevive), pero sólo 117 de 1.024 posiciones
  abiertas a las 15:30 iban en contra del día, y suma +0,02 R por mes. No vale la complejidad: la salida de fábrica queda y la regla no
  va al forward.
- PRE_FOMC_INTRADIA: neto por evento < 0 y peor que la madre de 24 h → queda la madre. La deriva pre-FOMC no está en la mañana del día.
- FRANKLIN__EMD_COSTO_REAL: sin medir; el spread de EMD sigue estimado (K33), no hay fricción medida para re-costear.
- C2VZ_GLOBEX__STOP_ANCHO: sólo forward en papel, como dice el pre-registro.

Diagnóstico de grilla: no aplica — sin perillas; cada estrategia es una celda que cambia una sola cosa respecto de su madre (mercado,
salida o stop). Operaciones por mes y dependencia de un mes en la tabla («sin el mejor mes»): T__ES_YM pasa de +0,19 a −0,34 R/mes sin su
mejor mes.
Frecuencia: T en ES y YM, 36 operaciones por mes entre los dos; R 4,7; Z 1,9; pre-FOMC 2,5 eventos por mes sumando los cuatro micros; la
salida con el día revisa 7,9 posiciones por mes. Contra la canasta en papel (T en NQ: 2,8 R por mes en estos meses) ninguna suma R por mes.
Lectura en dos preguntas: ¿gana? ninguna de las 5 en DESC (ningún IC 90 del R por mes por encima de cero, BH sin nominadas); ¿de dónde? el
bruto de T y R existe fuera de NQ pero el costo en R se lo come; la mañana del FOMC no tiene bruto.

## Qué cambia para la cartera y el forward

- Nada entra al forward desde este lote. C2VZ_GLOBEX__STOP_ANCHO sigue en papel, como estaba pre-registrado.
- La canasta intradía en papel sigue siendo T + R + Z-banda en NQ. Más R por mes en intradía no sale de llevar esas fábricas a ES o YM con
  micros; si vuelve la idea, tendría que ser con un contrato cuyo costo en R sea el de NQ (no lo hay en estos datos).

## Procedencia

- `RESULTADO_LOTE9_INTRADIA_DESC.json` es el volcado de Kaggle sin tocar: sha256 `f86f43b7e4b590b3789b539a9ef7314335449ddc281fe2089a28bf4996146ad0`,
  19.737 bytes.
- Medición: cuaderno privado `nicolasbuttaro/edgelab-lote-intradia-sin-ibs-desc`, versión 2, 2.141 s. Código bajado de GitHub en el commit
  `acd4431d4` con sha256 por archivo; la frontera del holdout (`edgelab/holdout.py`, sólo código) se carga como módulo porque
  `paridad_vendedor` la importa (la versión 1 cayó por eso, después de leer). Entradas: ES `5b000bc4…`, YM `4f77b425…`, NQ `997bd508…`,
  GC `81cf22e2…`, calendario `6d620d55…` del dataset `edgelab-nt8-m1-futuros`.
