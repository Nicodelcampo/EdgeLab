# Lectura previa: reversión de índices de EE. UU. sólo de día

Estado: EXPLORACION (escrito el 2026-12-24, antes de medir).

## Leído en el repo
`SINTESIS_MAESTRA`, `s2i_neon_ibs` y `s2i_neon_carril2` (razonamiento e informe, por partes), `swing_a_intradia_20261222`, `mapa_tramos_swing`, ola 5, los dos `sniper`, `devuelve_vs_panico`, `intradia_nuevas_indices`, `v_orb_panico`, `ibs_dia_siguiente_rth`, `ibs_retroceso_ejecucion`, `ibs_lente_direccional`, `opus_ibs` y las filas de FACTORES del tema.

## Leído afuera
- **Jones, Pyun y Wang (2016), PDF.** El S&P revierte al día siguiente sólo con volatilidad implícita alta y tras caídas. El tramo final de 20 a 60 minutos se devuelve de noche y en la primera media hora. Tarda más de un día en completarse. https://sjpyun.github.io/Rev.pdf
- **Della Corte, Kosowski y Wang, PDF.** Lo que se movió de noche se devuelve de día (futuros de índices, bruto, entre mercados). https://www.cicfconf.org/sites/default/files/paper_357.pdf
- **Fed de Nueva York (2026), nota.** La deriva de 2 a 3 h es casi cero desde 2021 y el desbalance del cierre predice menos la noche. https://libertystreeteconomics.newyorkfed.org/2026/07/the-disappearing-overnight-drift/
- **Reversión en SPY, 33 años (nota).** Los peores días son los que siguen cayendo. No mide stops ni noche y día. https://paperswithbacktest.com/strategies/mean-reversion-strategy
- Sobre stops y límites sólo encontré guías comerciales que se contradicen: no se usan. La página de QuantifiedStrategies sobre IBS no abrió. No hallé nada serio sobre hedge intradía de esta señal.

## Qué aplica
- Si la noche ya devolvió la caída, el día no debería pagar; si no devolvió, queda algo (inventario pendiente).
- El movimiento del cierre es la parte forzada: marca cuánto hay para devolver.
- Más miedo, menos liquidez, más premio.

## Muerto, no se repite
Tramos horarios sueltos; señal swing como dirección de reglas ajenas; ruptura a favor de IBS (se mide una sola vez en PÁNICO, donde no se hizo); giro con reentradas en IBS (falló en REP); retroceso en EMD; Double7, VBB, martes de giro y ROT de CARRIL2; caída fuerte sola; IBS con más frecuencia.

## Lista cerrada
Índices NQ, ES, YM, RTY, cada uno con su señal. EMD aparte, sólo de control, no elige. Todo se conoce antes de entrar.
**Señales (4):** PÁNICO (3 de caída y 2 de miedo); PÁNICO AMPLIO (2 y 1); IBS < 0,10; ID08 sesiones 1 a 3 (lo único vivo de CARRIL2).
**A. Cuándo queda ventaja para el día (compra 09:31 a 15:55), 17 estados por señal = 68:** todos; hueco (apertura contra cierre de 16:00) menor que −0,2, entre −0,2 y 0,2, mayor que 0,2 ATR; noche devolvió menos o más de la mitad de la caída de ayer; cierre de ayer cayó más de 0,14 ATR (señal promediada) o no; VIX sobre 1,2 veces su media de 10 o no; apertura bajo el mínimo de ayer o no; VIX abre más abajo que ayer o no (entra 09:36); cierre cayó y noche devolvió menos o más de la mitad; cierre cayó o VIX sobre 1,2.
**B. Cómo entrar, 5 formas nuevas × 2 (sin stop y con 0,75 ATR) × 4 señales × 3 estados (todos, cierre cayó, noche devolvió menos de la mitad) = 120:** límite 0,15 y 0,25 ATR bajo la apertura hasta las 12:00, sólo si el precio atraviesa un tick; giro (cae 0,25 ATR y un cierre de 5 minutos supera el máximo de los 5 previos); esperar a las 10:00; ruptura del máximo de 09:30 a 10:00.
**C. Cómo salir, entrada 09:31 en los mismos 12 casos, 5 salidas = 60:** stop 0,5; stop 0,75; stop 1,0; stop 0,75 con objetivo 0,75; stop 0,75 y salida 12:00.
**D. Sesión CME, 2 × 2 señales de PÁNICO = 4:** entra 18:05 y a las 09:31 sigue sólo si el cierre de ayer cayó, o sólo si la noche devolvió menos de la mitad.
Total 252. El p corregido sale de correr juntas todas las señales contra los resultados y quedarse cada vez con el mejor t de A, B y C.
**Vara:** ganar neto a la misma señal comprada 09:31 a 15:55 sin condición y a días al azar con iguales índices.
