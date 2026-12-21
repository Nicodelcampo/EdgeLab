# Pre-registro: ibs_retroceso_traslado_20261219 (`IBS_RETROCESO_TRASLADO`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-19
Etapa del embudo: EF2/EF3 (traslado de una regla congelada; `DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `ibs_retroceso_ejecucion_20261219` (REPLICA en ES/NQ/YM/RTY con fill «atraviesa»: DESC 0,219 R, REP 0,215 R). Nico pidió sumar todos los índices disponibles: en `data/m1nt8` quedan EMD y NKD (los internacionales en CFD ya fallaron: `F-IBS-RTH-INTL-NO`, `F-IBS-INTL6-M1-Y-XS-MN-NO`). `F-IBS-INDICES-TRANSFIERE-REP`: el IBS de cierre a cierre de NQ ya se trasladó a EMD y se leyó su REP una vez. Esa regla incluye la sesión siguiente, así que **el REP de EMD no es limpio para esta regla**: su lectura cuenta como réplica débil. NKD nunca se midió con IBS.
Cambio respecto a falla previa: no hay regla nueva; es la misma regla congelada en dos mercados más, para ganar amplitud.
Puerta previa (sin mirar ganancias): `python -m edgelab movimiento EMD NKD --ventana 09:35-15:55`: EMD 0,06 sd, NKD 0,27 sd de bruto necesario (HAY_LUGAR los dos; NKD cuesta 4,5 veces más en desvíos). Los costos son canónicos con spread medido (`config/costos/costos_canonicos.json`).
Potencia previa: (lápiz) con la frecuencia de RTY (0,6 por mes) a la de ES (1,3), cada mercado agrega 80–180 operaciones en DESC. Con 0,2 R por operación y desvío ≈ 1,5 R, un mercado solo tiene t ≈ 1,2–1,8 en DESC: el traslado se lee por mercado y también sumado a los cuatro.
Encaje: cuenta=intradia_prop; ops_mes=5.9; ops_rep=237; bruto_sd=0.27
Nota de encaje: la frecuencia es de la pata completa (ES, NQ, YM, RTY + EMD, NKD), no de EMD y NKD solos (≈ 1,5 por mes). En días distintos la pata opera ≈ 2–3 por mes: es una pata de cartera, no una estrategia que alcance sola el mínimo de una cuenta prop.

## Regla (fija)

1. Señal, entrada `RETROCESO_025U_ATRAVIESA`, salida, unidad y fill: los de `tools/ibs_retroceso_ejecucion_20261219.py`, sin cambios. Mercados: EMD (tick 0,10) y NKD (tick 5), sesión 09:30–15:55 NY. Costos: `costos.friccion_rt_puntos` de EMD y NKD (contrato completo: no hay micro con costo canónico).
2. Placebo `NADA`: la misma entrada los días sin señal.

## Enmienda antes de ver resultados (2026-12-19)

Al correr, `regla_fija` falló en el resumen de episodios antes de escribir nada. El conteo (sin retornos) muestra que NKD tiene 11 sesiones utilizables en todo el período: sus velas M1 casi no tienen operaciones a las 09:30 y 15:55 NY, donde la regla toma sus precios. Criterio de suficiencia agregado: **un mercado con menos de 30 operaciones con señal en DESC queda fuera** (NKD: 2). La familia sigue contada como 2 pruebas (conservador). EMD: 85 en DESC, 26 en REP.

## Decisión (`edgelab.sdk.regla_fija`)

- DESC con BH q 0,10 sobre 2; REP sólo de los nominados.
- Si un mercado replica, entra a la canasta de la pata con su posterior, contraído como el resto (prior de reversión). EMD cuenta su REP como réplica débil por el antecedente.
- **Operabilidad en props:** sin micro con costo canónico, ni EMD ni NKD son operables en una cuenta de 150K (riesgo de un contrato ≈ 1 desvío de la sesión ≈ 2.000–3.000 USD). Si replican, el paso siguiente es agregar MME y MNK a los costos canónicos con su fuente, no operar el contrato completo.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** la reversión tras un cierre en el mínimo en EE. UU. es un efecto de liquidez de la sesión de Nueva York. Los futuros de CME sobre otros índices que se negocian a la misma hora deberían mostrarlo si el mecanismo es de liquidez y no del índice.
- **Cómo podría refutarse:** neto ≤ 0 o placebo no superado en EMD y NKD.

K68: excluye — sesión con empalme o par de sesiones no contiguas afuera.
Diagnóstico de mecanismo: no aplica — regla congelada en dos mercados.
Pregunta 1: serie neta mensual por mercado en DESC y REP con BH (q = 0,10) sobre 2.
Pregunta 2: exceso frente al placebo `NADA` (400 sorteos).
Frecuencia: 0,6–1,3 operaciones por mes y mercado (por medir).
