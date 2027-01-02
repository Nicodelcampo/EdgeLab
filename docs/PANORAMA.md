# Panorama de EdgeLab para el agente

Estado: VIGENTE (GENERADO por `python tools/panorama.py --write`; no editar a mano)

## Estrategias: cuánto valen y en qué puesto están

Neto en R por día operado, con el costo de hoy, en DESC. «Afuera»: lo que dio en REP y HOLDOUT; es lo que más cuenta y ordena la tabla. «Puesto»: qué parte de las fichas medidas en el repo tiene menor Sharpe. «USD»: por mes, un contrato chico, al precio de hoy, en DESC. «Se parece a»: correlación diaria; las que compran índices tras una caída o con miedo son casi una sola apuesta: el día que coinciden ganan y pierden juntas.

| Regla | Qué hace | Horas NY | Días/mes | Neto | t | Afuera | Desde 2022 | Sharpe (puesto) | USD | Se parece a |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| RUPTURA_PREVIA | Ruptura del rango de los minutos previos a la apertura del Nas [NQ] | 09:30–15:55 | 9,3 | +0,325 | 3,1 | +0,305 | +0,328 | 1,8 (100%) | 480 | ORB_NQ 0,55 |
| NOCHE_ARRIBA_CON_MIEDO | Noche arriba y día abajo, sólo con el VIX sobre su media [ES NQ YM RTY] | 18:05–15:55 (días) | 0,8 | +0,314 | 3,0 | +0,194 | +0,485 | 0,9 (96%) | 98 | NOCHE_ARRIBA 0,80 |
| ORB_NQ | Ruptura del rango de apertura del Nasdaq con contexto [NQ] | 09:30–15:55 | 9,9 | +0,166 | 4,5 | +0,137 | +0,151 | 2,5 (100%) | 590 | RUPTURA_PREVIA 0,55 |
| NOCHE_ARRIBA | Noche arriba y día abajo: comprar [ES NQ YM RTY] | 18:05–15:55 (días) | 1,4 | +0,210 | 2,8 | +0,109 | +0,309 | 0,8 (95%) | 139 | NOCHE_ARRIBA_CON_MIEDO 0,80 |
| YEN_PAGO | Comprar yenes después del pago de los importadores [6J] | 09:55–02:00 | 1,6 | +0,161 | 3,6 | +0,080 | +0,146 | 1,1 (99%) | 109 | ninguna |
| SIGUE_FED | La noche siguiente a la Fed, a favor [GC SI HG 6E 6B] | 18:30–08:20 | 0,6 | +0,116 | 1,7 | +0,077 | +0,130 | 0,5 (78%) | 41 | ninguna |
| TESTIMONIO | Comprar el día que el jefe de la Fed declara en el Congreso [ES NQ YM RTY] | 18:30–16:35 | 0,4 | +0,095 | 1,8 | +0,073 | — | 0,6 (83%) | 23 | ninguna |
| PRIMA_QQQ | Comprar cuando las opciones del Nasdaq están caras [ES NQ YM RTY] | 18:05–16:35 | 4,4 | +0,113 | 2,4 | +0,070 | +0,097 | 0,9 (95%) | 220 | PANICO 0,42 |
| PANICO | Comprar cuando coinciden la caída y el miedo caro [ES NQ YM RTY] | 18:05–15:55 | 1,7 | +0,173 | 3,6 | +0,043 | +0,150 | 1,1 (99%) | 189 | SKEW25 0,54 |
| SKEW25 | Comprar cuando la protección está cara (skew de SPY) [ES NQ YM RTY] | 18:30–16:35 | 2,7 | +0,070 | 2,1 | +0,038 | +0,046 | 0,7 (90%) | 141 | PANICO 0,54 |
| TERCER_VIERNES | Vender el Nasdaq la mañana del vencimiento [NQ] | 09:31–11:00 | 1,0 | +0,055 | 1,9 | +0,034 | +0,117 | 0,6 (82%) | 44 | ninguna |
| IBS_CON_MIEDO | Cierre en el piso con el VIX saltando [ES NQ YM RTY] | 18:05–15:55 (días) | 1,1 | +0,211 | 2,9 | +0,032 | +0,095 | 0,8 (95%) | 114 | PANICO 0,40 |
| PCR30 | Comprar cuando se compran muchos puts (SPY) [ES NQ YM RTY] | 18:30–16:35 | 3,7 | +0,052 | 1,9 | +0,028 | +0,028 | 0,6 (85%) | 110 | PRIMA_QQQ 0,31 |
| ORO_MADRUGADA | Oro: seguir lo que hizo Shanghái [GC] | 15:05–16:30 | 4,0 | +0,093 | 2,5 | +0,028 | +0,168 | 0,8 (93%) | 153 | ninguna |
| IBS_SESION | Comprar los índices a las 18:05 si el cierre quedó en el piso, [ES NQ YM RTY] | 18:05–15:55 | 2,5 | +0,036 | 1,3 | +0,024 | -0,039 | 0,4 (72%) | 85 | REVERSION_DE_DIA 0,39 |
| TESOROS_FIN_MES | Comprar bonos los últimos dos días del mes [ZN ZB] | 15:55–15:55 (días) | 0,5 | +0,163 | 1,8 | +0,001 | — | 0,5 (79%) | 77 | ninguna |
| ENERGIA_AL_REVES | Petróleo y gas al revés de ayer, con volatilidad alta [CL NG] | 09:31–15:55 | 3,4 | +0,036 | 1,4 | -0,001 | -0,015 | 0,4 (76%) | 139 | ninguna |
| METALES_03 | Metales: en contra del golpe de la reapertura (0,3) [GC SI HG] | 18:05–02:00 | 2,0 | +0,071 | 2,9 | -0,013 | +0,053 | 0,9 (96%) | 121 | METALES_02 0,57 |
| REVERSION_DE_DIA | Al revés del día de ayer si fue exagerado [ES NQ YM RTY] | 09:31–15:55 | 1,4 | +0,111 | 2,3 | -0,015 | +0,095 | 0,7 (88%) | 92 | DEVUELVE 0,60 |
| DEVUELVE_CON_MIEDO | Al revés del último rato de ayer, sólo con el VIX alto [ES NQ YM RTY] | 09:31–15:55 | 1,8 | +0,107 | 2,1 | -0,045 | +0,074 | 0,6 (87%) | 116 | DEVUELVE 0,65 |
| BCE_SIGUE | Seguir a la divisa después del BCE [6E 6B] | 09:31–15:55 | 0,6 | +0,239 | 2,1 | — | — | 0,6 (87%) | 46 | ninguna |
| PRE_FOMC | Comprar la víspera de la decisión de la Fed [ES NQ YM] | 18:30–13:55 | 0,6 | +0,056 | 1,4 | — | +0,140 | 0,4 (74%) | 43 | ninguna |
| DEVUELVE | Al revés del movimiento del último rato de ayer [ES NQ YM RTY] | 09:31–15:55 | 4,5 | +0,040 | 1,6 | — | +0,042 | 0,5 (78%) | 134 | DEVUELVE_CON_MIEDO 0,65 |
| METALES_02 | Metales: en contra del golpe de la reapertura (0,2) [GC SI HG] | 18:05–02:00 | 5,3 | +0,021 | 1,7 | — | +0,037 | 0,5 (81%) | 143 | METALES_03 0,57 |
| IBS_US2 | Comprar Dow y Russell cuando cierran en el piso del día (futur [YM RTY] | 16:59–16:59 (días) | 1,0 | +0,018 | 0,2 | — | -0,259 | 0,1 (54%) | 16 | IBS_US2_1555 0,60 |
| IBS_US2_1555 | La misma, a las 15:55 (para ETF) [YM RTY] | 15:56–15:56 (días) | 1,1 | +0,010 | 0,1 | — | -0,124 | 0,0 (52%) | 14 | IBS_US2 0,60 |
| C2VZ | Comprar la noche cuando el miedo está caro (C2VZ_GLOBEX) [ES NQ YM RTY] | 18:05–09:25 | 5,3 | +0,007 | 0,3 | — | +0,029 | 0,1 (56%) | 22 | ninguna |

**Las que no tienen operaciones públicas o usan otra vara:**
- IBS_US2 e IBS en índices, HOLDOUT (swing): HOLDOUT A5: RTY +0.237 R/op (Sharpe 1.38, q_BH=0.033, GANA), YM +0.219 R/op (Sharpe 1.04, q_BH=0.015), canasta YM+RTY+EMD Sharpe 0.90 (p=0.013, 71% meses +); en DEUIDXEUR M1 +0.115 R/op (Sharpe… (`nota F-IBS-YM-RTY-HOLDOUT-20261213`)
- Temporada de balances en otros países (swing): HOLDOUT A5 (33m): 4/4 BH (JPN +0.649 R, FRA +0.460 R, AUS +0.279 R, DEU +0.269 R), canasta Sharpe 1.75 (p=0.0032, MDD 1.43 R); Pre-2006 (1990-2005): US-4 Stouffer p=0.0000 y Global-10 9/10 positivos (Stouffer… (`nota F-TEMPORADA-INTL4-HOLDOUT-20261213`)
- T+R+Z en NQ (licencia de terceros, no se copia): REP y HOLDOUT desde 2020: 1.214 USD por mes, t 3,75, Sharpe 2,24 contra 1,72 de T sola; siete años de siete. T con causas en la canasta sube la pérdida de 33 % a 44 %; sola conviene. Las ocho reglas juntas funden… (`nota F-CANASTA-TRZ-REP-HOLDOUT-A-FAVOR`)
- T con siete causas o más: REP y HOLDOUT desde 2018: 0,0679 rangos netos (202 operaciones, t 3,0583) contra 0,0287 del resto; diferencia 0,0393 (p 0,062). DESC: 0,0755 contra… (`nota F-T-SIETE-CAUSAS-REP-HOLDOUT-A-FAVOR`)
- Som y Franklin: Som cerrando 15:55, un MNQ: +48 USD por día (t 2,9), sola +556 en 12 meses con 47 % de la ventaja, pero pierde 62 %; sumada a ORB_NQ −267 y a T+R+Z −618. Franklin en NQ +55 USD por día (t 2,3), sola +103 y pierde… (`nota SOM_FRANKLIN_EN_PROP`)
- ES5N y RQ5: ES5N +0,057 rangos netos desde 2018 y +0,050 antes (t 2,1 y 2,1); RQ5 en NQ +0,033 (t 2,3) y +0,012; RQ5 en ES cero. Ninguna mejora con causas ni variantes. En la cuenta prop ES5N pierde 95 % y RQ5 56… (`nota F-RQ5-ES5N-REVISADAS`)
- Cierre del Nasdaq con tensión: REP y HOLDOUT desde 2020: 236 operaciones, 8,46 USD netos por micro (p 0,152), 36 % de DESC; sin tensión −4,15. Desde 2023 −1,16. Al lado de T y ORB_NQ suma 57 USD por… (`nota F-CIERRE-NQ-CON-TENSION-REP-HOLDOUT-NO-CONCLUYE`)
- Primas (swing, capital propio): Sharpe 1,013 en 48 meses (antes 1,017); bonos y metales 0,129 (antes 0,175); sin 2020, 2025 y 2026, 0,19. Ningún veredicto… (`nota F-PRIMAS-CANASTA-HOLDOUT-CORREGIDO`)
- IBS en 11 ETF de sectores (swing): CONFIRMADO_HOLDOUT_A5: 2.018 ops (30,58/mes, 66m), 11/11 ETFs positivos, bruto +0,1732 R, neto +0,1527 R, adverso +0,1339 R, Sh +1,436 IC90[+0,636,+2,775] (Sh adv +1,261), p_boot 0,0000, p_plac 0,0025; sin 3… (`nota F-IBS-U20-SECTORES-11ETF-HOLDOUT`)
- Oro 03:01 como refugio: REP y HOLDOUT desde 2020: 360 operaciones, −0,025 rangos netos (p 0,7568) contra 0,0836 en DESC. El lado elegido no vale más que uno al… (`nota F-ORO-0301-REP-HOLDOUT-NO`)

**Swing, cripto y cuentas grandes** (Sharpe esperado en vivo; probabilidad de que sea mayor que cero): CRIPTO_COMBO 0,95 (1,00); TEMPORADA_INTL4 0,59 (0,99); CARRIL2 0,47 (0,98); PRIMAS_CANASTA 0,49 (0,98); IBS_US2 0,56 (0,97); OFI 0,49 (0,91); CM4 0,54 (0,91); MOTOR_V2 0,42 (0,91); PRE_FOMC 0,30 (0,90); MACRO_RP 0,30 (0,89); MVC1 0,24 (0,88); SOM_FRANKLIN 0,27 (0,83, posible); TESOROS_FIN_MES_LARGO 0,25 (0,80, posible); IBS_NQ 0,26 (0,79, posible); C2VZ_GLOBEX 0,18 (0,78, posible); NQ_TR 0,66 (0,77, posible); RQ5 0,15 (0,69, posible).

**Cómo leerlo.** De lo ganado en DESC queda afuera cerca del 30 % con motivo y 5 % sin motivo. Lo que mejor anticipó afuera fue el neto: con 0,15 o más quedó mucho más que con menos. Ninguna está promovida a dinero real: eso lo decide Nico.

## Datos: qué hay, para qué sirve y cómo se lee

Antes de pedir o bajar algo: `python -m edgelab datos <palabra>`. Nada desde el 2026-10-01; al explorar, sólo DESC.

Sanidad (2026-12-30): 16 futuros revisados (velas, reloj, cambio de contrato marcado y escondido). Sin fallas. Cambio de contrato: el lector ya lo marca y las fichas lo excluyen; nunca comparar precios de dos sesiones sin `retorno16` o `cierre16_previo`. Noticias: `edgelab.noticias.cargar()` trae fecha y hora de cada dato de EE. UU. desde 2008; el libro está fino de un minuto antes a cinco después (Nasdaq, 2,5 veces el spread en el minuto del dato): `"noticias": "evitar"` o `"afuera"` en la ficha.

- **m1nt8_futuros_cme** — Velas de 1 minuto de los futuros: la base de casi todo. `senales.cargar_con_pasado(sym)` da matrices O/H/L/C por sesión y minuto. La vela lleva la hora de inicio; leer el parquet directo trae una semana corrida (K76). Lector: `sdk.datos.cargar_sesiones_nt8`.
- **cboe_vix_dtb3** — VIX, VXN, RVX, GVZ y tasa corta por día. Siempre el valor de la víspera (K61). Lector: `sdk.datos.cargar_vix_dtb3_causal`.
- **calendario_eventos_us** — Fed, vencimientos y datos. Nunca el archivo crudo: las fechas de la Fed están mal (K73). Lector: `sdk.datos.cargar_calendario_eventos`.
- **dukascopy_m1_indices_dev** — Índices de otros países con spread real. Lector: `sdk.datos.cargar_sesiones_dukascopy_m1`.
- **pre2006_diario_yahoo** — Diario 1990-2005: réplica en años que nadie miró.
- **intl_moderno_diario** — Diario de índices de otros países: réplica en otros mercados.
- **fabrica_primas_prop_28** — 21 ETF y 7 divisas por día, para primas. Restar lo que rinde la caja (K66).
- **cripto_combo_series_a5** — Serie de CRIPTO_COMBO con cuatro costos de ejecución.
- **crypto_binance_15m_calib** — Para medir si una orden límite se llena.
- **crypto_binance_pit_4h** — 221 perpetuos de 4 horas. Trae dos meses antes de que la moneda entre en la lista: no operarlos.
- **carril2_serie_canonica** — Serie diaria de CARRIL2 para comparar.
- **cot_cftc_publico** — Posiciones semanales de especuladores: foto del martes, se publica el viernes 15:30. Lector: `sdk.cot.cambio_z`.
- **fed_compras_publico** — Compras de bonos de la Fed con hora y monto. Lector: `sdk.fed.por_dia`.
- **flujos_publicos** — Caja del Tesoro, subastas, estrenos en bolsa, toneladas de GLD, tasas de ocho monedas. Lector: `sdk.flujos_publicos`.
- **china_publico** — Oro, plata y cobre en Shanghái, yuan, tasa real de EE. UU. y riesgo geopolítico. Sirve para el oro de noche. Lector: `sdk.china`.
- **acciones_ar_publico** — Acciones argentinas por día desde 2001, en pesos. Pasar por `limpiar`: hay divisiones sin ajustar y días rotos. `bajar` trae también CEDEAR, bonos (desde 2021) y unas 3.000 acciones y fondos de EE. UU. ya ajustados (desde 2016). Todo junto, con 24 materias primas, en la copia de Kaggle: `acciones_ar.de_kaggle`. Lector: `sdk.acciones_ar`.
- **opciones_qqq_publico** — Cadenas de QQQ a las 16:00 (2011-2025): prima, skew, gamma. Sirve para la sesión siguiente. Lector: `sdk.opciones_qqq.serie`.
- **opciones_etf_publico** — Cadenas de SPY, QQQ e IWM con compra y venta (2008-2025), foto de las 16:00: se bajan de internet en segundos. Sirven para medir venta de opciones a precio real.
- **dukascopy_m1_jforex** — 43 CFD con compra y venta por minuto: DAX, Nikkei, USDJPY, dólar, petróleo. Revisar el huso de cada serie. Kaggle: edgelab-dukascopy-m1-20261222.
- **nt8_m1_v2_20261222** — Segunda exportación con 6A, 6C y ZF desde 2022. Kaggle: edgelab-nt8-m1-v2-20261222.
- **externos_20261223** — Copia privada junta de COT, CBOE, funding y opciones. Kaggle: edgelab-externos-20261223.
- **ticks_spot_dukascopy** — Ticks al contado con compra y venta en Kaggle: EURUSD y USDJPY desde 2023, USDJPY 2016-2022, oro desde 2022-07 y GBPUSD (fechas a confirmar). Desde la nube el conector niega el listado. Son cotizaciones, no operaciones: no hay comprador ni vendedor. Pedido abierto para completarlos. Kaggle: edgelab-dukascopy-6e-eurusd.
- **ticks_crudos** — Ticks con comprador y vendedor, DESC desde 2025-08: acá están NQ y ES; 6E, 6B, 6J, GC, YM, RTY y ZB se bajan del dataset de Kaggle. Ticks de Forex al contado: ver ticks_spot_dukascopy. El contrato se decide la víspera; sin la sesión del cambio de contrato. Lector: `sdk.ticks.leer`.
- **flujos_etf_diarios** — Rebalanceo de ETF apalancados, creaciones, futuro del VIX, ventas en corto. Usar la víspera.
- **cboe_vol_11_diario** — Once índices de volatilidad (plazos del VIX, SKEW, OVX). Sólo cierres de días anteriores; las aperturas de VIX9D están mal.
- **vix_minuto_dukascopy** — VIX minuto a minuto, desde octubre de 2022. Anota sólo cuando cambia: arrastrar hasta 30 minutos. Kaggle: edgelab-vix-m1-20261227.
- **vixy_5min_twelvedata** — Reemplazo del VIX por minuto para 2020-2022 (mismo signo diario 81 %).
- **flujo_60s** — Volumen comprador y vendedor por minuto en 14 futuros.
- **nt8_m1_6j_nkd** — Yen y Nikkei, mismo lector. Hay semanas de 2020 flojas.
- **sqx_m1** — CFD largos exportados de StrategyQuant; para réplicas en años viejos. Kaggle: edgelab-sqx-m1.
- **kalshi_operaciones** — Operaciones reales de Kalshi (2021 a enero de 2026) con precio y lado que cruzó. Se arman en dos minutos con `tools/kalshi_operaciones.py`, sólo días DESC; todas las categorías juntas ya están en Kaggle (edgelab-kalshi-operaciones-desc-20270102). Sin ventaja en índices, petróleo, esperando en la punta de cualquier categoría ni vendiendo el SÍ de los dichos.

## Cómo se prueba, se cruza y se lee

Los comandos van con `python -m edgelab` adelante; los módulos son de `edgelab.sdk` (firmas: `codigo sdk.contexto_minuto`).

- **Probar una idea nueva:** `donde` → `buscar "<idea>"` → `exige --dias-mes N --mercado M --ventana HH:MM-HH:MM --familia F` → motivo en IDEAS.md y en cada ficha, subido → `armar <lote> --senal … --ventana … --stop …` → `explorar <lote>`. Con tres ideas o más separa solo las que no se pueden medir o usar y mide todas las demás, como vinieron y con su versión más barata al lado. Escribí muchas ideas distintas con motivo y no las pulas a mano. Avisa si la regla pisa una noticia. El bruto tiene que cubrir el costo; si no, se corta.
- **Leer el resultado:** `leer <lote>`: cuánto gana, de dónde sale, si es ruido, qué dieron afuera las parecidas y si es una apuesta ya leída con otro nombre.
- **Mejorar una regla que ya gana:** `edgelab.sdk.variantes`: `preparar`, `elegir_afuera` (elige dejando un año afuera) y `prueba_neutra`. Mover varias perillas a la vez y quedarse con la mejor no conserva.
- **Cruzar una regla con el estado de 15 mercados:** `contexto_minuto.de_operaciones` ordena las entradas; `contexto_minuto.contexto(X, T)` da factores con signo y estados justo antes de cada una; `barrido.cruces(S, E)` los combina y `barrido.juzgar(X, y, bloque, az, dia=…)` dice si lo aprendido del pasado acierta después. Con menos de 1.200 operaciones casi todo es ruido: juntar reglas parecidas.
- **Cruzar con un dato diario:** Unir por fecha con el último valor publicado ANTES de la sesión (`merge_asof` con `allow_exact_matches=False`), nunca el del mismo día. Después `causa.p_causa`: ¿paga la causa o el horario?
- **Idea de calendario o flujo obligado:** `tanda.Regla` (un lado por sesión y un horario) y `tanda.principal`: cuenta los días antes de medir, prueba que no use futuro, mide y replica en otros mercados.
- **Llevarla a otro mercado:** `trasladar <lote> --mercados …`: adapta reloj, umbrales, tamaño y costo. No copiar los números a mano.
- **¿Suma a lo que hay?:** `aporte <ID|lote>` y `aporte.suma_a_canasta`. Mirar la columna «Se parece a»: dos reglas que ganan el mismo día son una apuesta.
- **Antes de abrir REP u HOLDOUT:** Permiso de Nico, `potencia`, pre-registro, `bloquear`, `puerta`. Una lectura y queda gastada.

## Ya probado: no volver a proponerlo

Resumen de 426 notas cerradas. Antes de proponer o recomendar algo parecido: `buscar "<idea>"` y `nota <id>`. Sólo se reabre con un dato o un motivo nuevo, dicho con todas las letras.

- **Nasdaq, ORB y rupturas:** Mejorar ORB_NQ o RUPTURA_PREVIA con otra salida, stop, tamaño, giro, segunda entrada, límite, filtros, gamma, ticks, VIX por minuto o días con compañía; rupturas de la tarde, del mediodía, de madrugada, de volatilidad o de 10:00. (`F-ORB-CONTEXTO-GESTION-NO-MEJORA`)
- **Llevar lo del Nasdaq a otro lado:** T, R, Z, V, ORB y los demás módulos en ES, YM, RTY, EMD, oro, Europa o materias primas; aperturas de Londres, Europa y COMEX. (`F-TRASLADO-LO-QUE-FALLA-EN-NQ-FALLA-AFUERA`)
- **Otras patas para la cuenta de 50K:** Cualquier ficha intradía ya medida al lado de ORB_NQ; patas chicas, grupos de rupturas o las ocho reglas junto a T+R+Z; tamaño por acuerdo entre reglas. (`F-REPASO-INTRADIA-EN-LA-CUENTA`)
- **IBS y comprar caídas:** Más frecuencia, orden límite, filtro o multiplicador de IBS; caídas fuertes, rachas, lo más caído de ayer, debajo de la media de 25; índices de otros países. (`F-IBS-MAS-FRECUENCIA-NO`)
- **Miedo y VIX:** Formas del VIX, VIX por minuto, miedo de un mercado contra otro, PANICO en cripto, juntar avisos de miedo o nocturnos, horas sin comprador, ETF de volatilidad. (`F-AVISOS-NOCTURNOS-REP-HOLDOUT-NO`)
- **Opciones y gamma:** Paredes, cruce de gamma, charm, vanna, imán de strikes, 0DTE, banda implícita; vender opciones cortas o protección. (`F-GAMMA-PAREDES-REGLAS-PROPIAS-NO`)
- **Flujos obligados y fechas fijas:** Cierre y ETF apalancados, fin de mes, pensiones 60/40, fixings, cambio de contrato, vencimientos, llamados de margen, recompras, OPI, caja del Tesoro, compras de la Fed, GLD. (`F-FLUJOS-HORA-FIJA-NO`)
- **Noticias y Fed:** Sorpresa del dato, primer impulso de las 08:30, discursos, mañana previa y días posteriores a la Fed, balances en el índice, posteos y 8-K. (`F-HECHOS-CON-MINUTO-NO`)
- **Bonos y subastas:** Ciclo de subastas del Tesoro, resultado de la subasta, duración de fin de mes, seguir lo de ayer, bonos que mandan con miedo. (`F-SUBASTAS-TESORO-INTRADIA-NO`)
- **Un mercado que anticipa a otro:** Adelanto y rezago por minutos u horas, índice atrasado, rotación, valor relativo, pares, acuerdo entre mercados, Asia a Europa. (`F-UN-MERCADO-ARRASTRA-A-OTRO-NO`)
- **Oro y metales:** 03:01, 05:30 y minuto fijo, refugio escrito a mano, Shanghái y datos chinos, tasa real, rupturas de noche, variantes de la reapertura, mineras, Donchian. (`F-ORO-0301-REP-HOLDOUT-NO`)
- **Petróleo y gas:** Inventarios de las 10:30, liquidación, ETF apalancados, miedo propio, ocho reglas con motivo. (`F-PETROLEO-ORO-CON-MOTIVO-NO`)
- **Divisas:** Cajas y rupturas de sesión, reversión de Londres, moneda fuerte contra débil, vaivén en los fix, fin de mes, carry, yen tras choque o con volatilidad, Nikkei nocturno. (`F-MONEDA-FUERTE-CONTRA-DEBIL-NO`)
- **Golpes y reversión intradía:** Ir contra golpes de 5, 10 o 30 minutos, en horas flacas, fuera de hora o tras aperturas; VWAP, bandas, pre-rango; quedó atrapado en otras franjas; huecos. (`F-HORAS-FLACAS-GENERAL-NO`)
- **Volumen, zonas y figuras:** Perfil de volumen, vacíos, campanas y mordidas, value area, LuxImb, HFT, BigTrap2, picos como filtro general, Initial Balance, IFVG, mecanismos de YouTube y reels. (`F-VACIOS-VOLUMEN-M1-NO-PAGA`)
- **Ticks y flujo de órdenes:** Lecturas de ticks como regla o filtro, divergencia de delta, demorar o cortar por flujo del minuto, liquidez L1. (`F-TICKS-DIEZ-MERCADOS-SIN-REGLA`)
- **Mercado trabado y doble pico:** Otras salidas, filtros, horas, temporalidades y mercados; ya leídos afuera. (`F-TRABADO-CON-AMPLITUD-HOLDOUT`)
- **Acciones intradía:** ORB de acciones en juego, niveles, salto o vela, balances, fusiones, gigantes, amplitud como señal del índice. (`F-ACCIONES-ORB-EN-JUEGO-NO`)
- **Momentum y tendencia:** Momentum de sólo precio, última media hora, tendencia diaria en rebanadas, seis reglas con motivo, retroceso en tendencia, carry de futuros. (`F-MOMENTUM-LENTO-FUTUROS-SIN-NETO`)
- **Modelos y métodos automáticos:** Builder, Mini-Builder, V3 a V8, SQX, barridos masivos, votos de reglas débiles, KNN, Markov, días parecidos, Wasserstein, elegir por lo reciente o la mejor celda, rescatar las que no pasaron el azar. (`F-SELECCION-EN-GRILLAS-GRANDES`)
- **Combinar condiciones:** Filtros de la web, cadenas de tres causas, doce combinaciones, pares de estados, causas a partes iguales, sumar señales de la misma información. (`F-CAUSAS-SUMADAS-A-PARTES-IGUALES-NO-PAGAN`)
- **Manejo de la operación:** Stop corto, arrastre, parciales, cortar al rato, entrar en el retroceso, no cerrar a las 15:55, optimizar perillas, freno diario. (`F-OPTIMIZAR-INTRADIA-NO-PAGA`)
- **Datos raros:** Clima, luna, COT, texto, 85 series ajenas al mercado. (`F-DATOS-RAROS-DIARIOS-NO`)
- **Cripto:** Intradía en BTC, ETH y altcoins, ruptura de Nueva York, grupos, contratos nuevos, liquidaciones, funding solo y entre exchanges, desbloqueos, vencimiento de Deribit, otros factores neutrales, FC84, manejar distinto el COMBO. (`F-CRIPTO-INTRADIA-SIN-BRUTO`)
- **Mercados de predicción y binarias:** Kalshi en índices y petróleo, opciones binarias por minuto. (`F-KALSHI-INDICES-PETROLEO-NO`)
- **Bibliotecas ajenas:** FundedSync fuera de T, R y Z, AlgoTradingHub, Option Alpha, HobbieCode, positionalpha, SSRN, AGT. (`F-POSITIONALPHA-BIBLIOTECA-NO`)

**Cerrado después:**
- Acciones argentinas: comprar las 5 más fuertes de las 20 más operadas (3, 6 o 12 meses) y rotar cada uno o tre (`F-ACCIONES-ARGENTINAS-LAS-MAS-FUERTES-NO`)
- Comprar la acción argentina barata contra su ADR de Nueva York, o el CEDEAR barato contra la acción original,  (`F-ADR-CONTRA-LOCAL-ARGENTINA-NO-PAGA`)
- Comprar en diciembre los fondos cerrados más caídos del año, o cada semana los más baratos contra sus pares (`F-FONDOS-CERRADOS-DICIEMBRE-NO`)
- Pares de ADR brasileños: entrar a 2 desvíos y salir al volver (`F-PARES-BRASIL-SE-APAGO`)
- Rotar bonos argentinos por ley o por curva sólo con el cociente a 1,5 o 2 desvíos (`F-BONOS-AR-CON-BANDA-MUERTA-NO`)
- Comprar en la apertura la local muy atrasada o tras un feriado, el dólar implícito de cada bono, y estar en Ar (`F-ARGENTINA-LADO-BARATO-RESTO-NO`)
- Kalshi, todas las categorías: dejar una oferta un centavo (o 2, 3 y 5) arriba del último precio y esperar el r (`F-KALSHI-ESPERAR-EN-LA-PUNTA-NO`)
- Kalshi «¿dirá tal palabra?»: comprar NO a las seis horas de abierto, o esperar vendiendo el SÍ, sin Trump ni d (`F-KALSHI-DICHOS-VENDER-SI-NO-SE-REPITE`)

## Planes y pasos ya estudiados

- **Qué cuenta conviene:** Ya comparado el 2026-12-25 y actualizado el 2027-01-02: T+R+Z en Lucid Flex 50K más CRIPTO_COMBO sola en HyroTrader, las siguientes con lo cobrado; capital propio rinde mucho menos. No rehacerlo salvo que cambie una regla o una ventaja. (`docs/research/camino_mas_rendidor_20270102/EXPLORACION.md`)
- **Robot de T+R+Z en FTMO:** NUNCA se corrió en MT5. Se pidió cuatro veces desde el 2026-12-23. Ya se comparó sólo el gemelo de C# con Python (99 a 100 % de entradas). Falta el probador de MT5 con fechas anteriores a octubre, en la PC de Nico. Antes: el archivo de operaciones se borra si el robot se reinicia. (`docs/research/auditoria_seis_agentes_20261224/conexion.md`)
- **Permiso de las firmas:** Falta la respuesta escrita de Lucid y de FTMO sobre usar T, R y Z, que son de un producto comercial. Sin respuesta registrada. (`docs/research/plan_cuentas_conjunto_20261225/EXPLORACION.md`)
- **IBS y PÁNICO en cuentas de CFD:** Descartado: pierden 8 de cada 10 veces a mitad de ventaja. (`docs/research/canon_swing_20261225/EXPLORACION.md`)
- **Varias cuentas con lo mismo, o más micros:** Descartado: multiplica la pérdida, no reparte el riesgo. (`docs/cartera/CUENTAS_Y_ROTACION.md`)
