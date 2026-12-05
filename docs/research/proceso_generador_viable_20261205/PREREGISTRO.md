# PROCESO_GENERADOR_VIABLE: el generador multiclase v3 medido como proceso (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF2. Sólo meses **DESC** de A5 (M1NT8, 2008-01 → 2025-07); REP, HOLDOUT A5 y TERMINAL no se leen.
- Familia nueva `PROCESO_GENERADOR_VIABLE` (padres `GEN_SESION2`, `METASIMU_FUTUROS`).
- **Pruebas:** 2 (una por variante del generador), BH q 0,10.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-05): «lo que más importa es el generador de estrategias, no cada estrategia en sí, por lo que el foco debe ir
  hacia maximizar el rendimiento del generador», y «cuantas más operaciones mejor».
- Paso 3 de `docs/research/auditoria_descartes_20261205/AUDITORIA.md`: el generador multiclase v3 (B) bajo el validador de procesos (C).
- Módulo: `tools/proceso_generador.py`, commiteado antes de correr. Lo nuevo es el puente entre el generador viable y el validador
  de procesos, más el placebo de dirección. Reutiliza `generador_viable.expandir/eventos_de`, `ejecucion.desenlaces` y
  `validador_proceso.simular_proceso_pasado`.
- Costos estimados permitidos: EMD, CL, NG, ZN, ZB, SI, HG (K33; estimados en `config/costos/costos_canonicos.json`). 6J queda
  fuera: no hay datos locales y su costo estimado es 0.

Cambio respecto a falla previa:
- Hasta ahora un generador se juzgaba por sus reglas una por una (G1–G7 sin retornos, y después DESC→REP de cada regla).
  - F-GEN-SESION2-REVERSION-SESION-NO mostró que así casi nada sobrevive.
  - Tampoco dice si el PROCESO (generar → elegir con lo pasado → operar lo elegido) gana plata.
- Acá se mide el proceso: en cada origen anual 2010–2025 se eligen K = 10 reglas sólo con los datos anteriores. La elección es por t
  del R neto en la muestra previa, con topes de 2 por instrumento y 4 por mecanismo, |ρ| ≤ 0,5 y ventaja requerida ≤ 0,07. Se operan el año
  siguiente y se compara contra el mismo proceso corrido sobre placebos de dirección.
- Esa medida es la que se busca maximizar.

Antecedentes:
- F-GEN-SESION2-REVERSION-SESION-NO (EN_SEGUIMIENTO): las reversiones intradía de sesión en índices no funcionaron una por una.
  - Por eso este v3 se mide en otras clases de activo y como proceso, no regla por regla.
- F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES (NO_REPETIR).
- F-METASIMU-FUTUROS-SIN-MATERIA-PRIMA: en futuros, las reglas genéricas H1 pierden contra el costo.
- F-STOP-GRANDE-FRENTE-A-FRICCION (PALANCA_DE_DISENO).
- `tools/antecedentes.py "generador viable multiclase sesión reversión compresión falso quiebre proceso validador"`.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — K1–K68:
- K28: motor único `ejecucion.desenlaces`, calibrado.
- K33: costos estimados declarados.
- K34: fricción canónica restada en R con el riesgo inicial de cada operación.
- K58: reloj NY real del generador.
- K68: tenencia dentro de una sesión, sin roll intermedio.
- Sesgo declarado: los mecanismos de sesión en índices ya se miraron en GEN_SESION2 (DESC); el universo de índices no es nuevo.

Potencia previa: el validador lee la serie mensual de la cartera elegida fuera de muestra. Son 16 orígenes por 7 meses DESC
por año, ≈ 112 meses, con un MDE del Sharpe anual con potencia 0,8 de ≈ 2,49·√(12/112) ≈ 0,81. Una variante que no pasa no queda
refutada si su Sharpe real está por debajo de 0,81: NO_LANZAR sin potencia se reporta como tal. El percentil contra 20 placebos tiene
una resolución de 0,05.

Diagnóstico de mecanismo:
- Sin grilla de proceso: un solo juego de parámetros del selector, el de V3-T (K = 10, topes 2/4, |ρ| ≤ 0,5, ventaja ≤ 0,07,
  ≥ 160 días IS).
- Por variante se reportan:
  - reglas del universo y operaciones por mes del universo y de la última selección;
  - cuántas pasan la ventaja requerida;
  - Sharpe y t fuera de muestra, la fracción de orígenes positivos y el Sharpe por origen (los episodios);
  - activos distintos y concentración de riesgo;
  - la curva por antigüedad (si lo elegido decae con los años);
  - el percentil contra los placebos y la compuerta del validador.

## Variantes (lo único que cambia es la materia prima del generador)
- **P1 — v3 tal cual.**
  - Plantillas `config/generador/plantillas_multiclase_v3.json`.
  - Instrumentos ES, NQ, CL, 6E, 6B, ZN, ZB, GC (cada plantilla con los suyos).
  - 65 reglas, sin contar el control.
- **P2 — v3 ampliado (palanca «más operaciones»).**
  - Plantillas `config/generador/plantillas_multiclase_v3_ampliado.json`, con los mismos mecanismos.
  - Cada uno en los 14 futuros locales sin 6J; WMR sólo en FX; víspera de feriado sólo en índices y bonos.
  - u ∈ {0,3; 0,5; 0,7} en los mecanismos de movimiento y {0,6; 0,7; 0,8} en compresión.
  - 279 reglas.

## Prueba
- Por variante:
  - `python tools/proceso_generador.py ops <plantillas> <insts> <ops.csv.gz> --semillas 20`;
  - después `validar <ops> --k 10 --corr 0.5 --edge 0.07`.
- **Estadístico primario:** el Sharpe mensual de la cartera elegida fuera de muestra (exceso). p = (1 + #placebos con Sharpe ≥ el
  real) / 21, y BH q 0,10 sobre las 2 variantes.
- **Generador habilitado para el paso siguiente** (forward o REP del proceso):
  - p pasa BH;
  - compuerta del validador PILOTO_CHICO o APROBADO_LANZAR;
  - entre las dos variantes que cumplan, la de mayor Sharpe por mes; con empate en el IC, la de más operaciones por mes.
- Si ninguna variante lo cumple, el generador v3 no se usa como fábrica, y lo que se aprende de la medida (qué mecanismos elige, si decae)
  guía la materia prima del paso siguiente.

## Justificación económica
- Un generador vale por lo que produce lo que elige, no por cada regla. Si el proceso de elegir con lo pasado tiene ventaja contra el
  azar de dirección, sus salidas siguientes la heredan sin validarlas una por una (el forward las confirma).
- Más instrumentos y umbrales dan más operaciones y más mecanismos distintos para elegir. Eso aumenta la información por mes del proceso
  si la materia prima tiene ventaja. Si no la tiene, sólo agrega selección de ruido, y el placebo lo descuenta.

## Cómo podría refutarse
- El proceso no supera a sus placebos de dirección (percentil < 0,90), o su Sharpe fuera de muestra ≤ 0.
- P2 no mejora a P1: más operaciones de la misma materia prima no agregan ventaja por mes.
- Lo elegido decae con la antigüedad: la curva por años desde el origen baja a ≤ 0 al segundo año.
