# RUPTURA_PREVIA_DEBIL — Ruptura del rango previo a la apertura del Nasdaq, salvo con el índice fuerte

Estado: SANA · evidencia: pista de DESC; el filtro nunca se leyó en REP ni HOLDOUT, y los de la regla sin filtro ya están gastados (GENERADO por `python -m edgelab estrategias RUPTURA_PREVIA_DEBIL --write`; se edita `config/estrategias.json`)

El rango de 09:00 a 09:15 se rompe con la apertura; sólo cuando acompañan dos de tres contextos y con stop corto. No opera si la víspera el índice cerró en el tercio más alto de su año contra su media de 20 sesiones: ahí el día va y vuelve.

## La regla

- **Mercados:** NQ, con el costo de MNQ.
- **Señal `CONTEXTO_RUPTURA`:** Al menos `minimo` de tres contextos, conocidos a las 09:30: ayer fue de ida y vuelta (tocó su media de 15 minutos más que la mediana), el VIX no saltó (cambio bajo el percentil 60) y la noche fue para el lado de la ruptura (más de `noche` ATR). El tercero depende del lado: devuelve `lados` (compra, venta). Parámetros: minimo = 2, noche = 0.1, memoria = 250.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo de la sesión completa (18:00 a 16:59). Se reinicia después de un hueco de más de 5 días.
- **Filtro `INDICE_DEBIL`:** sólo opera si esto se cumple. El índice no viene fuerte (`puesto_indice` hasta `hasta`). Pensada como `filtro` de estrategias que siguen el movimiento: con el índice fuerte el día va y vuelve. Con `hasta` 1/3 deja sólo los días débiles. No sirve para las que compran caídas. Parámetros: desde = 0.0, hasta = 0.6666666666666666, fuente = precio, media = 20.
- **Entrada:** disparador `ruptura_rango` desde las 09:30 NY: Primer cierre de `vela` minutos fuera del rango de los primeros `rangos` minutos de la ventana: uno por rango y sólo si llega antes de `hasta` minutos. Pide salir con `salida_vwap` cierres seguidos del otro lado del VWAP de la ventana (0 = nunca). `antes`: el rango arranca esos minutos antes de la ventana y una ruptura ya hecha al abrirla se opera con su primera vela. `veces`: rupturas nuevas que se toman por rango (hay que volver adentro o cruzar al otro lado). Parámetros: rangos = 15, vela = 15, hasta = 330, salida_vwap = 2, antes = 30, veces = 1. Entra en la apertura del minuto siguiente, hasta 2 por sesión y de a una.
- **Salida:** a mercado a las 15:55 NY.
- **Stop:** 0.15 U desde la entrada; con hueco sale en la apertura.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = la distancia al stop)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 300 | 6.5 | +0.535 | 0.043 | +0.492 | — | 3.6 | +0.575 / +0.378 | +0.492 | +0.241 | +0.367 | +0.481 | 0.003 |

## Fallas y cuidados

- Reemplaza a RUPTURA_PREVIA, no se suma: son las mismas operaciones filtradas.
- En DESC opera un tercio menos y gana lo mismo o algo más por mes, con menos caída.
- Antes de 2020 pierde neta: el costo se comía la ventaja. El número es de 2020 en adelante y esa fecha se eligió mirando.
- Gana pocas veces y con stop corto: el deslizamiento en la apertura no está medido.
- Desde 2025 rinde menos de la mitad y casi toda la ganancia son tres días: va a papel antes que a una cuenta.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `RUPTURA_PREVIA_DEBIL.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad RUPTURA_PREVIA_DEBIL archivo.csv`.
