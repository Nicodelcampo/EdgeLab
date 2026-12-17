# Triage con encogimiento medido por familia: pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 2 pruebas. Familia `TRIAGE_IDEAS` (calibración del proceso: no evalúa estrategias), campaña
`TRIAGE_ENCOGIMIENTO_20261212`. Etapa EF2. Sólo lee resultados DESC ya publicados en el repo (lotes 4, 5 y 6 de la ronda 2); no toca REP,
HOLDOUT, EMBARGO ni TERMINAL de A5 ni datos de mercado. North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/triage-encogimiento-20261212`, sobre `claude/triage-ideas-20261212` (PR 217) con `claude/generador-ronda2-20261211`
(PR 211) integrada. Pedido: Nico, 2026-12-12 «Continúa con lo que corresponda»; el coordinador lo bajó a «recalibrar el triage de potencia
previa con los resultados reales y sumarle un factor de encogimiento por familia (bruto medido en nuestro dato / bruto publicado), con
validación dejando una familia afuera, sólo DESC». Las decisiones de método son mías según el North Star (delegado por Nico el 2026-12-11).

## Justificación económica
El triage del PR 217 encoge todo efecto publicado por el mismo 0,42 (McLean-Pontiff 2016) y la puerta COSTO_ALTO del asignador pide que
el bruto esperado pague 2 veces el costo. Los resultados de la ronda 2 dicen que el encogimiento real no es uniforme: anuncios macro dio
bruto ≈ 0 contra 0,10 publicado; carry dio 0,05 por mercado y mes contra 0,35; en el lote 6, IBS en índices dio más bruto que el esperado
y SHOCK_REV dio bruto negativo. Si el encogimiento depende del mecanismo (o de la clase de activo), un factor medido en nuestro dato
ordenaría mejor qué ideas pasan la puerta de costo, y el asignador gastaría menos pruebas en ideas que mueren por fricción. Si es ruido
de celdas chicas, aplicar un factor por familia sobreajusta, y hay que saberlo antes de integrarlo.

## Casos (fijados en `tools/triage_encogimiento.py casos`, committeado con este pre-registro)
37 celdas de 12 familias, en 5 clases de activo:
- Lote 6 (32 celdas, `ideas_baratas_20261212/RESULTADO_LOTE6_DESC.md`): esperado = `calc.bruto / calc.costo` de IDEAS_T1/T2 (lo que el
  asignador declaró antes de correr, con el 0,42); medido = bruto R / fricción R de la tabla DESC.
- Lote 4 (`anuncios_macro_20261212`): ES, RTY, ZN y ZB, con el bruto publicado × 0,42 y el costo declarado en su pre-registro; medido = bruto
  y costo por evento del RESULTADO.md.
- Lote 5 (`carry_futuros_20261212`): la canasta de 14 mercados, bruto por mercado y mes (0,35 publicado × 0,42; costo declarado 0,02;
  medido 0,052 y 0,041).
Familia = mecanismo (el prefijo del id sin la tenencia `_Kn`). Clase = el primer tramo de `familia_corr` (o el de la canasta).
Los lotes 1 a 3 quedan afuera: sus pre-registros no declararon bruto esperado por evento, así que no hay esperado contra qué medir.
Unidad: q = bruto por evento / costo por evento, sin unidad (el lote 6 está en R y los lotes 4 y 5 en desvíos). El factor de encogimiento
es q_med / q_esp: igual a «bruto medido / bruto esperado» cuando el costo se estimó bien, y corrige además el costo cuando no (lote 4 lo
subestimó en ES).

## Rótulos
- Y1 (decide): el bruto medido paga la puerta, q_med ≥ 2 (la puerta COSTO_ALTO del asignador y de la enmienda ENMIENDA_PUERTA_BRUTO_DESC).
- Y2 (descriptivo): t del neto ≥ 1,5 en DESC. Sólo 4 celdas lo cumplen (todas IBS), así que no decide nada.

## Puntajes, todos fuera de muestra
- A (el triage de hoy): q_esp. Un encogimiento constante no cambia el orden, así que A es también «0,42 para todos».
- B (familia, dejando la celda afuera, LOCO): q_esp × f, con f = (n·f_fam + κ·f_glob)/(n + κ); f_fam = Σq_med/Σq_esp de las OTRAS
  celdas de la misma familia, f_glob el de todas las otras celdas, κ = 2, f recortado en 0. Una familia de una celda cae en f_glob. Es el
  factor que usaría el asignador para una idea nueva de una familia ya medida.
- C (familia afuera, LOFO): igual, pero f sale de las celdas de la MISMA clase de activo en las OTRAS familias, encogido hacia el global
  de las otras familias. Es el factor que usaría para una familia nueva.

## Pruebas y regla de decisión (2)
Prueba 1 = B contra A; prueba 2 = C contra A. Métrica: AUC (Mann-Whitney, empates a la mitad) del puntaje contra Y1, y MAE de q
predicho contra q_med. Incertidumbre: bootstrap por conglomerado (se remuestrean familias, 2.000 veces, semilla 20261212) de ΔAUC y ΔMAE.
VINCULANTE si ΔAUC ≥ 0,05, P(ΔAUC > 0) ≥ 0,80 y ΔMAE ≤ 0 (el factor no empeora el nivel). Entonces el asignador usa ese factor:
B para familias ya medidas, C para familias nuevas, con la tabla de factores en `config/` y la función en `presupuesto.py`.
NO_MEJORA en otro caso: el triage queda como está (0,42 para todos y la puerta con el bruto medido en calibración, `bruto_puerta` del
PR 211), y la tabla de factores se publica sólo como descriptivo.

## Cómo podría refutarse
ΔAUC < 0,05 o P(ΔAUC > 0) < 0,80: el factor por familia no ordena mejor qué ideas pasan la puerta que el triage actual, o lo hace por
una o dos familias que el bootstrap por conglomerado saca. ΔMAE > 0: el factor ordena pero empeora el nivel (sobreencoge o infla).

## Sesgo declarado
Los desenlaces ya se vieron en agregado (tablas de los lotes 4, 5 y 6) antes de escribir esto: es una calibración retrospectiva. Lo que
este pre-registro fija es el análisis (casos, rótulo, κ, regla) para que no se elija después; no hay variantes de κ ni de rótulo que
decidan (κ 0,5 y 5, puerta 1× y sin lotes 4 y 5 van como sensibilidad). Las celdas de una familia están correlacionadas (mismo
mecanismo, distinto mercado o tenencia): por eso el bootstrap es por familia y la prueba que importa para familias nuevas es la C.

Antecedentes: `python tools/antecedentes.py "encogimiento factor familia bruto medido publicado triage"` → familias parecidas sólo por palabras (CRIPTO_*, FILTROS_CONTEXTO, HFT_*); NO_REPETIR por palabras sueltas
(F-SELECCION-EN-GRILLAS-GRANDES, F-LIT-MACRO-CFD, F-VWAP-BANDA3-REVERSION), ninguno sobre triage ni encogimiento;
continúa TRIAGE_IDEAS_20261212 (PR 217), que dejó el decaimiento por publicación como corrección declarada, no medida. Reutilizo `auc`
de `tools/triage_ideas.py` y `bruto_esperado` de `presupuesto.py` tal cual.
Potencia previa: 37 celdas, 12 familias; Y1 con unas 12 positivas (las celdas del lote 6 con bruto ≥ 2× fricción). Con 12 contra 25 el
error estándar del AUC es ≈ 0,09 (Hanley-McNeil) y con conglomerados más; ΔAUC ≥ 0,05 con P ≥ 0,80 sólo pasa si el factor ordena
bastante mejor en varias familias. Es exigente a propósito: el costo de integrar un factor que sobreajusta es repartir mal la ronda 3.
Cambio respecto a falla previa: no es una estrategia; no reabre ninguna fila NO_REPETIR (ANUNCIOS_MACRO, CARRY_FUTUROS y las celdas del
lote 6 son casos de calibración, no se vuelven a probar).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8: §A5 (sólo DESC), K51 (contar antes de correr), unidades declaradas (q sin unidad).
Diagnóstico de mecanismo: no aplica; no hay grilla. κ, rótulos y regla se fijan acá y en el código committeado.
Frecuencia: no aplica; no es una estrategia, no opera. Mide un factor del triage sobre ideas.
K68: excluye; no lee M1 de NT8 ni ningún dato de mercado, sólo tablas de resultados ya publicadas.
Pregunta 1: ¿predice? ΔAUC y ΔMAE de B y de C contra A con la regla de arriba.
Pregunta 2: ¿de dónde? (no mata) factor por familia, qué familias cargan la diferencia, calibración en nivel de β (Σβ contra GANA
observadas en el lote 6 y en los lotes 4 y 5), AUC contra Y2, y las sensibilidades declaradas.

## Contexto que no entra como caso
Mini-Builder y SQX (PR 212: no cumplen la potencia mínima) y las fuentes de muestra de confirmación (PR 220: ninguna pasa) no tienen
bruto esperado contra medido por celda; se citan en el resultado como coherencia de la potencia, no se miden.
