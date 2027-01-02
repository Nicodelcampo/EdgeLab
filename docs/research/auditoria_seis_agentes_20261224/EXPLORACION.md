# Auditoría con seis subagentes y plan propuesto

Estado: PROPUESTA (el rumbo, las fusiones y las lecturas de REP u HOLDOUT los decide Nico). No mide reglas nuevas ni confirma nada.

Base: `motor/fichas-20261221` en `ce32445a4`. Informes: `orden.md`, `ciegos.md`, `conexion.md`, `rumbo.md`, `web_futuros.md`, `web_cripto.md`.

## Conclusiones
1. **No apareció un error de futuro que fabrique las ventajas revisadas.** La forja sí tenía un corrimiento de un minuto; otra sesión lo corrigió en `6d6b24518`.
2. **CRIPTO_COMBO está concentrado:** 32 % de su ganancia DESC sale de tres días de marzo de 2026, que coinciden con las subas de SIRENUSDT. Sharpe 1,46 con todo, 1,12 sin esos días, 0,72 sin 2026. No hay tope por moneda en compras. Los pesos no se pudieron reconstruir.
3. **El «sin ventaja» de las cuentas supone neto cero y recompra libre.** Con bruto cero y una sola evaluación, la chance de cobrar baja de 0,36–0,40 a 0,14 en una serie sintética. Falta repetirlo con las operaciones reales.
4. **REP tiene poca potencia:** con Sharpe verdadero 0,8 y 18 meses, 38 % de chance de p < 0,10. No llegar al corte no equivale a fallar.
5. **El repo se corta después de encontrar la ventaja:** comparar robot con Python, boleta desde el 2026-10-01 y papel de vuelta al repo.
6. **Son cuatro apuestas, no quince:** caídas en índices de EE. UU., Nasdaq intradía, cripto neutral, calendario y primas.
7. **Variantes sin contar:** 79 de 87 carpetas desde el 2026-12-20 no alimentan el registro global.

## Plan propuesto
| # | Qué | Avanza si | Se corta si | Dónde |
|---|---|---|---|---|
| 1 | Cripto en DESC, una sola familia: aporte por moneda, tope en los dos lados, universo por capitalización, mínimo del día a 1 minuto; recién después dispersión y banda al borde | chance de cobrar ≥ 0,50 con media ventaja y 20 pb, y neto positivo | no cumple: se cierra HyroTrader | nube |
| 2 | Núcleo (IBS, TEMPORADA, cripto) en papel, con boleta que funcione | 3 meses con ≥ 95 % de órdenes registradas y cripto ≤ 25 pb | cripto > 40 pb o caída de 15 % | nube y broker |
| 3 | T+R+Z: robot contra Python y 20 ruedas de prueba gratis | ≥ 95 % de entradas iguales y ≤ 1 pb extra | dos arreglos fallidos o FTMO no autoriza | PC |
| 4 | Ideas de otra fuente en DESC, placebo primero: liquidación del Tesoro (corto), RTY contra ES antes de fin de mes, desequilibrio de cierre como interruptor, divisas a fin de mes por país | gana al placebo y paga el costo en las dos mitades | no gana al placebo | nube |
| 5 | Empalmes chicos: `doctor-datos` con los datos de la nube, comprobador robot–Python, guardar operaciones al explorar, contar variantes, «bruto cero» y tope de evaluaciones, arranque y tabla de ventajas al día | prueba de cada uno | — | nube |

No conviene ahora: más variantes de ORB, IBS, T, R o Z; más capas de la matriz; otro simulador; leer REP de cripto 4H/8H.

## Decisiones de Nico
1. Fusionar el PR 239 en la rama viva.
2. Permitir leer precios desde el 2026-10-01 sólo para emitir la señal del día y controlar la ejecución.
3. Rumbo y reparto del esfuerzo.
4. Cerrar los PR viejos según `orden.md`.
5. Preguntar a FTMO por la estrategia de terceros; comprar o no una evaluación.

## Desvío registrado
Al probar `tools/boleta_diaria_nucleo3p.py` con fecha 2026-08-14, un subagente cargó en memoria las series de YM y RTY con días REP y HOLDOUT. El programa falló antes de imprimir; el subagente informa que no vio valores, no eligió nada con ellos ni leyó desde el 2026-10-01. Uno de los controles de cripto usó sólo filas DESC de una serie que también guarda REP.
