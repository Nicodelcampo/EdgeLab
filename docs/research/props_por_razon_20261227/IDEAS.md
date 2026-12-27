# Ventajas intradía para props: primero la razón, después la corrida

Escrito antes de medir. Sólo DESC. El REP y el HOLDOUT de estas reglas de NQ ya están gastados: nada de acá se puede confirmar ahí.

## Qué dice el historial
- **Fuera de DESC sólo conservó casi todo seguir la ruptura del Nasdaq en la apertura:** ORB_NQ 86 %, RUPTURA_PREVIA 93 %. Las que compran caídas, metales y energía conservaron entre nada y la mitad (`canasta_total_rep_holdout_20261226`).
- Mecanismos con motivo sobreviven 18 %; mecánicos, 2 %. Con bruto menor que el costo, 10 % o menos.
- La cuenta de 50K no falla por falta de ventaja media sino por riesgo: un MNQ arriesga unos 440 USD contra 2.000 de pérdida máxima.

## Filtro previo: qué se descarta sin correr
| Idea | Por qué no se corre |
|---|---|
| Ruptura en acciones con balance | REP +0,196 %, HOLDOUT −0,075 %; ya gastado |
| ORB en ES, YM, RTY | Es la misma apuesta (0,74 con NQ) y con menos bruto |
| ORB en oro, petróleo, bonos | Bruto 0,03 a 0,08 R contra 0,05 a 0,20 de costo |
| Contexto fuera de índices de EE. UU. | Diferencia +0,002 en nueve mercados |
| Ruptura de BTC con MBT | BTC solo 0,11 de Sharpe desde 2024; 2013-2019 pierde neto |
| ETF apalancados, última media hora | Bruto de 3 a 4 pb, menor que el costo |
| Después de noticias programadas | −0,041 rangos por día, igual que sin noticia |
| Entradas con stop chico | 4 de 120 celdas netas, medido hoy |
| Comprar de noche | Se mueve 530 USD por noche; la cuenta pierde más seguido |

## Lo que queda por razonar: usar la ventaja que sí aguantó
1. **Giro.** Cuando la ruptura con contexto falla (dos cierres del otro lado del VWAP), los que la siguieron tienen que salir. Darse vuelta en ese momento y sostener hasta 15:55. Cobraría en los días malos de ORB.
2. **Contra la ruptura sin contexto.** Si el contexto separa las rupturas que siguen, las que no lo tienen deberían fallar. Días distintos de los de ORB. Cuenta de lápiz: el bruto sin contexto tiene que ser peor que el costo, no sólo cero.
3. **Par.** Comprar NQ y vender ES en la misma ruptura (o al revés). La ventaja es más del NQ que de los demás (bruto 1,5 a 5 veces mayor): si la parte común aporta riesgo y poca ganancia, cubrirla sube lo ganado por dólar de riesgo. 1 MNQ contra 1 o 2 MES.
4. **Misma señal, contrato más chico.** La ruptura del NQ ejecutada con MES, MYM o M2K, con las horas del NQ. Baja el riesgo mínimo de 440 USD.

**Medida:** dólares de hoy por operación y por día, neto de micro, desde 2018 (donde vive la familia); el bruto de 2008 a 2017 como control. Una versión por idea, sin grilla.
**Para seguir:** bruto mayor que 1,5 veces el costo; neto con t ≥ 2 por día; mismo signo en años pares e impares y antes y desde 2022. Las ideas 3 y 4 además tienen que subir el Sharpe de ORB sola.
**Cuenta:** Lucid Flex 50K, 12 meses, con ORB a 0,092 y 0,021 R por día y la pata nueva a la mitad. Tiene que perder menos veces que ORB sola y ganar igual o más.
