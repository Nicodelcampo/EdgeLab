# Gamma, vanna, charm y 0DTE: qué se descartó bien, qué mal y qué nunca se midió (2026-12-27)

Estado: EXPLORACION (sólo DESC; nada nominado). Plan escrito antes en `IDEAS.md`.

Frecuencia: de 0,2 (Fed) a 7,5 días por mes, en cuatro índices.
Lectura en dos preguntas: Pregunta 1, ninguna regla de griegas gana neto con respaldo. Pregunta 2, el flujo obligado del cierre existe y sale de la gamma, pero mueve menos que el costo; en charm, vanna y 0DTE no aparece nada.

**Cuánto se miró:** cinco rondas, unas 40 versiones de reglas con sus controles; 7 medidas de gamma a 6 horas; 4 condiciones sobre 19 reglas; gamma por época en 16 reglas, con dos cálculos.

## Dictamen por concepto
| Concepto | Qué se había hecho | ¿Bien? | Qué da ahora |
|---|---|---|---|
| Gamma para elegir dirección | descartado el 17-dic con el GEX público | **bien** | con gamma propia al precio actual, seguir la primera hora da +0,037 bruto y +0,004 neto (t 0,2); la pendiente a esa hora es cero |
| Momentum del cierre (Baltussen) | descartado el 5-dic, sin gamma | **bien**, le faltaba la gamma | sumando gamma, ETF y charm: bruto +0,020 (t 3,1; ninguna de 60 cadenas de otra fecha lo iguala), costo 0,031, neto −0,011. Desde 2018, bruto +0,008 |
| Gamma baja como filtro de reglas que siguen | pista viva; un sustituto falló en REP y HOLDOUT | **bien no usarlo** | servía hasta 2021 y no desde 2022 (tabla de abajo) |
| Paredes y cruce de gamma cero | descartadas el 23 y 26-dic | **bien** | no se rehízo |
| Imán de strikes al vencer | una prueba con un solo strike | **bien**, prueba pobre | con todos los strikes y el supuesto de Adams: bruto +0,003, neto −0,027 |
| Charm | descartado en una línea, sin datos | **motivo malo, conclusión correcta** | bruto −0,004; en días tranquilos +0,001; de noche +0,022, igual que cualquier otra noche |
| Vanna tras el dato | propuesta en octubre, **nunca corrida**; sí se había medido comprar días de dato | **omitida** | −0,019 a las 08:45 y −0,022 a las 09:45, brutos |
| Vanna con la caída real del VIX en la apertura | nunca | **omitida** | bruto −0,008, neto −0,044 |
| 0DTE: vuelta en 30 minutos | propuesta en octubre, **nunca corrida** | **omitida** | con precio, 0,000 a 0,002 bruto contra 0,030 de costo; con órdenes reales en los cuatro índices (579 operaciones, julio a noviembre de 2025), +0,002 contra 0,012 |
| Precio de las opciones (`SKEW25`, `PCR30`, `PRIMA_QQQ`) | pistas; REP y HOLDOUT gastados en la canasta, sin conclusión | **bien usado** | no se rehízo; es lo único de opciones que mostró ventaja neta en DESC |

Unidad: rangos medios de 20 días por operación.

## Un defecto de datos encontrado, que no cambió nada
Los estudios viejos usaban el interés abierto de la víspera. El del día ya está publicado antes de abrir, y desde 2022 trae entre 18 y 45 % más en lo que vence ese día. Corregido, la gamma relativa de las 10:00 es casi la misma (parecido 0,98). Los descartes anteriores no dependían de eso.

## Por qué el filtro de gamma dejó de servir
16 reglas que siguen el movimiento, neto por operación:

| Etapa | Gamma alta | Resto | Reglas mejores sin gamma alta |
|---|---|---|---|
| Antes de 2018 | −0,020 | +0,014 | 14 de 16 |
| 2018 a 2021 | +0,001 | +0,031 | 15 de 16 |
| **Desde 2022** | **+0,020** | **+0,028** | **9 de 16** |

