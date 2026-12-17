# Pre-registro: valor relativo intradía, plata/oro y euro/libra (`VALOR_RELATIVO_INTRADIA_20261217`, 4 pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y, sólo si pasa, `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` no se leen).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `PAR-NQES-R` (NQ contra ES, velas cortas) no dio candidatas. `OU-1` vio reversión en ZB a 5 minutos, compatible con rebote de la punta. Estos pares no se habían medido.
Cambio respecto a falla previa: mercados que no son acciones, horizonte de seis horas en vez de minutos y spread medido de la plata.
Puerta previa (sin mirar ganancias): `python -m edgelab movimiento ZB:ZN SI:GC 6E:6B --ventana 10:00-15:55`. ZN contra ZB se descarta ahí: la diferencia se mueve 17,8 pb y las dos patas cuestan 13,9. Plata/oro y euro/libra necesitan 0,48 y 0,40 desvíos de bruto para dejar el doble del costo.
Potencia previa: con |z| ≥ 1,5 se esperan unas 250 a 350 operaciones DESC por regla. Con un efecto de 0,40 desvíos, t mayor que 6; con 0,15, t 2,6, pero eso no paga el costo.

## Regla (fija, sin perillas a elegir)
1. Residuo = retorno de A − beta × retorno de B, con beta de las 120 sesiones previas en la misma ventana. A/B: plata/oro (SI/GC) y euro/libra (6E/6B).
2. Señal a las 10:00 NY: z del residuo acumulado desde las 18:05 de la víspera (`NOCHE`) o desde las 08:00 (`MANANA`), sobre su desvío de las 120 sesiones previas.
3. Si |z| ≥ 1,5, entra **en contra** del desvío en la apertura de la vela 10:01, con las dos patas, y sale en la apertura de la vela 15:55. Sin stop.
4. 1 R = desvío previo (120 sesiones) del residuo de la ventana operada.

## Costos
Las dos patas, `costos.friccion_rt_puntos` base y adverso, la segunda por |beta|. El redondeo a contratos enteros no se cobra (declarado).

## Decisión (`edgelab.sdk.regla_fija`)
- DESC: nominada si el neto mensual es positivo, pasa BH q 0,10 sobre 4, bruto ≥ 2 × costo, neto adverso > 0 y p de placebo ≤ 0,10.
- REP: una sola lectura y sólo de las nominadas. `REPLICA` si neto > 0 y p ≤ 0,10.
- Si el neto 2022–2026 es ≤ 0, no se opera aunque replique.

## Justificación económica y cómo podría refutarse
- **Justificación económica:** los dos mercados comparten el mismo motor; un flujo grande en uno solo lo separa del otro y quien provee liquidez cobra por cerrar la diferencia. No depende de que suban las acciones y cierra en el día.
- **Cómo podría refutarse:** neto ≤ 0, o que ir en contra rinda lo mismo en los días de desvío chico (el desvío es información, no presión).

K68: excluye — sesiones con empalme en cualquiera de las dos patas afuera.
Diagnóstico de mecanismo: no aplica — cuatro reglas fijas, sin grilla.
Pregunta 1: media mensual neta contra cero en DESC, BH (q = 0,10) sobre 4 pruebas; REP aparte.
Pregunta 2: exceso sobre ir en contra los días con |z| < 1,5 (400 sorteos).
Frecuencia: entre 2 y 3 operaciones por mes y regla.
