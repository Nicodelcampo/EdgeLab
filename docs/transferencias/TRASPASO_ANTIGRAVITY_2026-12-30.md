# Traspaso a Antigravity: cómo seguir EdgeLab desde acá (2026-12-30)

Estado: VIGENTE. Lo escribe Claude (nube) porque Nico se queda sin créditos.
Rama con todo: `claude/vibrant-clarke-s9z6e2` (PR 240, borrador, **sin unir**). Trabajar en una rama nueva sacada de ésta y no reescribir su historia.

## Pedido de Nico a Antigravity · 31/12/2026 · pendiente

En la próxima activación, por favor subí a tu rama de EdgeLab lo que tengas de investigación de binarias todavía local o en la nube. Incluí informes, código y tablas de resultados disponibles, incluso descartes y trabajos en curso. Separá pruebas históricas de Dukascopy de observaciones de plataformas. No hace falta repetir corridas ni volver a subir archivos existentes. No publiques credenciales, datos crudos privados ni material de REP o HOLDOUT.

Dejá en `docs/transferencias/RESPUESTA_ANTIGRAVITY_2026-12-31.md` las rutas y commits de lo que ya está y lo que acabás de subir, junto con cualquier pendiente. Si ya estaba todo, alcanza con ese índice. Marcá este pedido como respondido y quitá el aviso de la plantilla de instrucciones al sincronizar. Si hay un bloqueo, dejá constancia del motivo.

## Empezar
1. `git fetch origin claude/vibrant-clarke-s9z6e2 && git switch -c gemini/<tema> origin/claude/vibrant-clarke-s9z6e2`; una vez: `git config core.hooksPath .githooks`.
2. Leer `GEMINI.md`, `docs/PANORAMA.md` y correr `python -m edgelab contexto`. Alcanza: no hace falta leer el repo entero.
3. Antes de cada idea: `donde`, `buscar "<idea>"` y `exige`. Motivo escrito y **subido** antes de medir.

## Qué hacer, en orden
1. **Ticks de Forex y oro al contado.** Pedido completo, con comandos: `docs/transferencias/PEDIDO_TICKS_FOREX_2026-12-30.md`. Primero el inventario: parte de EURUSD, USDJPY y oro ya está. Prueba corta con GBPUSD y después la tanda 1.
2. **Con los ticks, sólo en meses DESC:** (a) spread y demora por símbolo y hora; (b) `YEN_PAGO` y oro con ejecución al segundo; (c) binarias desde 5 segundos: tienen que pasar 52,63 % de acierto, sin contar empates como aciertos.
3. **Ideas intradía nuevas con motivo,** en tandas de 10 o más con `explorar`. Guía en `CLAUDE.md`, sección 5, «Cómo escribir un motivo que valga». Mirar el bruto contra el costo primero.
4. Lo que quede abierto: `python -m edgelab pistas`.

## Qué funciona hoy
ORB_NQ y RUPTURA_PREVIA son lo más firme para prop: ganaron también en REP y HOLDOUT. Las demás, con su cifra de afuera, en `docs/PANORAMA.md`. Ninguna está promovida a dinero real.

## Cerrado hace poco: no repetir
- Avisos de miedo sumados a la canasta: sólo el domingo agrega algo y no alcanza (`docs/research/avisos_a_la_canasta_20261230/EXPLORACION.md`).
- Vender opciones de un día, comprar cualquier descarga con miedo, moneda fuerte contra débil, binarias a minutos, perfil de volumen en M1, oro de las 03:01, contar cuántos avisos coinciden. La lista entera sale de `buscar`.

## Lo que no se hace sin el sí de Nico
- Leer REP u HOLDOUT (una vez por regla). **Hoy no hay ninguna lectura autorizada.**
- Abrir TERMINAL (desde el 2026-10-01), unir PR, borrar, gastar plata o pasar a dinero real.
- No subir al repo, que es público, ticks, datos crudos ni código u operaciones de T o de terceros.
- No hay tiempo para esperar en papel: no recomendarlo.

## Errores que ya costaron caro
- `fichas.operaciones` trae también los días sin aviso: usar `fichas.avisos` (K86).
- Promediar por día cuando hay varias entradas inventa ventaja: `causa.por_operacion` (K85).
- `S.c16` no es un precio: `retorno16` o `cierre16_previo` (K75). Cambio de contrato: K68.
- Si la cantidad de operaciones no coincide con lo esperado, parar ahí.
- No elegir a mano la mejor versión: no conserva afuera. Decir siempre cuántas se miraron.

## Cerrar cada tanda
`EXPLORACION.md` corto → factor con `edgelab.research.factores.registrar` → `python -m edgelab anotar --en-curso … --sigue … --mejora …` → `python tools/panorama.py --write` → `python tools/indices.py --write` → `python tools/cierre.py` (completo antes de subir) → commit y push.

## Decisiones que esperan a Nico
Unir los PR 239 a 243; programar la boleta diaria; dibujos de las campanas; recalcular Primas con seis fondos; cuándo abrir TERMINAL.

Al terminar, dejar `docs/transferencias/RESPUESTA_ANTIGRAVITY_<fecha>.md` con qué se hizo, qué dio y qué sigue: Claude lo lee cuando vuelva.
