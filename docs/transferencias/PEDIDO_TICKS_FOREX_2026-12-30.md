# Pedido de datos: ticks de Forex y oro al contado, de la nube al agente local (2026-12-30)

Estado: PEDIDO ABIERTO.
Rama: `claude/vibrant-clarke-s9z6e2`.

**Para qué:** en divisas al contado la nube trabaja con velas de un minuto. Faltan los ticks (compra y venta) para medir el costo real, el orden entre stop y objetivo, los segundos después de una noticia y las opciones binarias desde 5 segundos.

## Reglas
1. **Los datos van a datasets privados de Kaggle, nunca al repo**, que es público. Al repo sube sólo la respuesta y los `MANIFIESTO.json`.
2. **Nada desde el 2026-10-01.** En JForex poner `Hasta UTC = 2026-09-30`. El script de armado corta solo en la apertura de esa sesión (30 de septiembre, 22:00 UTC) y no abre los días posteriores.
3. No mirar resultados de estrategias con estos datos.
4. No borrar ni reemplazar nada. Mantener 50 GB libres en el disco; si no alcanzan, frenar y avisar.
5. No gastar plata. Dukascopy ofrece además un depósito en Amazon que **cobra la descarga** al que la pide: no usarlo sin preguntarle a Nico.

## 1. Inventario primero: parte ya está
Según los registros del repo, estos datasets existen. La nube no pudo listarlos: el conector de Kaggle le negó el permiso.

| Símbolo | Dónde | Ticks | Cobertura |
|---|---|---:|---|
| EURUSD | `edgelab-dukascopy-6e-eurusd` y `E:\EdgeLab\data\eurusd_ticks.parquet` | 85,8 millones | 2023-01 a 2026-09, a confirmar |
| USDJPY | `edgelab-dukascopy-6j-usdjpy` | 137,9 millones | 2023-01 a 2026-09, a confirmar |
| USDJPY | `edgelab-dukascopy-usdjpy-2016-2022` | sin dato | 2016 a 2022, a confirmar |
| XAUUSD | `edgelab-dukascopy-xauusd-ticks-m1` | 258,5 millones | desde 2022-07, **con meses faltantes** |
| GBPUSD | `edgelab-dukascopy-6b-gbpusd` | sin dato | a confirmar |

Revisar también `E:\dukascopy_desarrollo\<SÍMBOLO>\ticks`. Anotar por símbolo la primera fecha, la última y los meses que faltan. **No bajar de nuevo lo que ya está.**

## 2. Qué bajar, en este orden
Subir cada tanda cuando termina, sin esperar a la siguiente.

| Tanda | Símbolos | Desde | Por qué |
|---|---|---|---|
| 1 | EURUSD, GBPUSD, USDJPY, XAUUSD | 2018-01 (sólo lo que falta) | Los más líquidos y los que tienen futuro equivalente en el repo |
| 2 | AUDUSD, USDCAD, USDCHF, NZDUSD, EURJPY, GBPJPY, XAGUSD | 2022-01 | Resto de las principales, dos cruces del yen y la plata |
| 3 | EURGBP, AUDJPY, EURCHF | 2022-01 | Cruces |
| 4 | Los de la tanda 1 | 2012-01 a 2017-12 | Más años para repetir una prueba. **Sólo si la nube lo pide después de medir la tanda 1** |

Tamaño aproximado, calculado con 10 bytes por tick como el oro ya guardado: 6 GB la tanda 1, 10 GB la 2 y 4 GB la 3. Es una estimación, no una medida.

## 3. Cómo bajarlo
**Prueba corta antes de todo:** GBPUSD, del 2024-03-04 al 2024-03-15. Anotar cuánto tardó y cuánto pesó, y calcular con eso cada tanda. Si la tanda 1 pasa de tres días corridos o de 50 GB, avisar antes de seguir.

**Camino recomendado, JForex:** `nt8_tools/jforex/EdgeLabHoldoutDownloader.java`.
- `Símbolos`: por ejemplo `GBPUSD:2018-01-01:2026-09-30,EURUSD:2018-01-01:2022-12-31`.
- **Desmarcar `Solo barras M1`** (viene marcada; si queda así, no baja ticks).
- `Escribir .bin`: marcada. `.csv`: desmarcada, ocupa mucho más.
- Carpeta: `E:\dukascopy_desarrollo`. Si se corta, se vuelve a lanzar igual: saltea los días hechos.

**Alternativa sin JForex:** `python tools/dukascopy_descarga.py GBPUSD --desde 2024-03-04 --hasta 2024-03-15 --salida <carpeta>`. Es bastante más lento: son 24 archivos por día y el servidor corta seguido. No lanzar más de dos símbolos a la vez. La escala de precios está comprobada contra nuestras velas o contra los cruces; **faltan EURGBP, EURCHF, AUDJPY y XAGUSD** (el servidor no respondió): con esos, validar antes un día contra JForex con `--validar-contra`.

## 4. Armar y controlar
Desde la raíz del repo, con esta rama, un símbolo por vez:

