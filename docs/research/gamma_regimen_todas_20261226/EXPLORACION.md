# Gamma de los dealers: en qué estrategias se puede aplicar

> **Leído después en REP y HOLDOUT: en contra.** En ORB_NQ y RUPTURA_PREVIA los días que el filtro saca rindieron más (0,247 R) que los que deja (0,191 R). Lo de abajo vale sólo como descripción de DESC; el filtro no se usa. Ver [`rupturas_indice_debil_rep_holdout_20261226/RESULTADO.md`](../rupturas_indice_debil_rep_holdout_20261226/RESULTADO.md).

Estado: EXPLORACION, sólo DESC. Nada nominado.
Frecuencia: con el filtro, las dos rupturas de NQ pasan de unas 23 a unas 13 operaciones por mes.
Lectura en dos preguntas: ¿gana neto? Las rupturas ya ganaban; con gamma negativa ganan más por operación. ¿De dónde sale? De días que siguen de largo, no de la dirección ni de un nivel exacto.

**En una línea:** el reel acierta el mecanismo y la mitad útil es la de gamma **negativa**: sirve para las rupturas de índices. La de gamma positiva (revertir en paredes) no sirvió en ninguna prueba.

> Segunda vuelta: el precio contra su media de 20 días da casi lo mismo sin opciones. Ver `docs/research/gamma_filtro_20261226/EXPLORACION.md`.

Pedido: `Reel_DhTKww1hVBv_Gamma_Regimen_GEX.md`. Plan escrito antes en `IDEAS.md`. Datos: cadenas de SPY (2008–2025) y QQQ (2011–2025), foto de la víspera. Toda comparación es contra la misma serie corrida en el tiempo (200 veces).

## A. El estado sí anticipa cómo se mueve el día
| Gamma alta contra baja | ES | NQ | Quitando VIX | Quitando VIX y los dos días previos |
|---|---|---|---|---|
| Rango (ATR) | 0,68 contra 0,97 | 0,72 contra 0,96 | sigue (p 0,005) | **desaparece** (p 0,06 y 0,23) |
| Tendencia del día | 0,43 contra 0,49 | 0,44 contra 0,50 | sigue | sigue (p 0,03 y 0,005) |
| Autocorrelación 15 min | −0,035 contra +0,012 | −0,016 contra +0,018 | sigue | sigue en ES (0,005), al borde en NQ (0,09) |

Lo que aporta gamma es si el día **sigue o revierte**. El tamaño del día ya lo dicen los días previos.

## B. Dónde se aplica
Las familias de índices guardadas, sobre 401 estrategias limpias con datos en los dos estados (ganancia media en desvíos por día):

| Familia | Gamma alta | Gamma baja |
|---|---|---|
| Ruptura previa (55) | −0,02 | **+0,21** |
| SOM y Franklin, tendencia intradía (57) | −0,05 | **+0,16** |
| Módulos de tendencia T (67) | +0,04 | +0,11 |
| Pistas de octubre y noviembre (36) | −0,06 | +0,06 |
| IBS, comprar caídas (23) | −0,07 | +0,15 |

- Cuanto más tendencial es una estrategia, más mejora con gamma baja: correlación −0,60 (p 0,01) y se mantiene quitando VIX y el día previo (0,58). No son independientes entre sí: el p sale de correr la serie, no de contar estrategias (se usaron 453).
- **Las que revierten no mejoran con gamma positiva**, al revés del reel. IBS también prefiere la negativa.
- Metales, energía, bonos y divisas: nada, como debía ser.

De las 26 armadas, sólo las rupturas tienen predicción escrita y la cumplen:

| Neto R por operación | Bajo gamma cero | Sobre gamma cero |
|---|---|---|
| **RUPTURA_PREVIA** | **+0,592** (223 ops, 6/6 años) | +0,049 (171) |
| **ORB_NQ** | **+0,179** (399 ops, 8/8 años) | +0,105 (299) |

Las dos juntas, mismo riesgo cada una:

| | Todas | Sólo bajo gamma cero | Filtro cualquiera igual de grande |
|---|---|---|---|
| Operaciones | 1.092 | 57 % | 57 % |
| Sharpe desde 2020 | 2,12 | 2,07 | 1,62 (p 0,025) |
| Peor caída, en desvíos | 11,8 | **5,7** | 10,1 (p 0,015) |
| Ganancia por mes, en desvíos | 3,59 | 2,85 | – |

- **No sube el Sharpe:** saca 43 % de las operaciones, pierde 20 % de la ganancia y corta la caída a la mitad. Sirve donde manda la caída, como una cuenta prop.
- Diferencia 0,16 desvíos, p 0,010 a una cola. Con la foto sola de la víspera (p 0,010) o el GEX público (p 0,005) la diferencia se repite, pero ahí la caída ya no le gana al azar con claridad (p 0,10 y 0,20).
- No depende del nivel exacto: correr gamma cero ±0,5 % da casi lo mismo (−0,55 y −0,45 en RUPTURA). Es un estado, no una línea.
- Vale en compras y en ventas.
- `PRE_FOMC`, `PCR30` y `ENERGIA_AL_REVES` también dieron p < 0,05, sin predicción escrita: la primera se va al quitar VIX, la segunda al mover el nivel 0,5 % y la tercera no tiene mecanismo. No se usan.

## C. Reglas propias del archivo: ninguna
| Regla (4 índices) | Bruto ATR | Neto | Con niveles de otra fecha |
|---|---|---|---|
| Rechazo de pared de puts, gamma + | −0,017 | −0,049 | +0,013 |
| Rechazo de pared de calls, gamma + | +0,010 | −0,021 | −0,006 |
| Ruptura de pared de puts, gamma − | −0,024 | −0,055 | −0,010 |
| Ruptura de pared de calls, gamma − | +0,027 | −0,005 | +0,026 |
| Cruza gamma cero hacia abajo | +0,011 | −0,022 | −0,007 |
| Cruza gamma cero hacia arriba | +0,014 | −0,019 | +0,012 |

Ninguna cubre el costo ni le gana a una pared prestada (p 0,13 a 0,81).

## Límites
- Las dos rupturas se eligieron en DESC y ya gastaron REP y HOLDOUT. Cómo se reparten ahí por gamma no se miró. Leerlo con el filtro congelado tendría 72 % de potencia si el efecto es entero y 36 % si es la mitad.
- La posición de los dealers se supone (calls suman, puts restan). Nuestra gamma de SPY y el GEX público coinciden en el orden (0,69), no en el signo: acá 39 % de días positivos, allá 91 %. **«Gamma cero» depende del proveedor;** el puesto dentro del año es más comparable.
- Una sola versión del filtro por estrategia. Variantes: 26 × 4 estados, 6 reglas propias y 3 filtros de la canasta.

## Errores encontrados en el camino
- El precio de SPY deducido de las opciones salía mal en casi 100 días (108 en vez de 167): cotizaciones sin mercado. Corregido con la mediana de la cadena.
- La primera tabla de rupturas usaba una foto vieja para 2026. Corregido.
- **La memoria de la sinapsis tiene 19 filas que no son estrategias:** agrupan operaciones por cómo terminaron (`EOD_CLOSE`, `TRAIL_SL`, `Conditional1530ET`), con Sharpe de hasta 7. Acá se sacaron y nada cambia; hay que sacarlas también de `edgelab/sinapsis`.

Detalle: `ESTRATEGIAS.csv`, `FAMILIAS.csv`. Rehacer: `niveles.py`, `estrategias.py`, `a_fondo.py`, `canasta_rupturas.py`; opciones en la dirección de `tools/download_options_gex_history.py`.
