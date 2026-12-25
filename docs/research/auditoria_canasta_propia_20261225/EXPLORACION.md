# Auditoría de la canasta propia: qué enseña y a qué se puede llevar

Estado: EXPLORACION (sólo DESC)
2026-12-25. Canasta: `ORB_NQ`, `RUPTURA_PREVIA`, `ORO_MADRUGADA`, `DEVUELVE` (MES) y `REVERSION_DE_DIA` (MYM y M2K). Un micro por pata, 636 días de junio de 2019 a 2026.
Miradas nuevas: 156 casillas de traslado, unas 40 de reversión, 10 salidas del oro, 2 de salto afuera, 7 repartos.

## Respuesta
1. **Las cuentas están bien hechas**: rehechas operación por operación dan lo mismo. **La evidencia es más floja que el total.**
2. **Lo que funciona no se define por la figura de precio sino por el lugar**: índices de EE. UU., y NQ desde 2020. Tres traslados a otros activos fallaron.
3. **Lo que sí viaja es el estado de miedo**: las reversiones pagan con el VIX arriba de 22, también en años y países que no las eligieron.

## Auditoría
| Pata | USD/mes | t | Sin 10 mejores días | Años + de 8 | Antes de jun-2019 |
|---|---:|---:|---:|---:|---|
| `ORB_NQ` | 530 | 2,4 | 165 | 7 | casi cero |
| `RUPTURA_PREVIA` | 621 | 2,9 | 204 | 6 (sin operar en 2019) | pierde |
| `ORO_MADRUGADA` | 310 | 2,2 | 11 | 6 | +0,010 rangos, t 0,3 |
| `DEVUELVE` MES | 333 | 1,7 | −78 | 3 | +0,051 ATR, t 1,5 (4 índices) |
| `REVERSION_DE_DIA` | 235 | 1,7 | −26 | 5 | +0,135 ATR, t 2,1 (4 índices) |
| **Canasta** | **2.029** | **4,0** | **1.094** | **6** | |

- **2020 y 2025 hacen el 70 % de la ganancia.** 2019 y 2021 pierden.
- **Peor caída: 7.751 USD**; `DEVUELVE` sola, 5.942. Una cuenta de 50K permite 2.000: muchas cuentas se queman aunque la canasta gane.
- Los USD están a precio de hoy. A precio de cada época son 1.121 por mes, no 2.029.
- Son tres apuestas, no cinco: ruptura de NQ (0,49 entre sí), rebote de índices (0,70) y oro.
- El t no descuenta que las reglas se eligieron con estos mismos días.

## Qué se probó con lo aprendido
| Pregunta | Resultado | Fallo |
|---|---|---|
| ¿Las reversiones pagan sólo con miedo? | VIX > 22: `DEVUELVE` +0,134 (t 2,2) antes y +0,160 después; con VIX menor +0,015 y +0,005 | **sirve** |
| ¿Y en seis índices de otros países? | con VIX > 22 +0,034 y +0,074; con menor −0,046 y −0,026 | mismo signo, t 0,6 y 0,8: débil |
| Salto rechazado en NQ (`../reglas_propias_huecos_20261225`) | correlación 0,05 con ORB en estos días; mejora el reparto | **sirve, sólo desde 2020** |
| Salto rechazado en seis índices de afuera | 1.944 casos, bruto −0,002, neto −0,032 | no viaja |
| Seguir a Asia o a Europa en 13 mercados | 10 de 156 casillas ganan en las dos épocas; ninguna con t mayor que 1 en las dos | no viaja |
| Salir antes del oro | parecía hecho a las 09:30; con toda la muestra no | no |
| Entrar más tarde en el rebote | `DEVUELVE` baja de +0,051 a +0,011 antes de 2019 | no |
| Ruptura el mismo día y lado que `DEVUELVE` | +0,252 (19 casos); antes +0,016 (57) | muy pocos casos |

## En cuentas (mitad de la ventaja, dos sorteos; Lucid Flex 50K, 12 meses)
| Reparto | Ops/mes | Media | Mediana | Pierde |
|---|---:|---:|---:|---:|
| Actual, 2 cuentas | 29,2 | 2.076 a 2.175 | 857 a 1.032 | 29-33 % |
| Sin el oro | 25,3 | 1.750 a 1.851 | 665 a 805 | 34-35 % |
| **Más `HUECO_RECHAZADO` en la cuenta B** | 33,2 | 2.352 a 2.604 | 1.238 a 1.714 | 27-28 % |
| Lo mismo, reversiones sólo con VIX > 22 | 30,9 | 2.357 a 2.503 | 1.336 a 1.499 | 27 % |

`HUECO_RECHAZADO` se eligió en NQ y desde 2020 después de ver los números: acá entra inflado.

## Qué análisis abre, en orden
1. **Miedo como interruptor común.** Medir todas las reversiones del repo con VIX > 22 y sin él, con el umbral fijo, y juntar países para tener casos.
2. **Por qué NQ desde 2020.** Tres reglas distintas de NQ se prenden en el mismo año. Si la causa se puede medir (volatilidad, volumen de opciones del día, agitación de la apertura) sirve de interruptor; si no, puede apagarse sin aviso.
3. **Otros momentos del día en NQ**, no otros activos: 09:30-09:45 y 10:30 ya pagan. Faltan los que siguen a una ruptura fallida y a un salto aceptado.
4. **No seguir** trasladando figuras de precio a metales, energía, bonos, monedas ni índices de Europa y Asia.

`hueco_afuera.py` usa los lectores de `../pistas_datos_no_vistos_20261225`. Las operaciones salen de `docs/estrategias/*.csv.gz`.
