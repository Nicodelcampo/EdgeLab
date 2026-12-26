# Grupos en cripto: no arman una canasta, y una pista vieja miraba el futuro

Estado: EXPLORACION, sólo DESC (40 meses, 2020-10 a 2026-07). No se leyó REP ni HOLDOUT.
Frecuencia: sobran operaciones (157.617 entre todas las celdas); lo que falta es ventaja.
Lectura en dos preguntas: ¿gana neto? La canasta elegida, no: −56 pb por operación donde no se eligió. ¿De dónde sale lo que parecía ganar? De usar monedas antes de que entraran en la lista.

Ideas y criterio, escritos antes de medir, en `IDEAS.md`. Variantes: 264 lecturas (11 eventos, alza o baja, 3 salidas, sola o contra BTC, a favor o en contra).

## 1. La canasta de grupos: no pasa
Elegida en media lista de monedas y medios años, medida en las otras monedas y los otros años.

| | Neto por operación | t por mes |
|---|---:|---:|
| **Canasta donde no se eligió** | **−56 pb** | **−1,7** |
| Misma elección con retornos corridos en el tiempo (99 veces) | −4 pb | −0,1 |

p 0,74. Muchas celdas elegidas cambian de signo al pasar de años pares a impares: seguir los golpes gana en unos y pierde en otros.

Dos eventos dieron bruto positivo en las cuatro mitades. Se miraron después, así que valen menos:
- **Comprar las demás monedas contra BTC un día, tras una caída fuerte de BTC:** +155 pb netos por día (t 2,2), pero son 43 días en 40 meses y sin los 5 mejores quedan 32. Opera muy poco.
- **Comprar cuando el flujo compra y el precio baja:** 12 días por mes, +42 pb por día (t 1,5). Contra BTC da −6: es estar comprado en cripto.

## 2. El error de la primera corrida
La primera corrida mostraba celdas con t 4,8. Los archivos de `data/crypto_binance_pit_4h` traen, además del mes en que la moneda está en la lista, **los dos meses anteriores** como calentamiento. Operarlos es elegir hoy monedas que se sabe que van a crecer. Con la lista mensual (`UNIVERSO_PIT.csv`, hecha con los 30 días previos: comprobado en 260 casos) el bruto medio bajó de 24 a 11 pb.

## 3. El mismo error en una pista vigente
`XS_TAKER_FLOW_7D` arma su lista con esos archivos. Sólo DESC, con funding, 10 pb y deriva:

| | % anual | Sharpe | p |
|---|---:|---:|---:|
| Como estaba | 63,1 | 1,15 | 0,024 |
| **Con la lista real** | **31,7** | **0,86** | **0,060** |
| Como estaba, sólo Bybit | 42,4 | 1,10 | 0,043 |
| **Lista real, sólo Bybit** | **25,4** | **0,77** | **0,114** |

El 20 % del peso estaba en monedas que todavía no habían entrado, y daba el 38 % de la ganancia. **Baja de pista a seguimiento.** Sus lecturas de REP y HOLDOUT tienen el mismo defecto y no se rehicieron: sería leerlas de nuevo.

- **`CRIPTO_COMBO` no está afectado:** filtra por la lista del mes (`_elegibilidad_pit_4h`). FC84 y S2I también cargan la lista.
- `cripto_mn_4h1d`, `cripto_mn_ortogonal_db` e `ID17` leen los archivos sin la lista, pero ya estaban descartadas.
- La señal diaria `cripto_taker_7d` de `edgelab/live_swing/senales.py` usa la misma carpeta. No se cambió.

## Avisos
- La moneda que sale de la lista se cierra al último precio del mes.
- El tamaño inverso a la volatilidad se eligió antes de medir; no hay stop.
- Con velas de 4 horas no se ve el deslizamiento de los golpes.
