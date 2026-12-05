# MOTOR_PROP fase 0 (E0, sin retornos): las 114 entradas externas con stop de sesión (2026-12-05)

Estado: RESULTADO — E0 (sin retornos con signo). Sesiones DESC de A5, 2006-01 → 2025-07, 7 instrumentos con costo medido.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Diseño: `DISENO.md` (§7 decisiones de Nico, §8 adenda E0-b). Datos: `FASE0.json`. Herramienta: `tools/motor_prop_fase0.py`.

## Veredicto
- **E0-a (salidas nativas por tiempo, objetivo y stop de sesión): no hay materia prima.** Pasan 4 de 788 combinaciones
  variante × instrumento, todas de Dual Thrust en RTY.
- **E0-b (primera señal de la sesión, mantenida hasta las 16:40 ET):** pasan 534. No son 534 apuestas: son **una sola**, mantener la
  sesión CME completa. La variante sólo aporta el lado.
- Esto no es materia prima intradía nueva. Es el mecanismo ya conocido de la sesión CME (`F-C2VZ-GLOBEX-SESION-CME`, PISTA_VIVA), que
  Nico dejó como variante aparte y no como camino principal (§7).

| Instr. | E0-a pasan | E0-a fricción/recorrido (mediana) | E0-b pasan | E0-b fricción/recorrido | E0-b N efectivo (actividad) |
|---|---|---|---|---|---|
| NQ | 0/114 | 0,182 | 112/114 | 0,059 | 1,1 |
| ES | 0/114 | 0,273 | 4/114 | 0,081 | 1,5 |
| YM | 0/114 | 0,187 | 112/114 | 0,058 | 1,1 |
| RTY | 4/114 | 0,117 | 114/114 | 0,030 | 1,1 |
| GC | 0/114 | 0,275 | 94/114 | 0,080 | 1,0 |
| 6E | 0/102 | 0,198 | 98/102 | 0,055 | 1,0 |
| 6B | 0/102 | 0,277 | 0/102 | 0,084 | — |

Diagnóstico de grilla:
- **La perilla que mueve el paso es la salida, no la entrada.**
  - Con el stop de sesión (0,5 × ATR14 diario), la fricción contra el riesgo queda en 0,02–0,07 R en las 788 combinaciones. Con el
    stop nativo era ≈ 0,6–1,2 R.
  - Las salidas por tiempo nativas (120–180 min) cierran con un movimiento mediano de ≈ 0,2 del stop. Ahí la fricción pesa 0,12–0,28.
- **Cuántas operaciones hay:** E0-a tiene 120–145 operaciones por mes (una posición por vez), E0-b ≈ 21 (una por sesión).
- **Variantes efectivas:**
  - En E0-b, el Jaccard medio de las sesiones activas es 0,95–0,996, con N efectivo 1,0–1,5.
  - La primera señal cae a una mediana de 2–75 min de la reapertura de las 18:00 ET. En las variantes muestreadas de NQ, el 75–95 %
    cae en la primera hora. Las excepciones son Dual Thrust (mediana 16 h, el 67 % después de las 9:30) y un par de variantes de
    arranque tardío.
- **Dosis-respuesta:** no aplica; no hay retornos.

Episodios: no aplica en E0 (sin desenlaces). La actividad cubre todos los meses DESC de 2006–2025 en todas las variantes de E0-b.

## Qué significa para el motor
1. **Las entradas externas fallan por la salida.** Su stop de 1 minuto las mataba por fricción. Con stop de sesión y su salida por
   tiempo, el recorrido sigue siendo chico frente a la fricción. Ensanchar sólo el stop no alcanza: hace falta tenencia larga.
2. **Con tenencia larga, todas colapsan en la misma apuesta**, la sesión CME entera. La información de cada variante está en el lado, y
   esa es una pregunta con retornos (fase 1).
3. **Hay un riesgo de confusión en la fase 1:**
   - Una variante mayormente compradora heredaría la prima nocturna de los índices (`F-C2VZ-VENTAJA-NOCTURNA`, +0,067 ATR).
   - Por eso el comparador de la fase 1 no puede ser el azar puro. Tiene que ser **«comprar la sesión todos los días»** y su placebo de
     lado al azar con la misma proporción de compras.
   - La señal tiene que ganarle a esa exposición, no a cero.
4. **El lado no quedó guardado.** La caché de señales sólo guarda vela, stop y tiempo. Medir el acuerdo de dirección entre variantes
   (el N efectivo real) exige recalcular las señales con el lado, alrededor de 1,5 h por índice.

## NO MEDIDO
- El lado de cada variante y su acuerdo entre variantes (N efectivo por dirección).
- Una geometría sólo de horario regular (entrada desde las 9:30). No está declarada; agregarla ahora sería otra elección hecha después
  de mirar.
- Cualquier retorno: fase 1, con pre-registro propio.
