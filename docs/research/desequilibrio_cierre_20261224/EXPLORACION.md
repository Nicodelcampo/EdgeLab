# Venta apurada al cierre como interruptor de la noche: el efecto existe, el volumen no agrega nada

Estado: EXPLORACION (sólo DESC). 12 variantes miradas: ES y NQ, tres ventanas, dos interruptores. Todo en ATR de 20 sesiones.
Herramienta: `medir.py`; tabla completa en `TABLA.csv`. Idea de la Fed de Nueva York (julio de 2026), ver `docs/research/auditoria_seis_agentes_20261224/web_futuros.md`.

Señal: volumen firmado 15:15–16:15 en el 20 % más vendedor de las 252 sesiones previas. Se compra a las 18:05.

| Mercado y ventana | Noches | Bruto | Neto | t | Otras noches, neto | Noches tras una caída de precio, neto | Neto desde 2018 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ES 18:05–03:00 | 528 | 0,040 | 0,007 | 0,66 | −0,024 | 0,025 | −0,005 |
| ES 02:00–03:00 | 539 | 0,014 | −0,020 | −4,60 | −0,035 | −0,033 | −0,012 |
| ES 18:05–09:25 | 527 | 0,043 | 0,010 | 0,62 | −0,013 | 0,029 | −0,010 |
| NQ 18:05–03:00 | 483 | 0,030 | 0,008 | 0,76 | −0,006 | 0,051 | 0,009 |
| NQ 02:00–03:00 | 511 | 0,008 | −0,015 | −3,58 | −0,024 | −0,017 | −0,005 |
| NQ 18:05–09:25 | 487 | 0,051 | 0,029 | 1,73 | 0,001 | 0,044 | 0,035 |

- El mecanismo se ve: tras una venta apurada la noche rinde más que las otras en las 6 combinaciones.
- No alcanza para operar: en ES el neto es casi cero y negativo desde 2018, igual que lo que reporta la Fed. NQ entero da t 1,73 y es la mejor de 12.
- **El volumen firmado no agrega.** Las noches con caída de precio igual de rara, sin venta apurada en volumen, rinden más en 4 de las 6. Una idea vecina, con la caída de 15:55 a 16:45, ya está como pista en `F-POSCIERRE-NOCHE-INDICES`.
- El segundo interruptor (dispersión alta) mejora poco y no cambia la conclusión.
- No se probó sobre las operaciones de PÁNICO ni de C2VZ: se midió la noche completa.

Qué sigue: cerrada como interruptor con volumen por minuto. El signo por minuto es una aproximación; con volumen real por lado sería otra prueba.
