# Pistas intradía con el rango medio corregido

Estado: EXPLORACION, sólo días DESC.

## Respuesta
De las 14 pistas, **8 no tenían el defecto y 6 sí**. De esas 6, dos aguantan bien (reversión de día y yen), DEVUELVE aguanta con menos prueba, al tercer viernes no lo toca, futuros en juego sigue sin alcanzar y **el gas queda en duda**: en la medición principal se achica y, rehecho desde el minuto crudo, se cae.
El defecto cambió poco la ganancia. Lo que más pesa es otra cosa: al empezar de nuevo en cada tramo se pierde un tercio de las sesiones (NQ: de 3.008 a 2.003), y con menos días hay menos prueba.

## No tenían el defecto: no se rehicieron
Todas calculan el rango con las sesiones seguidas, de cualquier bloque, y marcan DESC después. Lo que corre con rutas `E:/` se verificó leyendo el código, no corriéndolo.

| Pista | Dónde se ve (en `docs/research/`) |
|---|---|
| F-ORB-CONTEXTO-NQ-REP-AL-BORDE | `orb_contexto_nq_rep_20261223/regla.py`: lee todo en 27, rango en 36, bloque en 45-46 |
| F-ORB-NQ-CON-CONTEXTO, F-TOQUES-AYER-CONTINUACION-V-A20 | `cien_ideas_20261222/grilla.py:15-19` arma todas las sesiones; `motor.py:41` rango, `motor.py:42` marca DESC |
| F-PANICO-CAIDA-MAS-MIEDO-SESION, F-PANICO-INTENSIDAD-VIX | mismo `motor.py:41-42`; en 1993-2005, `v_orb_panico_20261223/pan_viejo.py:9` rango y `:12` DESC |
| F-V-CONTEXTO-INDICES-18-ANOS | `modulos_otros_mercados_20261223/viejo.py:14` y `corre.py:14`; DESC recién al filtrar operaciones (`viejo.py:22`) |
| F-NOCHE-ARRIBA-DIA-ABAJO | `swing_y_canastas_20261223/datos.py:5` y `base.py:16` |
| Banda de ruido NQ | `banda_nq_rep_20261222/regla.py:40-49`; además su rango es de 14 velas de 5 minutos |

`edgelab/forja/panel.py:39` tampoco: `forja/datos.py:23` lee todo y separa después. Sus números DESC siguen valiendo: ORB 817 ops, bruto 0,147 R, neto 0,127 (t 4,5; pares 0,146, impares 0,102, desde 2019 0,109). Banda: 871 ops, bruto 0,258, neto 0,199 (t 3,6; pares 0,248, impares 0,137, desde 2019 0,182), pero en REP ya dio cero.

## Las que lo tenían
ATR por operación, costos de `edgelab/costos.py`; t de la suma por día. «Mismos días» es el rango viejo sólo en los días que el nuevo puede medir: **comparar esa fila con «nuevo» aísla el defecto**.

