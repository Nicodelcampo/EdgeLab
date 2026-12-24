# Filtros de la web y Substack, y un minuto de futuro en el panel de NT8

Estado: EXPLORACION (sólo DESC; nada nominado, REP y HOLDOUT sin tocar).

## Resultado
1. **Ningún filtro nuevo pasa.** Se miraron 70 conocidos antes de las 09:30 (57 + 13) sobre 14 módulos de NQ, contra el mismo filtro corrido a otras fechas. El mejor tiene p 0,013 suelto y 0,59 corregido por cantidad.
2. **El que parecía bueno era un error de reloj.** «El mercado se mueve a favor justo antes de abrir» daba p 0,003 (0,007 corregido). Con la hora correcta da 0,26.
3. **El error estaba en `edgelab/forja/datos.py` y en el panel de trabajo de estas semanas.** Está corregido y tiene prueba.

## El error
- Los parquet `m1nt8` rotulan cada vela por su **inicio**: la de 09:30 trae el volumen de la apertura (NQ, mediana 4.182 contra 674 a las 09:29) y la sesión va de 18:00 a 16:59. Verificado en 16 mercados.
- El panel les restaba un minuto, como si llevaran la hora de cierre. Su «precio de las 09:30» era el de las 09:31.
- Dentro del panel sólo corre todo un minuto. Al cruzarlo con otra fuente (módulos, Dukascopy) deja ver un minuto del futuro.
- Se detectó porque el efecto crecía al acercarse a la entrada y casi desaparecía sin el último minuto.

## Qué cambia en lo ya medido (todo DESC)
| | Reloj viejo | Reloj correcto |
|---|---:|---:|
| ORB NQ con contexto, regla congelada: neto / Sharpe | +0,127 R / 2,60 | **+0,126 R / 2,45** |
| ORB NQ con contexto, panel: Sharpe | 2,04 | 2,02 |
| V con contexto, panel: Sharpe | 1,68 | 1,85 |
| Contexto en 14 módulos: p | 0,021 | **0,24** |
| Contexto en módulos sin W: p | 0,003 | 0,039 |
| Sharpe de la canasta de 14, sin y con contexto | 0,79 → 1,22 | 0,75 → 0,90 |

ORB con contexto donde no se eligió, reloj correcto (p del bruto): NQ 2008–17 0,008; ES 0,007 en las dos épocas; YM 0,013 en las dos; RTY 2018+ 0,018. Neto positivo sólo desde 2018, igual que antes.

- **Se sostienen** ORB y V con contexto. El robot de papel usa la hora propia de NinjaTrader y está bien.
- **Se debilita** «el contexto sirve para cualquier módulo». Queda «ayer de ida y vuelta» (p 0,010 sin W, 0,055 con todos).
- **V en 18 años no se afecta:** tomó bien la hora. T+R+Z tampoco: entra al precio de apertura correcto.
- **La lectura de REP del ORB** se hizo con el rango un minuto corrido. No se repite: está gastada y no pasó.
- **Sin recalcular:** los barridos de `forja`, matriz, cien ideas, voto y paredes. Los que dieron nada no se reabren por un minuto. Un sobreviviente que se quiera usar se recalcula antes. Los índices europeos comprados con señal de EE. UU. ya estaban descartados.

## Qué se leyó
| Fuente | Idea | Qué pasó acá |
|---|---|---|
| Alpha Algo Trading (Kaufman) | saldo de los saltos de apertura, 40 y 20 días | p 0,14; el saldo de 10 días, 0,06 |
| Empirica Lab, backtestsnotsignals | compresión de Bollinger en Keltner; ADX | p 0,63 y 0,61 |
| Quantish | no operar miércoles ni viernes (opciones SPX) | los días de la semana no ayudan |
| Concretum | gamma no mejora la tendencia intradía; horario de las tendencias | de pago; gamma ya estaba cerrada |
| Chuk 2026 (vía Harbourfront) | ORB de 30 minutos en NQ, sólo compra | sirve desde 2020, no antes: coincide con lo nuestro |
| Algomatic, backtestsnotsignals | probar el filtro contra sí mismo en otras fechas y contar los intentos | es la vara que ya usamos |

La cuenta de Substack no tiene las publicaciones pagas; se usó sólo lo gratuito.

## Lectura
Un filtro más sobre los mismos módulos no trae ventaja. Con estos 70 y los 33 de `factores_transferibles_20261223`, sólo sobrevive el contexto del ORB y de V. Lo siguiente es el papel de esas reglas y mecanismos distintos, no más filtros.

## Archivos
`filtros.py` y `prueba.py` (57), `tanda2.py` (13), `cobro.py` (efecto en la cartera), `recheck.py`, `otros_ctx.py` y `regla_ok.py` (los dos relojes). Usan el panel local `flujo_20261222`; `RELOJ_VIEJO=1` reproduce el error.
