# Avisos de miedo de pocas operaciones: sólo el domingo agrega algo, y no alcanza (2026-12-30)

Estado: EXPLORACION (sólo DESC desde 2011; REP y HOLDOUT sin abrir). Se miraron 5 avisos, más 1 versión vista después y 3 cortes de años.

Frecuencia: de 0,5 a 2,4 días por mes.

Lectura en dos preguntas: **Pregunta 1, ¿gana neto?** Los cinco, aunque VIX9D casi nada. **Pregunta 2, ¿de dónde sale?** En cuatro, de comprar índices con miedo, que la canasta ya tiene. En el domingo, del aviso: comprar o vender otros domingos con miedo da 0,065 contra 0,225.

| Aviso | Días | Neto por operación (rangos) | t | Mismo lado, otro día con miedo | t propio | Canasta (Sharpe 2,67) | Resultado |
|---|---:|---:|---:|---:|---:|---:|---|
| **Domingo** | 59 | +0,225 | 3,0 | +0,065 (p 0,010) | 2,07 | 2,79 | PASA la vara escrita |
| IBS y refugio | 129 | +0,171 | 1,9 | +0,091 (p 0,14) | 1,65 | 2,78 | débil |
| IBS y estrés | 82 | +0,219 | 1,8 | +0,093 (p 0,10) | 1,87 | 2,76 | débil |
| Refugio sin IBS | 256 | +0,153 | 2,4 | +0,095 (p 0,07) | 0,24 | 2,59 | no suma |
| VIX9D | 107 | +0,067 | 0,9 | +0,095 (p 0,64) | −0,14 | 2,50 | no suma |

## Por qué no pido REP para el domingo
- **Depende de los años.** El plan no decía desde cuándo medir: usé 2011 porque ahí empiezan las opciones de la canasta. Con 2008-2010 baja a +0,169 y t propio 1,64: ya no suma. Sin 2020, t propio 1,57.
- **Depende de pocos días.** Sin los cinco mejores queda en +0,055.
- **No sirve en una cuenta prop.** Sumado a ORB_NQ, con 30 % de lo ganado, resta 646 USD en 12 meses.
- **Potencia baja.** REP y HOLDOUT traerían unos 40 días: con 30 % de la ventaja se vería menos de 1 vez de cada 5.
- Con todo achicado al 30 %, la canasta pasa de 0,80 a 0,84: casi lo mismo.

Sólo compras (+0,361, 40 días) se vio después de medir y no decide.

## Error propio corregido (K86)
La primera corrida contaba también las sesiones sin aviso. Se vio por la cantidad de operaciones. Quedó `fichas.avisos` y una prueba que frena a cualquier script que no las separe.

## Qué sigue
Nada con esta idea. El domingo queda en seguimiento para capital propio, sin gastar lectura.