| Regla | Versión | Ops | Bruto | Neto | t | Pares / impares | Desde 2019 | Sin 10 mejores días |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **DEVUELVE** congelada, 4 índices | publicado | 1.546 | 0,099 | +0,071 | 2,5 | 0,058 / 0,089 | +0,124 | +0,031 |
| | mismos días | 1.015 | 0,101 | +0,072 | 2,0 | 0,033 / 0,126 | +0,105 | +0,011 |
| | **nuevo** | 1.013 | 0,109 | **+0,079** | 2,2 | 0,045 / 0,125 | +0,119 | +0,018 |
| DEVUELVE congelada, NQ | publicado | 405 | 0,132 | +0,103 | 2,9 | 0,083 / 0,134 | +0,137 | +0,048 |
| | **nuevo** | 268 | 0,142 | **+0,113** | 2,5 | 0,055 / 0,195 | +0,146 | +0,032 |
| DEVUELVE 15:30-15:50, 4 índices | publicado | 1.602 | 0,100 | +0,072 | 2,6 | 0,076 / 0,067 | +0,107 | +0,032 |
| | **nuevo** | 1.032 | 0,094 | **+0,063** | 1,8 | 0,034 / 0,103 | +0,095 | +0,004 |
| DEVUELVE 15:30-15:50, NQ | publicado | 422 | 0,149 | +0,121 | 3,7 | 0,128 / 0,112 | +0,124 | +0,071 |
| | **nuevo** | 275 | 0,142 | **+0,112** | 2,8 | 0,079 / 0,157 | +0,095 | +0,044 |
| **Reversión de día** | publicado | 481 | 0,177 | +0,152 | 2,7 | 0,095 / 0,220 | +0,218 | +0,057 |
| | mismos días | 336 | 0,217 | +0,190 | 2,7 | 0,133 / 0,254 | +0,260 | +0,059 |
| | **nuevo** | 335 | 0,225 | **+0,197** | 2,9 | 0,146 / 0,254 | +0,261 | +0,066 |
| **Tercer viernes**, NQ | publicado | 139 | 0,090 | +0,064 | 2,3 | 0,028 / 0,102 | +0,097 | +0,012 |
| | **nuevo** | 72 | 0,087 | **+0,060** | 1,6 | 0,053 / 0,067 | +0,138 | −0,024 |
| **Gas**, panel | publicado | 753 | 0,104 | +0,075 | 3,2 | 0,089 / 0,062 | +0,080 | +0,051 |
| | mismos días | 438 | 0,097 | +0,070 | 2,3 | 0,103 / 0,038 | +0,087 | +0,033 |
| | **nuevo** | 460 | 0,088 | **+0,060** | 2,1 | 0,096 / 0,028 | +0,080 | +0,025 |
| Gas, minuto crudo | publicado | 886 | 0,081 | +0,052 | 2,3 | 0,048 / 0,055 | +0,070 | +0,031 |
| | mismos días | 499 | 0,081 | +0,052 | 1,8 | 0,077 / 0,031 | +0,084 | +0,020 |
| | **nuevo** | 520 | 0,052 | **+0,023** | 0,8 | 0,053 / −0,002 | +0,025 | −0,007 |
| **Yen**, 25 y último | publicado | 290 | 0,110 | +0,081 | 4,0 | 0,094 / 0,068 | +0,070 | +0,045 |
| | **nuevo** | 289 | 0,111 | **+0,082** | 4,0 | 0,096 / 0,068 | +0,071 | +0,045 |
| **En juego 10:00**, todo | publicado | 971 | 0,060 | +0,035 | 1,1 | 0,006 / 0,067 | +0,060 | −0,021 |
| | **nuevo** | 732 | 0,072 | **+0,047** | 1,3 | 0,034 / 0,060 | +0,068 | −0,019 |

Réplica: salen iguales la cantidad de operaciones y el neto publicados (gas 753 y 0,075; reversión 481 y 0,152; tercer viernes 0,064; yen 0,081 y t 4,0, con 5 días sin costo de los 295; reserva de «en juego» 507 y 0,022 por día). DEVUELVE de ventana única da 0,121 en NQ, igual que su verificación; la tabla original decía 0,118.

## Clasificación (corte escrito antes de medir)
| Pista | Queda | Por qué |
|---|---|---|
| Reversión de día | **Aguanta** | el rango casi no la mueve. **No subir la expectativa a 0,20:** los días que se pierden rendían +0,062 con el rango viejo; para planear, +0,15 y su mitad |
| Yen, 25 y último | **Aguanta** | cae a fin de mes, cuando el tramo ya tiene rango. Pierde 1 día |
| DEVUELVE | **Aguanta la congelada; se achica la de ventana única en 4 índices** (t 1,8) | con el rango nuevo depende más de pocos días |
| Tercer viernes | **El defecto no la toca; prueba escasa** | es calendario y sus dólares no dependen del rango. Por el corte formal «se achica», pero sólo porque quedan 72 casos medibles |
| Gas | **En duda: el panel se achica, el minuto crudo se cae** | panel, 79,8 % de lo publicado y t 2,1; minuto crudo, menos de la mitad y t 0,8 |
| Futuros en juego | **Sigue sin alcanzar** | t 1,3; sin 10 días pierde |

## A precio y costo de hoy, neto en ATR
| | Todo | Sin 2025-26 (t) | Con mitad de ventaja |
|---|---:|---:|---:|
| DEVUELVE congelada, 4 índices / NQ | +0,102 / +0,138 | +0,074 (2,1) / +0,105 (2,4) | +0,047 / +0,067 |
| Reversión de día | +0,218 | +0,169 (2,8) | +0,105 |
| Tercer viernes | +0,083 | +0,077 (1,9) | +0,040 |
| Gas, panel | +0,055 | +0,066 (2,1) | +0,011 |
| Yen | +0,070 | +0,069 (3,3) | +0,015 |
| En juego | +0,053 | +0,032 (1,1) | +0,017 |

