# Fundamental estandarizado por sorpresas: la información es real, pero se absorbe en minutos

Estado: EXPLORACIÓN cerrada el 2026-12-26. Sólo DESC, 2007 a abril de 2025; REP y HOLDOUT sin mirar. Reglas y límites en `DISENO.md`.

**Resultado.** Intradía: no sirve. De varios días: no hay pista suficiente.

## Qué se miró
15 futuros. **544 medidas intradía y 30 de varios días** más dos canastas.

## Intradía
- La sorpresa mueve el precio en el sentido esperado en los primeros 5 minutos: t entre 4,7 y 14,4 en 14 de 15 mercados (en cobre, nada). La señal y la hora están bien.
- **Desde el minuto 5 ya no queda casi nada.** Con sorpresas de 1 desvío o más, a 60 minutos: divisas +0,011 rangos brutos contra 0,027 de costo; metales +0,014 contra 0,036; índices −0,001 contra 0,037; bonos +0,004 contra 0,079.
- 11 de 544 medidas con neto positivo y ninguna con t de 2. Inventarios de petróleo y gas: tampoco.
- Entrar antes del minuto 5 exige velocidad y pagar el spread del dato, y varias cuentas prop lo prohíben.

## De varios días
| Canasta de 15 | Bruto por rueda | Neto | t | Sharpe | p contra la señal corrida |
|---|---|---|---|---|---|
| Se olvida en 10 ruedas | −0,0003 | −0,0019 | −0,6 | −0,17 | 0,62 |
| Se olvida en 40 ruedas | +0,0081 | +0,0075 | 1,6 | 0,50 | 0,28 |

La lenta gana en 12 de 18 años y casi no paga costo, pero no se separa de la misma señal corrida en el tiempo: buena parte es estar comprado en lo que subió. El mejor mercado es 6E (+0,014 por rueda, t 2,2, p 0,053), uno de 30: no alcanza.

## Correcciones hechas durante la corrida
Primera pasada: inflación y ventas minoristas quedaban afuera de lo intradía, y las sorpresas anteriores al primer día de cada mercado achicaban la posición. Se corrigieron las dos; la conclusión no cambió.

## Límites
- Calendario de terceros, con horas reparadas. Empleo, inflación y ventas toman su hora del calendario oficial. Antes de ese arreglo coincidían empleo (96 de 96), precios al productor (186 de 186) e ISM (207 de 208).
- El dato esperado es el de ForexFactory, no el de una encuesta paga.
- No se midieron balances de empresas ni informes agrícolas: no hay futuros de granos en `data/m1nt8`.

## Fuentes alcanzables desde la nube
Andan: CFTC (posiciones), USDA (WASDE), SEC (balances), BLS, Fed de Filadelfia (datos en tiempo real), inventarios de gas de la EIA. No responden: FRED, ALFRED, inventarios de petróleo de la EIA y Baker Hughes.

## Qué no repetir
Operar a favor de la sorpresa desde el minuto 5 dentro del día. Factor `F-SORPRESA-FUNDAMENTAL-NO`.
