# Libro de razones: motivos económicos cruzados sobre 26 mercados

Estado: EXPLORACION (sólo DESC A5; no confirma nada). Pedido de Nico, 2026-12-23: tomar las pistas abiertas del repo y probar combinaciones de indicadores, bloques y motivos económicos.

## Cómo se armó
- **Pistas:** 209 entradas vigentes del registro de factores (123 pistas vivas y 86 palancas), más las que están en seguimiento. Las que siguen vivas comparten forma: motivo conocido la víspera y posición de una sesión entera.
- **Razones:** 55 para índices y de 13 a 18 para cada mercado de las demás clases, con el signo escrito antes de medir: caída previa, tendencia, volatilidad, crédito, tasas, calendario, posiciones. Se marcan V (ya vistas en DESC en trabajos previos) o N (nuevas acá).
- **Libro:** resultado de cada día en 26 mercados, 13 formas de operar y 2 lados. Todas cierran antes de las 16:00 NY; costo real de micros o spread propio.
- **Placebo:** el mismo cálculo con las razones corridas entre 7 y 330 ruedas.

## Qué se midió

| Prueba | Tamaño | Resultado |
|---|---|---|
| Razones solas | 2.964 celdas | 63 con z > 2, por azar 68. Sólo índices de EE. UU. se despega |
| Votos sin ajustar | 8 clases | Neto cero o negativo en todas |
| Parejas en índices de EE. UU., elegidas con el pasado, 2013–2026 | 1.540 parejas, 6 formas | 203 celdas con t > 2 contra 23 del placebo. Sharpe neto +0,77 / +0,46 / +0,51 (mejores 5, 20, 80); máximo de 12 placebos +0,40 / +0,19 / +0,05 |
| Parejas en las otras siete clases | 91 a 1.540 por clase | Ninguna deja ganancia neta clara |
| Reglas vivas × razones | 1.522 cruces | Elegidas hacia adelante rinden como el placebo |
| 24 estados del mundo × 26 mercados | 4.578 celdas | El pánico en índices es lo mejor; el resto no se sostiene |

Con sólo razones nuevas, las parejas en índices dan −0,02: la ventaja viene de cruzar razones que ya se conocían.

## Lo que queda: PÁNICO
**Regla:** comprar ES, NQ, YM y RTY a las 18:05 y vender a las 15:55 del día siguiente, freno 1,5 ATR, cuando al cierre previo hay 3 o más razones de caída (de 10) y 2 o más de miedo (de 5: curva del VIX invertida, VIX 10 % sobre su media de 10, VVIX en su décimo alto, prima de opciones del Nasdaq cara, VIX cerrando en su máximo).

| Condición, sesión entera | Neto por op. (ATR) | t por día |
|---|---|---|
| Caída (3+) sin miedo | −0,003 | −0,1 |
| Miedo (2+) sin caída | −0,025 | −0,4 |
| Caída 3+, miedo 1+ | +0,117 | 2,8 |
| **Caída 3+, miedo 2+** | **+0,165** | **3,1** |
| Caída 4+, miedo 3+ | +0,306 | 3,6 |

- 287 días, 806 operaciones, unas 6 por mes y 2,2 días por mes; con miedo 1+, 9 operaciones por mes. Sharpe 0,93; desde 2020, 1,44.
- Quitando una razón cualquiera, t entre 2,8 y 3,5. Atrasada un día, −0,5. Sin los 5 mejores días 2,3; sin los 10 mejores, 1,7.
- **Explica al IBS:** IBS bajo con pánico +0,66 por día; sin pánico pierde (t −0,8).
- Correlación con T+R+Z 0,01. Con un cuarto del riesgo, el Sharpe de T+R+Z desde 2018 pasa de 2,63 a 2,80. El IBS solo lo baja a 2,54.
- No se traslada: DAX, CAC y FTSE +0,03 (t 0,4); Nikkei −0,02.

## Reparos
- La regla se escribió después de ver las parejas en los mismos datos: el tamaño está inflado. Nueve de las 15 razones ya se habían visto en DESC.
- 2022 y 2023 pierden: sólo desde 2022, t 1,3. Gana en caídas que rebotan, no en bajas largas.
- Los cuatro índices son casi una sola apuesta. Gana el 56 % de los días.
- La posición pasa la noche dentro de la sesión de futuros; no todas las cuentas prop lo permiten.
- Contradice en parte a `F-CRASH-VIX-INVERTIDA-REFUTADO` y al ajuste que achicaba el IBS con VIX alto: ahí el miedo no debe frenar la compra.

## Qué sigue
- Seguimiento sin dinero, con la regla escrita arriba.
- Confirmar en REP requiere permiso de Nico. Potencia calculada: 65 % si el efecto es el medido, 33 % si es la mitad; un nulo diría poco. Parte del REP ya se leyó para reglas de IBS.