## Sensibilidades
- **Mínimo de 10 sesiones** en vez de 15: DEVUELVE congelada +0,082 (t 2,5), reversión +0,191 (t 3,1), tercer viernes +0,069 (t 2,3), gas +0,054 (t 2,1). Mismas lecturas.
- **Gas desde el minuto crudo:** el código original pide 20 sesiones y así está en la tabla. Con 15: +0,027, t 1,0.
- **Gas con desvíos también por tramo:** +0,090, t 2,1, sólo 199 operaciones. No decide. En las otras filas del gas ese desvío de 60 sesiones todavía cruza huecos, porque se cambió sólo el rango.
- **Spread del gas a las 18:30, ya medido:** 1,75 ticks contra 1,07 del costo canónico. Neto +0,058, t 2,0. Se midió con pocas sesiones de 2026.
- **Spread del yen a las 20:55 NY, ya medido:** 1,1 a 1,2 ticks, igual al canónico. Cierra ese pendiente.
- **PÁNICO de sesión entera, réplica de `s2i_reversion_20261224`:** esa copia sí tenía el defecto. De +0,185 (t 3,0) a +0,210 (t 2,9): no lo infla.

## En contra
- El rango corregido no mide el arranque de los tramos, justo donde estaba el error. En vivo no hay huecos: con todas las sesiones se mediría sin perder días, pero exige leer REP como dato pasado y acá no se hizo.
- Las reglas se eligieron con DESC: sus tamaños siguen inflados. Aguantar este arreglo no las confirma.
- No se rehicieron los placebos ni el minuto de demora, salvo en el yen (un minuto tarde: +0,075, t 3,8). Los de las demás siguen siendo los publicados, con el rango viejo.
- DEVUELVE en años pares queda en +0,045 y sin 10 días en +0,018.

## Para armar cuentas
- `SERIES_DIARIAS.csv` (2.241 filas): DEVUELVE congelada, REVERSION_DIA, TERCER_VIERNES, GAS y YEN. Dólares por **un** contrato, a precio de hoy: micros en índices, NG y 6J enteros. `minimo_usd` es el peor momento de esa operación, minuto a minuto (5 minutos en gas).
- **REVERSION_DIA y DEVUELVE se pisan: las 335 operaciones de REVERSION_DIA ya están, iguales, dentro de DEVUELVE. No sumarlas.**
- `DIAS_MEDIBLES.csv`: 0 es «no se pudo medir», no «no operó». Hace falta para la frecuencia de DEVUELVE, REVERSION_DIA y GAS. TERCER_VIERNES y YEN están completas en dólares; tienen el ATR vacío donde no hay rango.
- Gas con NG entero: peor momento −5.437 USD. No entra en una cuenta de 50.000.
- ORB no cambió: seguir con `../canasta_propia_intradia_20261225/SERIE_DIARIA_ORB.csv`.

## Error compartido: ya corregido
De `cargar_sesiones_nt8` y `sesiones_y_velas_nt8` (`edgelab/sdk/datos.py`) salió el defecto de DEVUELVE, reversión, tercer viernes y gas. La coordinación los corrigió mientras se medía (hoy líneas 148 y 162). El rango «nuevo» de esta carpeta sale **idéntico** al de `sesiones_y_velas_nt8` corregido, sesión por sesión, en NQ, ES, YM, RTY y NG; no hubo que remedir. «Viejo» es el rango guardado en los cachés, igual a la cuenta anterior.

## Variantes
Ninguna idea nueva ni umbral tocado: 9 reglas ya escritas (contando réplicas) y un control, en 3 a 6 versiones de la unidad, 59 filas en `T_INDICES.csv`, `T_GAS.csv` y `T_FLUJOS.csv`.

## Qué sigue
1. Papel sin cambios para DEVUELVE, reversión de día, tercer viernes y yen; el gas fuera de cualquier cuenta.
2. Rehacer placebo y minuto de demora de reversión y DEVUELVE con el rango nuevo antes de nominarlas.

Reproducir: `S=<temporal> INTA=<S>/intA` y `ses.py`, `indices.py`, `gas.py`, `flujos_hora.py`, `series.py`, `dias.py`, con los cachés de cada carpeta original.
