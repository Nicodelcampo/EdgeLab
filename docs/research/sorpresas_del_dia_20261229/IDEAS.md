# Sorpresas del día: el golpe que nadie tenía en la agenda (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC, 16 futuros.

**Por qué ahora:** lo que se conoce de antemano (fechas, horarios, índices diarios) ya se midió y vale lo que cuesta. Una noticia sin aviso agarra a todos mal puestos y los obliga a operar durante horas.
**Qué ya se midió y no se repite:** datos programados y su sorpresa, adelanto y rezago entre mercados sin golpe, ir contra golpes en horas flacas, golpes de índices en Asia.

## Qué es una sorpresa (una sola definición para todos)
- Movimiento de 5 minutos, dividido por lo normal **de ese mercado a esa hora** (60 sesiones previas).
- Es golpe si supera el percentil 80 de los máximos diarios de las 250 sesiones previas **de ese mercado**, y mide 0,15 rangos diarios o más. Así el umbral se adapta solo a cada activo.
- **Sin aviso:** el minuto que más movió no cae en un cuarto de hora ni en el minuto siguiente. Los datos y las aperturas salen en cuartos de hora: esos son el control.
- Se toma el primero de cada sesión, entre 18:30 y 14:30. Se entra en el minuto siguiente al que confirma; salida a las 3 horas o 15:55, lo primero. Stop de 1 rango.

## Las doce reglas
| # | Regla | Quién está obligado | Qué se hace | Control |
|---|---|---|---|---|
| 1 | SIN_AVISO | Fondos grandes que reparten la orden en horas | Seguir el golpe en su mercado | golpe en cuarto de hora |
| 2 | BONOS_A_BOLSA | Fondos que ajustan acciones cuando salta la tasa | Golpe en ZN: seguir en los 4 índices el signo del bono, si el índice no se movió (menos de 0,1 rangos) | el índice ya se movió para ese lado |
| 3 | CRUDO_A_BONOS | Cobertura de inflación | Golpe en CL: ir al revés en ZN y ZB | golpe de CL en cuarto de hora |
| 4 | HUIDA | Reducción de riesgo de todas las posiciones | Golpe a la baja en ES con al menos 2 de ZN, GC y 6J subiendo 0,1 rangos en esos 5 minutos: vender los 4 índices | golpe a la baja sin refugio |
| 5 | SOLO_BOLSA | Nadie más tiene que vender: fue una orden grande | Golpe en ES y ninguno de ZN, GC y 6J se movió: ir en contra en los 4 índices | HUIDA |
| 6 | SALTA_EL_YEN | Quien pidió yenes prestados cierra todo | Golpe al alza en 6J: vender los 4 índices | golpe a la baja en 6J, comprar |
| 7 | ORO_A_PLATA | Quien opera el par ajusta la pata lenta | Golpe en GC y plata movió menos de 0,1 rangos: seguir en SI | la plata ya se movió |
| 8 | GOLPE_DE_NOCHE | El que estaba durmiendo opera a las 09:30 | Golpe sin aviso entre 18:30 y 08:00 que a las 09:30 conserva más de la mitad: seguir en índices 09:31 a 15:55 | misma distancia sin golpe |
| 9 | SIGUEN_OPERANDO | El volumen dice que la orden no terminó | 30 minutos después, volumen de más del triple de lo normal y precio a favor: seguir | volumen normal (menos de 1,5) |
| 10 | SEGUNDO_GOLPE | Liquidación o noticia que se desarrolla | Otro golpe del mismo lado dentro de 2 horas: seguir | segundo golpe del lado contrario |
| 11 | FALSA_ALARMA | Los que persiguieron el golpe quedaron atrapados | El golpe se devuelve entero dentro de 30 minutos: seguir la devolución | se devuelve más de la mitad pero no entero, a los 30 minutos |
| 12 | TODOS_A_LA_VEZ | Noticia grande: todas las carteras se ajustan | Golpe sin aviso en 3 clases o más en 10 minutos: seguir en cada mercado golpeado | golpe en una sola clase |

## Qué tiene que pasar (fijado ahora)
Bruto mayor que el costo; neto t 2,5 o más; a favor antes y desde 2018; más que su control; bruto sobre el 95 % del mejor de las doce al azar (signo sorteado por día); positiva en más de la mitad de sus mercados. Lo que no pasa se cierra.
