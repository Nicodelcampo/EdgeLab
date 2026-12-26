# Las pistas de sesión y swing con el rango medio corregido
Estado: EXPLORACION, sólo días DESC.

**Respuesta.** Ninguna de las reglas remedidas pasa a perder dinero. Una se cae por floja (minutas de la Fed) y tres se achican (temporada europea). Las demás aguantan la corrección, pero casi todas siguen dependiendo de sus 10 mejores días.

**Por qué cambian.** En las fichas, casi todo el cambio viene de perder operaciones, no de medirlas distinto. La corrección deja sin rango las primeras 10 sesiones de cada tramo y se van entre 13 % y 20 % de las operaciones (hasta 44 % en las copias del DAX, que piden 15 sesiones). En las que quedan, el neto viejo y el corregido son casi iguales (`TABLA.csv`, «viejo, sólo las operaciones que quedan»).
Un neto que sube no es una mejora: son menos días y los mismos resultados. En vivo, con datos seguidos, esas sesiones sí se operan.

## Dónde está el defecto
Líneas de la versión `7445aed13`.

| Pista | Archivo y línea |
|---|---|
| Prima Nasdaq, skew 25, PCR 30, minutas, testimonio | sólo la unidad: `edgelab/sdk/fichas.py`, cerca de la 106 |
| Poscierre | la unidad y la señal (`edgelab/sdk/senales.py`, cerca de la 395) |
| Noche tras la Fed | la unidad y `opus_fed_macro_20261222/senales_macro.py:85` y `:111`. La señal sólo pide que el rango exista |
| IBS retroceso | `tools/ibs_dia_siguiente_rth_20261217.py:39` (desvío de 120 sesiones). Además mezclaba días REP en la unidad |
| Oro sigue la madrugada | `opus_nuevo_flujos_20261222/panel.py:13`. Mueve el umbral y el stop |
| Temporada Europa | `s2i_neon_temporada/local_intl_companion.py:342` y `s2i_neon_temporada_main.py:701` y `:873` |
| ID08, ID10 | el guion original no está; su hermano `triage_swing_lote2_10_ideas_desc.py.txt:69` lo tiene |
| IBS con día violento | `swing_y_canastas_20261223/base.py:16`. Parece usar todas las fechas y filtrar después; el panel está en otra máquina y no se pudo comprobar |
| S2I IBS + pre-FOMC | no lo tiene: `edgelab/research/s2i_protocolo.py:106` calcula el rango antes de filtrar |
| IBS Japón | no lo tiene: `ath_faltantes_20261221/medir.py:28` agrupa por tramo (corte de 15 días) |
| IBS_US2, TEMPORADA_INTL4 | la señal y la boleta en vivo no lo tienen. Las lecturas históricas sí, sólo en el tamaño de 1 R: los dos cargadores que usa `tools/forward_nucleo3p_eproceso.py:69` y `:103` (ya corregidos) y las copias propias de `tools/evaluar_holdout_a6_div_ort.py:133` y `:177` (sin corregir; ahí faltan sólo los días de embargo). No se midió cuánto cambian |
| CRIPTO_COMBO | no lo tiene: pesos sobre velas seguidas, se filtra después |

Queda sin corregir en código compartido: `edgelab/sdk/fichas.py:102`, la unidad `sd120` (desvío de 120 sesiones), que sigue cruzando tramos. Con tramos de 45 sesiones no alcanza con cortarla: hay que elegir otro largo.

## Viejo contra corregido
Neto en R por operación. «Viejo» está medido acá con los mismos datos que el corregido.

