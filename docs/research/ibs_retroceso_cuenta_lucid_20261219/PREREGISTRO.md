# Pre-registro: ibs_retroceso_cuenta_lucid_20261219 (`IBS_RETROCESO_CUENTA_LUCID`, `1` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-19
Etapa del embudo: EF3 (simulación de cuenta prop con una pata ya medida; `DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `ibs_cuenta_lucid_20261217` (pata IBS base 09:30 en ES y NQ dentro de LucidFlex 150K: suma cobrado esperado 32–139 USD y casi no cambia la probabilidad de cobrar; media contraída fija a la mitad). `ibs_retroceso_ejecucion_20261219` (REPLICA): la entrada en retroceso de 0,25 U con fill «atraviesa» deja 0,219 R neto en DESC y 0,215 R en REP, casi el doble que la base (0,125 / 0,131), en ES, NQ, YM y RTY. Contracción del libro de evidencia para esta pata (DESC excluido por ser donde se eligió la entrada; REP Sharpe 0,80 en 42 meses): media posterior 0,45 con prior de mezcla de reversión p 0,38 (factor 0,51 sobre DESC) y 0,29–0,34 con priors más escépticos (factor 0,32–0,38).
Cambio respecto a falla previa: la pata es la versión con retroceso y fill realista (casi el doble de neto por operación), en los cuatro índices, y la media se contrae con el libro de evidencia en vez de un factor fijo.
Puerta previa (sin mirar ganancias): no aplica (cuenta).
Potencia previa: (conteo de la campaña de ejecución, sin resultados nuevos) 177 operaciones en REP y ≈ 4,4 por mes en DESC en los cuatro índices; la simulación de cuenta es descriptiva.
Encaje: cuenta=intradia_prop; ops_mes=4.4; ops_rep=177; bruto_sd=0.06

## Regla (fija)

1. Cartera base: las 8 de `tools/cartera_lucid.ESTR`, sin cambios.
2. Pata RET: 1 micro (MES, MNQ, MYM, M2K) por señal de `RETROCESO_025U_ATRAVIESA` de `tools/ibs_retroceso_ejecucion_20261219.py`, entrada a la hora de la vela del fill, salida a la apertura de las 15:55; puntos = (exp(R bruto × U) − 1) × precio de 09:30; fricción base de `edgelab.costos`. Riesgo para el tamaño: 1 desvío de la sesión.
3. Cuenta LucidFlex 150K con `tools/cartera_lucid._sim_cuenta`: planes UNOx1, UNOx2, UNOx3, INV_VOL B200 y B400; 10.000 caminos; días fuera de DESC y REP afuera; desde 2020.
4. Medias simuladas: la del desarrollo (1,0), contraída con el libro (0,51), escéptica (0,32) y cero.
5. Tres carteras: sin IBS, con la pata IBS base de `ibs_cuenta_lucid_20261217` (ES, NQ), con la pata RET (cuatro índices).

## Decisión (declarada antes de correr)

- La pata RET reemplaza a la base en el forward de la cuenta si, con media 0,51, sube la probabilidad de cobrar más que la evaluación respecto de la cartera sin IBS en al menos 3 de 5 planes, no empeora ninguno más de 0,02, y no queda debajo de la pata base en más de 2 planes.
- Con media 0,32 se informa sin decidir (escenario escéptico).

## Justificación económica y cómo podría refutarse

- **Justificación económica:** una pata con el doble de neto por operación y cuatro mercados debería mover la cuenta más que la versión base, que sólo sumaba dinero esperado.
- **Cómo podría refutarse:** con media 0,51 no sube la probabilidad de cobrar en 3 de 5 planes, o la versión base hace lo mismo.

K68: excluye — como la campaña de ejecución.
Diagnóstico de mecanismo: no aplica — simulación de cuenta con planes fijos.
Pregunta 1: diferencia de probabilidad de cobrar con media 0,51, con y sin la pata RET, por plan.
Pregunta 2: la cuenta con media cero: ¿da algo sin ventaja?
Frecuencia: ≈ 4,4 operaciones RET por mes sumadas a las de la cartera.
