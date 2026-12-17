# Pre-registro: deriva_apertura_europea_20261217 (`DERIVA_APERTURA_EUROPEA`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `python -m edgelab buscar` (2026-12-17). `F-LIT-MACRO-CFD` (NO_REPETIR): la noche entera sin condición en CFD de Dukascopy, bruto +0,03 R que el spread se come. `F-C2VZ-VENTAJA-NOCTURNA`: la ventaja de C2_VZ está de noche (+0,067 ATR, t 3,72) y sugiere operarla dentro de la sesión CME. `OVERNIGHT-INV-*`: forma de la noche → apertura regular, no la apertura europea. `F-EOD-MOM-M1-FRICCION` (NO_REPETIR): la última media hora no paga; por eso no se prueba acá. Fuente externa: DR1 (`../frentes_props_20261217/deep_research/`), Boyarchenko, Larsen y Whelan (2023).
Cambio respecto a falla previa: futuros (no CFD), sólo dos horas alrededor de la apertura europea (no toda la noche) y sólo tras una venta en la sesión regular previa; costo de micros, que es lo que entra en una cuenta prop chica.
Puerta previa (sin mirar ganancias): `python -m edgelab movimiento ES RTY NQ YM --ventana 01:30-03:30`: desvío 25–35 pb contra 1,4–2,6 pb de costo del mini (HAY_LUGAR). Con el costo del micro la fricción es 0,18 desvíos por operación (mediana), así que la regla necesita ≈ 0,36 desvíos de bruto para pasar «bruto ≥ 2 costos».
Potencia previa: (conteo sin resultados) DESC 2007–2026, 137 meses, ≈ 3.000 operaciones por regla en ≈ 1.200–1.300 días con evento (21–23 operaciones/mes, cuatro mercados correlacionados: se mide por mes). Con bruto 0,36 desvíos (neto 0,18) y ≈ 1.600 observaciones efectivas, t ≈ 7; con bruto 0,25 (neto 0,07), t ≈ 2,8 pero no pasa el doble del costo; con 0,15 el neto es negativo.

## Regla (fija, sin perillas a elegir)
1. Mercados: ES, NQ, YM, RTY (datos M1 del mini, NT8); se opera el micro (MES, MNQ, MYM, M2K) y se cobra su costo.
2. Condición, conocida a las 16:00 de la víspera: el retorno de la sesión regular previa queda en su tercio más bajo contra las 250 sesiones anteriores (umbral causal, sin la sesión actual). Dos versiones: `VENTA_DIA` (09:30 → 15:55) y `VENTA_ULTIMA_HORA` (15:00 → 15:55). Si la víspera no es la sesión inmediata anterior (hueco > 4 días), no hay operación.
3. Compra en la apertura de la vela 01:30 NY y vende en la apertura de la vela 03:30 NY de la misma sesión CME (no cruza el cierre de las 16:45 de Lucid). Sin stop.
4. 1 R = desvío de las 120 sesiones previas del retorno 01:30 → 03:30 del mismo mercado.

## Costos
`costos.friccion_rt_puntos` del micro, base y adverso. El spread nocturno de ES/NQ/YM no está medido (M2K sí: 1,55–1,66 ticks a esa hora contra 1,76 de la sesión); por eso el neto adverso tiene que ser > 0.

## Decisión (`edgelab.sdk.regla_fija`)
- DESC: nominada si el neto mensual es positivo, pasa BH q 0,10 sobre 2, bruto ≥ 2 × costo, neto adverso > 0 y p de placebo ≤ 0,10.
- REP: una sola lectura y sólo de las nominadas. `REPLICA` si neto > 0 y p ≤ 0,10.
- Si el neto 2022–2026 es ≤ 0, no se opera aunque replique.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** quien compró la venta de la tarde (creadores de mercado) queda con inventario largo y lo descarga cuando vuelve la liquidez, que llega con la apertura de Fráncfort y Londres (02:00–03:00 NY); el precio sube en ese tramo. Boyarchenko, Larsen y Whelan (2023) documentan que la ganancia nocturna de los futuros del S&P se concentra ahí y es mayor tras ventas en EE. UU.
- **Cómo podría refutarse:** neto ≤ 0 en DESC o REP, neto adverso ≤ 0, o que el mismo tramo rinda igual los días sin venta (entonces es la prima nocturna general, que ya no paga el costo).

K68: excluye — saltos de empalme roll_nt8 excluidos en futuros NT8
Diagnóstico de mecanismo: no aplica — hipótesis prespecificada sin búsqueda de grilla
Pregunta 1: serie neta mensual en DESC y REP con BH (q = 0,10) sobre 2 pruebas.
Pregunta 2: exceso sobre el mismo tramo los días sin venta (`NADA`, 400 sorteos de igual cantidad).
Frecuencia: unas 22 operaciones por mes y regla (cuatro mercados, ≈ 9 días por mes).
