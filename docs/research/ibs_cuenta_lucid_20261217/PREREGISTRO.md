# Pre-registro: ibs_cuenta_lucid_20261217 (`IBS_CUENTA_LUCID`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF3 descriptivo de cuenta (sesiones DESC y REP de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` afuera de todas las patas).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `cartera_lucid_20261125` (8 estrategias en LucidFlex 150K, p de cobrar más que la evaluación 0,27 con media contraída, con meses HOLDOUT adentro); `F-IBS-SESION-SIGUIENTE-PROP` (PISTA_VIVA); `F-IBS-MULTIPLICADOR-PROP-NO` (como filtro no sirve: queda como pata propia).
Cambio respecto a falla previa: la pata IBS entra como pata nueva de la cuenta, no como filtro; todas las patas se recortan a DESC y REP.
Puerta previa (sin mirar ganancias): no aplica (cuenta).
Potencia previa: (conteo sin resultados) pata IBS sólo en ES y NQ (micros de la cartera): 128 + 129 operaciones 2019–2026 en DESC y REP (≈ 3,8 por mes juntas). La simulación es descriptiva; la pata ya mostró +0,13 R en REP sin potencia.
Encaje: cuenta=intradia_prop; ops_mes=3.8; ops_rep=257; bruto_sd=0.06

## Regla (fija)
1. Cartera base: las 8 de `tools/cartera_lucid.ESTR` (corridas NT8), sin cambios.
2. Pata IBS: compra 1 micro MES y 1 MNQ a la apertura de las 09:30 tras un IBS < 0,10 de la víspera, venta a la apertura de las 15:55, fricción base de `edgelab.costos`. El riesgo para el tamaño (planes de riesgo) es 1 desvío de la sesión.
3. Cuenta LucidFlex 150K con el simulador de `tools/cartera_lucid._sim_cuenta`: planes UNOx1, UNOx2, UNOx3, INV_VOL B200 y B400; 10.000 caminos; media real, contraída a la mitad y cero. Días fuera de DESC y REP se sacan de la serie.

## Decisión
- La pata se suma a la cartera para forward si con media contraída sube la probabilidad de cobrar más que la evaluación en al menos 3 de los 5 planes y no empeora en ninguno más de 0,02.
- Correlación diaria base contra IBS informada.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** una pata con ventaja propia y casi sin correlación con la cartera baja la varianza relativa de la cuenta y acorta el camino al objetivo.
- **Cómo podría refutarse:** no sube la probabilidad de cobrar, o la sube sólo con media real y no contraída.

K68: excluye — sesiones con empalme fuera de la tabla de IBS
Diagnóstico de mecanismo: no aplica — simulación de cuenta con planes fijos
Pregunta 1: diferencia de probabilidad de cobrar (media contraída) con y sin la pata, por plan.
Pregunta 2: la simulación con media cero de la cartera con IBS: ¿la cuenta da algo sin ventaja?
Frecuencia: unas 3,8 operaciones IBS por mes sumadas a las de la cartera.