| Regla | Publicado (ops / neto) | Viejo acá | Corregido | Bruto corr. | t | Sharpe | Pares / impares | Desde 2019 | Sin 10 mejores | Veredicto |
|---|---|---|---|---|---|---|---|---|---|---|
| IBS retroceso | 622 / 0,219 | 585 / 0,216 | 429 / 0,286 | 0,352 | 3,2 | 0,91 | 0,193 / 0,384 | 0,188 | 0,135 | aguanta |
| Prima Nasdaq, sin stop | 1537 / 0,099 | 1436 / 0,093 | 1149 / 0,110 | 0,146 | 1,8 | 0,73 | 0,077 / 0,151 | 0,097 | 0,031 | aguanta |
| Prima Nasdaq, stop 1,5 | 0,059 | 1436 / 0,056 | 1149 / 0,076 | 0,100 | 2,1 | 0,77 | 0,048 / 0,110 | 0,061 | 0,024 | aguanta |
| Skew 25 SPY | 1127 / 0,066 | 1059 / 0,060 | 845 / 0,092 | 0,112 | 2,2 | 0,93 | 0,101 / 0,080 | 0,096 | 0,026 | aguanta |
| PCR 30 SPY | 1381 / 0,056 | 1378 / 0,058 | 1160 / 0,049 | 0,080 | 1,6 | 0,55 | 0,064 / 0,039 | 0,056 | 0,004 | aguanta justo; el placebo pasa de 0,02 a 0,10 |
| Minutas Fed | 301 / 0,096 | 301 / 0,096 | 241 / 0,066 | 0,106 | 1,0 | 0,28 | 0,072 / 0,060 | 0,140 | −0,072 | **se cae** |
| Testimonio Fed | 154 / 0,098 | 154 / 0,098 | 125 / 0,113 | 0,144 | 1,9 | 0,63 | 0,135 / 0,093 | 0,127 | −0,048 | aguanta, con 37 días |
| Noche tras la Fed | 446 / 0,173 | 366 / 0,154 | 318 / 0,141 | 0,198 | 1,8 | 0,51 | 0,079 / 0,202 | 0,113 | −0,037 | aguanta (sin 6J, que no está acá) |
| Oro madrugada | 509 / 0,071 | 509 / 0,071 | 391 / 0,065 | 0,111 | 1,6 | 0,50 | 0,080 / 0,050 | 0,135 | −0,001 | aguanta justo |
| DAX lun-mar-vie | 352 / 0,035 | 352 / 0,030 | 197 / 0,020 | 0,026 | 1,3 | 0,57 | −0,005 / 0,046 | 0,015 | −0,005 | **se achica** |
| DAX + CAC mar-vie | 235 / 0,029 | 470 / 0,028 | 263 / 0,023 | 0,031 | 1,1 | 0,53 | 0,002 / 0,044 | 0,011 | −0,012 | **se achica** |
| DAX + RTY lun-mar | 242 / 0,046 | 426 / 0,044 | 266 / 0,039 | 0,049 | 1,3 | 0,56 | 0,024 / 0,054 | 0,053 | −0,014 | **se achica** |
| ID08, 4 días | 100 / 0,267 | 109 / 0,303 | 84 / 0,375 | 0,408 | 2,0 | 1,82 | 0,633 / 0,246 | 0,421 | −0,179 | sin veredicto firme |
| Poscierre | 0,051 | 1431 / 0,052 | 1142 / 0,044 | 0,091 | 1,9 | 0,57 | 0,040 / 0,050 | 0,004 | 0,016 | aguanta, pero ya falló en REP |
| IBS < 0,3 con miedo | 0,248 | 707 / 0,213 | 527 / 0,230 | 0,262 | 3,4 | 1,49 | 0,212 / 0,252 | 0,118 | 0,121 | aguanta |
| IBS < 0,3, rango amplio | sin cifra igual | 1407 / 0,131 | 1019 / 0,145 | 0,179 | 3,3 | 1,03 | 0,173 / 0,117 | 0,086 | 0,089 | aguanta |