```
python tools/ticks_forex.py GBPUSD <salida> E:\dukascopy_desarrollo\GBPUSD\ticks
python tools/ticks_forex.py EURUSD <salida> <ruta>\EURUSD_ticks.parquet E:\dukascopy_desarrollo\EURUSD\ticks
```

Une lo viejo con lo nuevo sin repetir días. Por cada mes deja `ticks_AAAAMM.parquet`, `s1_AAAAMM.parquet` (una fila por segundo) y un `MANIFIESTO.json`. Mirar en el manifiesto:
- `sin_datos`: sólo tendrían que quedar feriados. Si faltan semanas, bajarlas de nuevo;
- `desordenados` y `puntas_invalidas`: cerca de cero;
- `bid_min` y `bid_max`: precios lógicos para ese símbolo.

Si el script frena, **no forzarlo**: copiar el mensaje en la respuesta.

## 5. Subir a Kaggle, privado
- `nicolasbuttaro/edgelab-forex-s1-20261230`: todos los `s1_*` y los manifiestos. **Es lo primero que hace falta**: pesa mucho menos y alcanza para casi todo.
- `nicolasbuttaro/edgelab-forex-ticks-20261230`: todos los `ticks_*`, con la misma estructura de carpetas.

Después de subir, comprobar en la página de cada uno que diga **Private**, y que la cuenta conectada a la nube pueda abrirlos.

## Respuesta
Crear `docs/transferencias/RESPUESTA_TICKS_FOREX_2026-12-30.md` y avisarle a Nico el nombre de la rama. Que diga: el inventario, qué se bajó, el tiempo y el peso, los días que faltan y lo que no se pudo hacer.

---

# Para qué sirven estos ticks

Ordenado por lo que puede cambiar en EdgeLab. Son cotizaciones de un banco: dicen a cuánto se podía comprar y vender ahí, **no** cuánto se operó ni quién fue el agresivo.

## Utilidad alta
| Uso | Qué resuelve | Qué hace falta |
|---|---|---|
| **Costo real por hora y por día** | Cuánto cuesta entrar a las 03:00, en el cierre de las 17:00 o el domingo. Con velas se ve el spread del borde del minuto, no el del momento de la orden | s1, tandas 1 y 2 |
| **Demora de la orden** | Cuánto se pierde entrando 0,5, 1, 5 o 30 segundos después de la señal. En el Nasdaq esto costó más que el spread | s1 (medio segundo: ticks) |
| **Stop u objetivo, cuál primero** | Cuando los dos caen en el mismo minuto la vela no lo dice. Permite probar stops cortos sin suponer | s1 |
| **Órdenes límite** | Si el precio llegó y pasó, o apenas tocó. Es la única forma honesta de probar entradas que no pagan el spread. No muestra el lugar en la cola | ticks |

## Utilidad media
| Uso | Qué resuelve | Reparo |
|---|---|---|
| **Binarias de 5 segundos a 5 minutos** | Rehacer la prueba con el precio al contado y contar bien los empates | Ya se midió con otros datos y dio 51 a 54 %; pagando 90 % hace falta 52,63 %. El precio que decide es el del broker, no éste |
| **Segundos posteriores a una noticia** | Cuánto se abre el spread, cuánto tarda en normalizarse y si el primer golpe se devuelve | El movimiento suele estar hecho antes de poder entrar |
| **Horarios con órdenes obligadas** | Pago de importadores en Tokio (09:55 de allá) y cierre de Londres (16:00 de allá), segundo a segundo. Puede afinar la entrada de `YEN_PAGO` | Los horarios fijos ya se probaron por minuto; sirve para ejecutar mejor, no como idea nueva |
| **Nerviosismo del mercado** | Cotizaciones por segundo y spread como filtro: no operar cuando el libro está fino | Es un filtro; no da dirección por sí solo |
| **Llevar reglas de futuros a cuentas de CFD** | 6E, 6B, 6J y GC contra EURUSD, GBPUSD, USDJPY y XAUUSD, con el costo de esas cuentas | Falta el spread propio de cada cuenta |

## Utilidad baja, no empezar por acá
- **Quién se mueve primero, futuro o contado:** la diferencia dura menos de lo que tarda una orden nuestra.
- **Diferencias entre tres monedas** (EURUSD, USDJPY y EURJPY): buen control de calidad de los datos, no una ganancia alcanzable.
- **Moneda fuerte contra débil:** ya está cerrada. Lo que gana en bruto es menos que el spread. Los ticks miden mejor ese costo, no lo borran.

## Para qué no sirven
- Perfil de volumen, delta, huella o compradores contra vendedores: el Forex al contado no tiene ese dato. Para eso están los futuros 6E, 6B, 6J y GC.
- Crear ventaja solos: sirven para medir mejor. Lo más probable es que descarten reglas que con velas parecían ganar.

## Qué va a medir la nube cuando lleguen
1. Tabla de spread y demora por símbolo y hora, y corrección de costos donde cambie.
2. `YEN_PAGO` y las reglas de oro con ejecución al segundo, sólo en los meses de explorar.
3. Binarias desde 5 segundos, con lo mismo que ya se probó y una sola vara: más de 52,63 % sin contar los empates como aciertos.
