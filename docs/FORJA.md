# Forja: la fábrica que corre sola

Estado: VIVO. Módulo `edgelab/forja`. Explora sólo meses DESC desde 2008; no confirma nada ni toca REP, HOLDOUT ni cartera.

> **2026-12-24:** hasta esta fecha las velas quedaban un minuto adelantadas. Está corregido (`docs/research/filtros_web_20261224/EXPLORACION.md`); lo que haya salido antes se recalcula antes de usarlo.

## Qué hace
1. **Crea** una estrategia base: mercado, ventana horaria, una de 15 familias de disparo (ORB, retesteo, ruptura fallida, extensión, banda de ruido, VWAP, canal, nivel, hora fija, retroceso, vela grande, líder, atraso, compresión, ayer), a favor o en contra, freno, salida y horario. Parámetros al azar; si un brazo ya dio algo, un tercio son hijas de lo que funcionó.
2. **La mide con todas las combinaciones de cero, una o dos condiciones** sobre 26 factores: 5.461 variantes por base en unos 0,05 segundos.
3. **Corta por etapas.** Un cuarto de los meses; si la mejor variante no llega a t 1,8, afuera. La mitad; t 2,2. Después, todos.
4. **La compara con su doble falso:** la misma fábrica con señales y factores de otra sesión. Lo que «descubre» el falso es suerte.
5. **Cierra el brazo** (mercado, ventana, familia) apenas lo real no le gana a lo falso en meses que no eligieron. Sin brazos abiertos, el kernel termina y libera el lugar.
6. **Aprende:** la vuelta siguiente reparte por sorteo de Thompson según esa ventaja. El examen nunca decide qué se genera.
   Dos fichas que hacen las mismas operaciones cuentan una sola vez, y las hijas no suman evidencia al brazo.
7. **Junta** las que terminan en una canasta sin parecidas y la mide en el examen contra una canasta de falsas.

## Modo conjunto (el que corre por defecto)
Mercado por mercado, la mejor de miles de variantes es casi siempre suerte. Por eso ahora:
1. Sortea una regla y la mide **en los 16 mercados a la vez**, cada uno en su horario principal, sola o con una condición (105 variantes, los dos lados). Cada clase de activo pesa igual.
2. Al lado corre la misma regla con señales de otra sesión: el doble falso.
3. Guarda la ficha si la t conjunta del taller llega a 2,5. El examen se anota, nunca elige.
4. `edgelab.forja.conjunto.voto` suma las reglas guardadas en una posición por mercado y vela, conocida antes de que empiece la vela. **Probado y cerrado:** no paga el costo sola y como filtro no agrega sobre el contexto de noche y ayer.

El modo de arriba, mercado por mercado, sigue disponible con `"modo": "brazos"` en `config.json`.

## Cómo se usa
| Orden | Qué hace |
|---|---|
| `python -m edgelab forja vuelta` | recoge lo terminado y llena los lugares libres |
| `python -m edgelab forja correr` | lo mismo cada cinco minutos, sin parar |
| `python -m edgelab forja estado` | qué se probó, qué quedó, canasta real contra falsa, costo de cortar |
| `python -m edgelab forja local 3 2` | 3 minutos, 2 procesos en esta máquina |

Los resultados y `config.json` (cuentas, kernels por cuenta, minutos) viven en `E:/EdgeLab-turnos/forja`, fuera del repo. Se puede cortar y retomar cuando sea. Con tres fallas seguidas deja de lanzar; corregida la causa, poner `"visto": true` en esas líneas de `lanzamientos.json`.

- Antes de lanzar pregunta qué mercados puede leer cada cuenta y sólo pide ésos (hoy los 16: 14 en el depósito principal; 6J y NKD en otro privado, uno por cuenta).
- Si un proceso cae, se apagan todos y se libera el lugar.
- Dos ventanas a la vez no se pisan: la segunda no hace nada.

## Cómo leerlo
- **Terminadas reales contra falsas** es lo primero: si son parecidas, no hay nada, por buenas que se vean.
- **La canasta real tiene que ganarle a la falsa en el examen.** El examen se mira muchas veces: es una guía, no una prueba. Lo que se nomine va a REP con permiso.
- Costos de micro (o del contrato único), los mismos de `edgelab/costos.py`.

## Límites
- Encuentra ventajas de 0,05 ATR por operación (1 de cada 3 bases); de 0,03 casi ninguna. Calibración en `docs/research/forja_20261223/EXPLORACION.md`.
- Velas de 5 minutos; si freno y ganancia caen en la misma vela, cuenta primero el freno.
- Los niveles de ayer quedan corridos los días de cambio de contrato.
- Un modelo barato puede leer `forja estado` y proponer familias nuevas. El programa no lo necesita.
- Buscar mercado por mercado no encontró nada con 43.486 bases reales. Puntuar cada regla en todos los mercados a la vez sí: ver `docs/research/voto_reglas_debiles_20261223/EXPLORACION.md`.