- En la temporada europea lo publicado cuenta canastas-día y acá se cuentan operaciones por mercado: son 235 y 242 días, los mismos.
- IBS con miedo: sin miedo el neto es 0,029 (t 0,8) y con rango chico −0,006. El filtro sigue separando.
- Sin el defecto, no se rehacen (por día, de sus series guardadas):
  - S2I fija 0,037 (t 2,2) y con límite 0,047 (t 2,8). Desde 2019, 0,013 y 0,010.
  - IBS Japón 0,103 con swap (t 1,6): pares 0,204, impares −0,025, sin los 10 mejores −0,006.
- El neto encogido a la mitad, con spread por hora y a precio y costo de hoy (con y sin 2025-26) está en `TABLA.csv`. Ninguna regla de la tabla de arriba cambia de signo.

## Lo que se probó
- 11 fichas y 5 familias copiadas, cada una con las dos versiones. De ellas, 5 son controles o vecinas: prima con VXN, pre-FOMC suelta, IBS sin miedo, IBS con rango chico e IBS con mínimo de 60.
- ID08: 40 combinaciones de stop, entrada y memoria **para reconstruir** la regla. Ninguna da las 100 operaciones publicadas. Se muestra la de stop 1, entrada un día después y memoria 10, elegida por parecerse a lo publicado y después de ver los resultados. Su número no sirve como evidencia.
- La elección de reglas ya venía hecha en DESC: todos los netos están inflados.

## En contra
- **IBS retroceso:** la unidad original no se puede reproducir dentro de los tramos (120 sesiones contra tramos de 45 en promedio). Con mínimo 10 la unidad salta mucho: entre 0,3 y 4 veces la vieja. Con el mínimo original de 60 quedan 39 operaciones y neto 0,114 (t 0,5). Mover el mínimo cambia la regla: su 0,286 no reemplaza al publicado.
- **Skew y PCR:** el percentil se arma sólo con días DESC y salen de una serie guardada, no de la original. **Prima Nasdaq:** igual, por eso hay 1436 operaciones y no 1537.
- **DAX:** sin precio de compra y venta; se usó el costo medio de la medición original. El viejo da 0,030 contra 0,035 publicado.
- **IBS con miedo:** rehecho desde velas locales, no con el código original.
- **RTY de noche:** el spread extra es un supuesto heredado, no una medición.
- **No medido:** ID10 (falta VIX6M). Gap del domingo tampoco: ya estaba muerto.

## Pruebas y configuración
- Pasan 44 pruebas (`test_fichas`, `test_media_previa_tramos`, `test_disparadores`, `test_sdk_y_live_swing`). No encontré ninguna que fije uno de estos netos; la búsqueda fue por las cifras publicadas principales, no la suite completa.
- `config/integridad/sellos.json` guarda huellas de `fichas.py` y `senales.py` para `caida_fuerte_rep_20261221`, `canasta_4p_rep_20261222` e `ibs_giro_rep_20261222`: son huellas de código, no resultados.
- `docs/research/FICHAS_MEDIDAS.jsonl` tiene 446 fichas medidas con la versión vieja: conviene marcarlas.

## Qué sigue
1. Usar los números corregidos de prima Nasdaq, skew, PCR, noche tras la Fed y oro para armar cuentas, con el neto a la mitad.
2. Medir IBS retroceso con una unidad de 20 sesiones fijada de antemano; no gastar REP con la actual.
3. Bajar minutas y temporada europea a la lista de espera.

`SERIES_DIARIAS.csv`: suma del día dividida por los mercados de la regla (5 en IBS30, 4 en índices, 5 en noche tras la Fed, 2 en DAX+CAC y DAX+RTY, 1 en DAX, oro y Japón). S2I trae sólo neto. Las de IBS30 e ID08 están fechadas a la entrada y duran varios días.

## Agregado: el núcleo
IBS_US2 (YM y RTY, sólo DESC; `nucleo.py`, `NUCLEO.txt`): en los 271 días activos que miden las dos versiones, la media es la misma (+0,1254 con el rango viejo, +0,1252 con el corregido). El resto de la diferencia es que ya no se opera al comienzo de cada tramo. TEMPORADA_INTL4 no se pudo rehacer: sus velas están en la PC.
