# Vender la moneda antes de un desbloqueo grande de tokens

Estado: IDEAS (escrito y subido antes de mirar precios; sólo se contaron fechas). Sólo DESC.

## Motivo
**Quién está obligado y quién paga.** Equipo e inversores compraron a centavos y no pueden vender hasta una fecha escrita en el contrato. El que quiere asegurar la ganancia vende perpetuos antes (se cubre) o vende apenas recibe. El que compra la moneda esos días paga. La fecha es pública, pero aguantar el corto cuesta funding y riesgo de suba violenta: por eso podría no estar del todo en el precio.

**Qué se tiene que ver si es verdad:** la moneda cae contra BTC en la semana previa, más que en otras semanas de la misma moneda; cae más cuanto más grande es el desbloqueo; y cae más si los que reciben son equipo e inversores.

**Evidencia de afuera, dividida:** un estudio en GitHub da +6,3 % por operación en los de 10 % o más, débil en 2026 y con la ventana elegida mirando seis; la réplica de maza.trade da cerca de −1 % la última semana, dentro del ruido; un trabajo de octubre de 2026 (SSRN 7567460) no encuentra respuesta a tres días.

**Qué ya se probó parecido:** `F-CRIPTO-CONTRATOS-NUEVOS-VENDER-NO` (vender recién listadas) y `F-FLUJO-OBLIGADO-POR-ACCION` (vencimiento del bloqueo en acciones, del tamaño del costo). Acá cambia que hay fecha, cantidad y dueño del token, y que se excluyen los primeros 30 días de la moneda.

## Regla
- Calendario: DefiLlama, versión de hoy. Sólo `scheduled` y `cliff`. Se suman los del mismo día. Tamaño = tokens que se liberan sobre los ya liberados dos días antes, sin contar tesorería.
- Mercado: perpetuo USDT de Binance con 30 días o más de vida y 5 millones de USD diarios en los siete días previos a entrar.
- Posición: vender la moneda y comprar BTC por el mismo monto. Entrada 00:00 UTC del día D−7, salida 00:00 UTC del día D. Se paga o cobra cada funding.
- Costo: 10 pb por lado en la moneda y 5 en BTC (30 pb en total). Se informa también con 60.

## Seis pruebas, fijas
| | Evento | Ventana |
|---|---|---|
| **P1 (principal)** | Equipo e inversores, 5 % o más | D−7 a D |
| P2 | Cualquiera que reciba, 5 % o más | D−7 a D |
| P3 | P1, sólo el primero de cada moneda | D−7 a D |
| P4 | Equipo e inversores, 1 a 5 % | D−7 a D |
| P5 | P1, versión más barata de funding | D−3 a D |
| P6 | P1 al revés: comprar la moneda cuando los que se cubrieron cierran | D+1 a D+8 |

## Control
Misma moneda y misma posición en una fecha al azar a menos de 180 días, en DESC, sin tocar la semana previa de otro desbloqueo de 1 % o más. 4.000 sorteos.

## Cuándo pasa
P1 pasa sólo si todo se cumple: neto positivo con t por mes de 2 o más; p contra el control de 0,05 o menos; neto positivo sin los cinco mejores; positivo hasta 2024 y desde 2025; y los de 10 % o más caen más que los de 1 a 5 %. Las otras cinco piden p de 0,01.

**Límite conocido:** el calendario es el de hoy, puede estar corregido. Eso sólo puede ayudar a la regla: si falla, se cierra; si pasa, falta rehacerlo con lo que se sabía en cada fecha antes de pedir REP.

Frecuencia esperada: 104 casos en 46 meses, 2,3 por mes. No llega sola al mínimo de 4; sólo serviría como tercera fuente junto a CRIPTO_COMBO.