- Con toda la historia parece bueno (t −2,7; p 0,017 contra gamma corrida en el tiempo), pero con VIX y tendencia de 20 días al lado baja a t −0,8.
- Con la gamma del proveedor da lo mismo: t −3,0 en total, −1,2 con los controles y −0,2 desde 2022. Ahí mejora 13 de 16 reglas en vez de 9, por muy poco.
- El cambio coincide con los vencimientos diarios. Es una explicación posible, no probada.
- Un filtro que sólo mira toda la historia lo habría aprobado.

## Vías que se habían salteado
| Vía | Resultado |
|---|---|
| Devolver al día siguiente el flujo obligado del cierre (18:05 → 15:55) | los cuatro índices a favor, +0,020 neto y +0,045 desde 2018 (t 1,4). El flujo importa: un día grande con flujo devuelve +0,094 bruto y sin él −0,037 (p 0,017). **Pero es PÁNICO con otro nombre:** con miedo gana +0,142 en los días que ya son PÁNICO y +0,008 (t 0,25) en el resto |
| Seguir las posiciones nuevas de clientes | −0,030 bruto: no |
| Comprar la semana del vencimiento, vender la siguiente | −0,009 y −0,101 netos: no |
| Opciones de oro, bonos y petróleo | no hay cadenas gratuitas con interés abierto |

Lo útil: explica por qué gana PÁNICO. Compra lo que otros vendieron obligados al cierre.

## Lo único que quedó anotado
**Fed: vender a las 14:45 y salir 15:55.** Es lo contrario de lo que predice la vanna. Neto +0,137 (t 2,0), los cuatro índices a favor, mediana +0,125; desde 2022, +0,358. En contra: **se eligió al ver perder la compra**, son unas 57 reuniones en 13 años y sin las cinco mejores queda en +0,06 bruto. Revisado después: gana a las siete horas probadas entre 14:05 y 15:30 (t 1,1 a 2,0), en los cuatro índices, y no aparece en oro, euro ni bonos. No alcanza para una cuenta.

## Errores corregidos en el camino
- La gamma de las 10:30 se usó como condición de operaciones que entraban a las 09:30: precio del futuro. Daba t de 6 y 9 en A20 y O; con la del cierre previo, t −1,3 y −0,7. Las tablas son las corregidas.

- El Russell usaba opciones de SPY. Rehecho con las de IWM: ninguna conclusión cambia.
- El umbral de órdenes miraba toda la muestra. Con los 20 días previos, el neto de YM y RTY pasa de +0,012 a +0,008 con poco vencimiento. Al sumar ES y NQ (quinta ronda) queda en −0,005, y −0,010 en total.
- **El signo de la gamma neta no es confiable:** es la resta de dos números enormes y cambia según de dónde salga la volatilidad. El puesto dentro del año sí se parece (0,85 con el proveedor).
- Control independiente en tres fechas: delta, gamma bruta y vanna coinciden con el proveedor y con diferencias finitas, a 4 % o menos.

## Límites
- SPY y QQQ, no SPX, donde está la mayor parte de los contratos del día. Las cadenas llegan a diciembre de 2025.
- No se ven posiciones abiertas en el día, ni quién compró: el signo del creador se supone, de dos maneras.
- La volatilidad intradía no se midió: faltan los minutos del VIX, ya pedidos.

Qué sigue: no gastar más en griegas con estos datos. Reabrir vanna sólo con minutos del VIX, y 0DTE sólo con posiciones intradía de SPX.

Rehacer: bajar `SPY_options.parquet`, `QQQ_options.parquet` e `IWM_options.parquet` (dirección en `tools/download_options_gex_history.py`) como `SPY.parquet`, `QQQ.parquet` e `IWM.parquet`, y `DIX.csv` de SqueezeMetrics, a una carpeta; `exposicion.py` (también con `viejo`), `reglas.py`, `segunda.py`, `tercera.py`, `cuarta.py` (también con `proveedor`), `quinta.py` y `sexta.py`; antes, `ticks_a_minuto.py ES` y `NQ`.
