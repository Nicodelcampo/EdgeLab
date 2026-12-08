# Pre-registro — Firma de régimen del generador sobre un pool as-of (Pool B)

Estado: VIGENTE — pre-registro committeado antes de correr el análisis.

North Star sha256: 16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345
Fecha: 2026-12-08 · Etapa del embudo: EF2 (exploratorio sobre DESC+REP de A5; no abre ningún holdout) · Familia: GENERADOR_POOL_ASOF

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §1 (cadena estándar), §6 (errores K y guardas) y §7 (diagnóstico de grilla);
también `auditoria_generador_pool_curado_20261208/INFORME_AUDITORIA.md`, que motiva esta corrida.

Antecedentes: `python tools/antecedentes.py "generador regimen walk-forward seleccion al azar pool decaimiento vida media"`.
Encontró, y esta corrida reutiliza en lugar de reconstruir:
- `F-REGIMEN-OFFLINE` (NO_REPETIR): rotar por rendimiento reciente de 1–3 meses le gana poco al azar y da R neto negativo.
- `F-VIDA-VENTAJA-DERIVA-LENTA`: las medias verdaderas derivan lento (ρ ≈ 0,99), no se prenden y apagan en meses.
- `F-CONTRACCION-EMPIRICA-EMBUDO`: lo elegido en una sola criba conserva ≈ 0 en la réplica.
- `F-PROCESO-GENERADOR-V3-SIN-VENTAJA` (NO_REPETIR): reglas de sesión genéricas sin dirección.
- `F-GENERADOR-POOL-ASOF-NULO-SELECCION`: el diseño de esta corrida.

Código reutilizado:
- el Pool B de `tools/run_motor_regimen_2etapas.py::_construir_pool_b` (540 celdas M1 más cruzados, sin cambios);
- `edgelab.research.motor_regimen_2etapas.seleccionar_etapa1` y `replicar_etapa2`.

Cambio respecto a falla previa: `F-REGIMEN-OFFLINE` midió la rotación contra el nulo de signo y contra la mejor estática
dentro de cubos ya existentes. Esta corrida cambia tres cosas estructurales:
1. El pool es una grilla fija no curada («as-of»).
2. La habilidad del generador se mide contra elegir AL AZAR la misma cantidad dentro del mismo pool y del mismo fold.
3. Se mide la curva de esa ventaja por horizonte (meses 1 a 12 después de la elección), que es lo que distingue régimen
   (ventaja que decae con vida media) de sobreajuste (≈ 0 desde el mes 1) y de ventaja estructural (plana).

No se elige ninguna regla para operar.

## Hipótesis

Pregunta de Nico (2026-12-08): ¿existe un generador que, con datos hasta una fecha, elija estrategias que rinden más en los
meses siguientes, y cuya ventaja tiene la forma de un régimen?

Justificación económica: si hay regímenes reales de meses (la volatilidad, la composición de participantes o la
microestructura cambian), una regla con ventaja reciente tiene una probabilidad mayor que el promedio de seguir teniéndola
durante un tiempo. El generador explota esa persistencia. Si no la hay, elegir por rendimiento reciente equivale a elegir
al azar más el ruido de la elección.

Cómo podría refutarse: si, para los tres selectores, la ventaja media sobre la selección al azar en los meses 1–3 después
de la elección no es mayor que cero (p ≥ 0,10 contra el nulo de selección), el generador no tiene habilidad sobre un pool
genérico. Si la ventaja existe pero el R neto absoluto de lo elegido es ≤ 0, tiene habilidad relativa pero no produce
estrategias operables.

## Diseño (congelado)

- **Pool:** Pool B. NQ, ES, YM, GC y 6E; familias GAP, ORB, MOM3 y demás de `_construir_pool_b`, con sus vecinos y cruces
  sensor ≠ ejecución. Sesiones DESC+REP de A5, 2015-01 a 2026-09. Ninguna sesión HOLDOUT, EMBARGO ni TERMINAL.
- **Folds:** cada 21 sesiones, desde la sesión 264.
- **Selectores** (3 pruebas primarias, BH q 0,10 entre ellas):
  - **S1 «2 etapas»:** `seleccionar_etapa1` con `w_is` 180, `k_top` 20, `min_ops_is` 20, `min_dias_is` 20, `max_friccion_rel`
    0,08, `min_meseta` 0,50 y `max_por_grupo` 2, seguido de `replicar_etapa2` con `w_rep` 84, `min_ops_rep` 10,
    `min_dias_rep` 10 y `alpha_bh` 0,15. Son los parámetros del Pool B en `run_motor_regimen_2etapas.py`.
  - **S2 «1 etapa meseta decorr»:** `seleccionar_etapa1` con `w_is` 189, `k_top` 10, `min_meseta` 0,35, `max_corr_mismo_grupo`
    0,45 y el resto igual a S1 (los parámetros de G3).
  - **S3 «top-k ingenuo»:** las 10 de mayor R medio en los últimos 189 días con ≥ 20 operaciones, sin meseta ni fricción.
- **Nulo de selección** (B = 500): en cada fold, elegir al azar la misma cantidad que el selector entre las celdas
  elegibles (≥ 20 operaciones en la ventana IS del selector).
- **Medida:** para cada fold y horizonte h = 1…12 (bloques de 21 sesiones desde el fold), el R medio por celda-día de lo
  elegido. La ventaja A_h es la media sobre folds de (elegido − nulo). El p unilateral de A_1-3 (meses 1–3 juntos) sale
  del percentil en la distribución de las 500 selecciones al azar.
- **Lectura de la forma:**
  - régimen: A_1-3 > 0 y A_10-12 < A_1-3, con una vida media estimada;
  - estructural: plana y > 0;
  - sobreajuste: A_1 ≈ 0.
- **Rentabilidad:** R neto medio por celda-día de lo elegido en h = 1–3, con su t por fold.

Diagnóstico de mecanismo: la perilla que se mide es el selector (S1, S2, S3), no una regla. Se reporta:
- cuántas celdas elige por fold y cuántas veces se repite la misma celda (número efectivo de elecciones distintas);
- la concentración por familia e instrumento;
- los episodios: cuántos folds aportan la ventaja (que no la haga un solo período).

Potencia previa: análisis analítico, sin operaciones previas propias. La unidad es el fold (≈ 120 folds en 2015–2026). En
F-REGIMEN-OFFLINE la ventaja sobre el azar fue de +0,06 a +0,09 R con t de 2,5 a 4,1. Con 120 folds, la mitad de ese
efecto da t ≈ 1,9 (potencia ≈ 0,6 a α 0,05). Por eso el informe publica la ventaja mínima detectable con potencia 0,8, y un
nulo sin potencia no cierra la familia.

Número efectivo de hipótesis: 3 primarias (una por selector, A_1-3). Las 12 lecturas por horizonte son descriptivas.

Riesgos y datos faltantes:
- El Pool B usa la mediana de ATR de toda la muestra para `friccion_rel` (mira levemente hacia adelante sólo en el filtro
  de fricción).
- Los meses HOLDOUT están intercalados, así que «21 sesiones» no es un mes calendario fijo.
- Sólo índices, oro y 6E en RTH.
