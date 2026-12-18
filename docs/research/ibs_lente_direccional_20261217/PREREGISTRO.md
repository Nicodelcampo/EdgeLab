# Pre-registro: ibs_lente_direccional_20261217 (`LENTE_DIRECCIONAL_IBS`, `21` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `F-IBS-SESION-SIGUIENTE-PROP` (hoy, PISTA_VIVA): comprar la sesión regular siguiente a un IBS < 0,10 deja +0,125 R en DESC y +0,131 en REP (sin potencia), la noche ≈ 0. Lo técnico solo falló casi siempre (ORB, Madonna, EOD, rupturas de hoy). `F-CONFLUENCIA-MISMA-INFORMACION`: confluencias de señales de la primera media hora repiten información; acá la dirección viene de la víspera (otra información) y lo técnico sólo elige el momento. Idea de Nico (2026-12-17): usar lo técnico como lente de una señal que ya funciona.
Cambio respecto a falla previa: lo técnico no decide el lado, sólo cuándo entrar en el lado que da el IBS.
Puerta previa (sin mirar ganancias): la de la base (índices 09:35–15:55, 0,03–0,06 desvíos necesarios).
Potencia previa: (conteo sin resultados, con la herramienta) base 806 días con señal en DESC (5,7/mes) y 239 en REP. Por entrada, DESC: esperas y vela a favor 806; precio medio 794; EMA20 710; Donchian 663; RSI 652; retroceso 0,25 U 631; ruptura 15 min 538; cruce 9/21 490; ruptura 30 min 483; recupera mínimo previo 457; retroceso 0,5 U 442; primeros 15 en contra 442; gap a favor 433; trampa 430; gap en contra 364; primeros 15 a favor 355; divergencia 325. La diferencia pareada contra la base tiene mucho menos ruido que el R absoluto (el mismo día, el mismo cierre): con un desvío de la diferencia ≈ 0,5 R por día y 800 días, una mejora de 0,05 R da t ≈ 2,8 en DESC y ≈ 1,5 en REP.
Encaje: cuenta=intradia_prop; ops_mes=4.5; ops_rep=177; bruto_sd=0.06

## Regla (fija)
1. Señal y lado: los de `tools/ibs_dia_siguiente_rth_20261217.py` sin cambios (IBS < 0,10 de la víspera → compra la sesión regular). ES, NQ, YM, RTY; costo de micros.
2. Entradas: el catálogo fijo de `edgelab/research/lente_direccional.py` (`catalogo()`), 21 más la base `BASE_0930`. Todas salen a la apertura de las 15:55, sin stop. Disparo con velas cerradas, entrada en la apertura siguiente o al límite si se toca (retroceso, precio medio). Si no dispara, ese día no opera.
3. 1 R = desvío del retorno 09:30 → 15:55 de las 120 sesiones previas (el de la base).

## Costos
`costos.friccion_rt_puntos` de los micros, base y adverso; el límite se cobra igual que una orden a mercado (conservador).

## Decisión (declarada antes de correr)
- **Lente (lo que se pregunta):** por entrada, en los días con señal, diferencia pareada mensual = R de la entrada (0 si no entró) menos R de la base. Mejora si la media es > 0 y pasa BH q 0,10 sobre 21 (p bootstrap mensual). Una entrada con < 4 operaciones por mes medidas no se elige aunque mejore (Encaje).
- **REP:** una sola lectura pareada, sólo de las que mejoran en DESC. Confirma si la diferencia media es > 0 con p ≤ 0,10.
- Además `edgelab.sdk.regla_fija` informa cada entrada sola (neto, BH, placebo = la misma entrada en días sin señal). Esa decisión no elige: sólo dice si la entrada sirve también sin el IBS.
- Ninguna entrada que mejore se opera sin forward (la base ya es pista viva, no confirmada).

## Justificación económica y cómo podría refutarse

- **Justificación económica:** el IBS da el lado (reversión tras un cierre forzado en el mínimo), pero no dice cuándo llega el flujo comprador. Esperar un retroceso, una recuperación del mínimo o una confirmación de tendencia puede mejorar el precio o evitar los días en que la venta sigue.
- **Cómo podría refutarse:** ninguna entrada le gana a la base por diferencia pareada en DESC con BH, o las que ganan en DESC no repiten en REP.

K68: excluye — saltos de empalme roll_nt8 excluidos en futuros NT8
Diagnóstico de mecanismo: grilla declarada de 21 entradas, sin perillas elegidas con datos; BH sobre 21 y lectura única de REP
Pregunta 1: por entrada, diferencia pareada mensual contra la base en DESC con BH (q = 0,10) sobre 21 y lectura única de REP.
Pregunta 2: la misma entrada en días sin señal (`NADA`, 400 sorteos de igual cantidad): ¿mejora por la señal o por sí misma?
Frecuencia: entre 2,3 y 5,7 operaciones por mes según la entrada (cuatro índices).

## Adenda antes de correr (2026-12-17)
Mientras se fijaba este catálogo, Gemini exploró por su cuenta lentes parecidas sobre el mismo IBS en DESC (informe recibido por Nico, `profundizacion_ibs_rth_y_lentes_tecnicas_20261217.md`, sin tocar REP): espera 09:45 y retroceso límite −0,30 ATR mejoran la base; ruptura de 30 min y cruce EMA 9/21 la empeoran. El catálogo y la regla de decisión de arriba ya estaban escritos y no cambian. Consecuencia: DESC deja de ser muestra limpia para elegir lentes (hubo más búsquedas que las 21 contadas acá); la decisión que cuenta es la lectura pareada única de REP. Las búsquedas de Gemini no tienen registro propio: quedan anotadas acá.
