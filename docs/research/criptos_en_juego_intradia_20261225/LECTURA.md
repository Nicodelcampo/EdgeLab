# Criptos en juego, intradía: qué se va a mirar (escrito antes de medir)
Estado: EXPLORACION, sólo días DESC.
Fecha: 2026-12-25. Carril EXPLORAR, sólo días DESC (UTC). Agente 2 de la noche.

## Datos
Velas de 15 min y funding de todos los perpetuos USDT de Binance (vivos y dados de baja; 930 carpetas), 2020–2026, meses con días DESC.
Open interest cada 5 min (se guarda cada 15) desde 2021-12 para las 60 más negociadas cada día. Fuente: data.binance.vision.
Lista de cada día: mediana del volumen de los 10 días DESC anteriores (nunca el día mismo). Fuera: estables, índices, acciones y metales
tokenizados (lista del repo más las que casi no se mueven el fin de semana).

## Con qué se elige y con qué se prueba
- ELEGIR: meses DESC alternados (1.º, 3.º, 5.º…) entre 2020-08 y 2025-08.
- PROBAR (una sola vez, tanda 3): los otros alternados.
- RECIENTE (aparte, se lee junto con la prueba): 2025-11, 2026-02, 03, 05 y 07.

## Lo que ya sabíamos
- Repo: a 1 h, flujo taker 8 h, funding por hora, BTC→alts, ruptura de Asia y compresión no pagan (−7 a 16 pb brutos). Vender la euforia
  pierde 35 pb brutos: la euforia sigue. Todo se midió con las 20 mayores; la lista ancha y el OI a escala de horas no se miraron.
- Trabajos leídos: `funding-rate-alpha` (791 contratos con bajas: funding alto → sube en las horas siguientes desde 2024, 9–11 pb; cobrar el
  funding pierde porque el precio se come más que el cobro); BTC tras funding muy negativo, +50 pb en 24 h (2019–2026, sin costos);
  simplemarkets (ruptura de 13:30 UTC en BTC/ETH: +4 pb brutos, no paga); daru.finance (832 contratos: los nuevos no rinden distinto, 12.555
  reglas mecánicas pierden netas); Zaremba y otros 2021 (reversión diaria en ilíquidas, impulso en las grandes); Bianchi, Babiak y Dickerson
  (la reversión es pago por dar liquidez, mayor en chicas) — de estos dos sólo pude leer el resumen; Shen y otros 2022 (impulso intradía en BTC).

## Familias (lista cerrada) y mecanismo
1. **En juego**: volumen de la primera hora o dos ≥ 3 veces lo normal; ruptura de ese rango; anclas 00, 08 UTC y 9:30 NY; con y sin BTC a favor.
2. **Precio × OI** a 1 y 4 h: movimiento ≥ 2 desvíos con OI +3 % (posiciones nuevas) o −3 % (cierre forzado); 4, 12 y 24 h después.
3. **Cobro del funding**: tasa extrema (3, 8, 15 pb) por signo; 2 h antes, y 2, 8 y 24 h después, con el cobro incluido.
4. **Amplitud**: ≥ 20 % o 40 % de la lista rompe su rango de 24 h a la vez; comprar líderes, rezagadas o todas; 4 y 12 h.
5. **Hora del día en corte transversal**: ordenar por retorno de 2, 8 y 24 h a las 00, 08, 14 y 21 UTC; 4 y 8 h; semana y fin de semana.
6. **Contratos nuevos**: vender o comprar desde la hora 1, 4, 24 y 72 por 24 h; primeros 14 días; ruptura de las primeras 4 h.
7. **Reversión neutral** de 15 min, 1 h y 4 h por tamaño de moneda, con volumen raro o bajo.
8. **Agresión compradora** de 1 y 4 h, cruda y descontado el precio (absorción).
9. **Euforia y derrumbe**: seguir la moneda que se movió ≥ 3 o 5 desvíos en 1 u 8 h con volumen ≥ 3 veces lo normal; 4, 8 y 24 h.

## Cómo se mide
Señal con velas cerradas; entrada en la apertura de la vela siguiente. Costo base ida y vuelta: 12 pb BTC/ETH y 20 el resto (el usado en el
repo; `edgelab/costos.py` no tiene perpetuos cripto), y además 0, 5, 10 y 15 pb por lado. Funding siempre incluido.
Placebo: el retorno medio de la lista en la misma ventana y el mismo lado (es el promedio exacto de elegir monedas al azar a esa hora).
Error estándar agrupado por día. Pasa a prueba lo que gana neto, le gana al placebo y tiene vecinas parecidas; máximo 3 reglas.

Las reglas elegidas y congeladas antes de cada lectura están en `CONGELADAS.md`.
