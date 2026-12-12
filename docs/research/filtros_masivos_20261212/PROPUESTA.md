# Filtros masivos sobre todas las estrategias vivas y casi-vivas (propuesta, 2026-12-12)

Estado: PROPUESTA (no es pre-registro: no cuenta pruebas ni se corre). Pedido de Nico 2026-12-12: «mayor cantidad de filtros
posibles en la mayor cantidad de estrategias posibles», incluidas las que no entraron al podio. Es búsqueda amplia: va como
campaña **fuera de la búsqueda ciega congelada** (`fuera_de_ciega: true`, motivo: pedido explícito de Nico) y con el control de
multiplicidad más duro del embudo.

## 1. Estrategias (universo, se congela en el pre-registro)
- A. Libro de evidencia (`vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json`): todas las candidatas PROBABLE y POSIBLE.
- B. Cartera débil (`cartera_debil_20261212`, CELDAS y PAPEL): IBS índices, IBS_U20_YM, etc.
- C. Casi-vivas: FACTORES con estado PISTA_VIVA o resultado SIN_POTENCIA (p. ej. RB-DE40, ruptura 3 h USDJPY, C2VZ_GLOBEX,
  dirección de R en NQ, Global_VolComp, MVC1, primas por familia).
- Requisito de entrada: serie de operaciones reproducible por script en DESC (fecha, hora de entrada, R neto con costos de
  `edgelab/costos.py`). La que no la tenga queda listada como «sin serie» y no entra.

## 2. Filtros (cada uno con su complemento; todos causales, conocidos al momento de entrar)
- F1. Catálogo de condiciones (`catalogo_condiciones_20261212`, 28: FOMC, CPI, NFP, opex, fin/inicio de mes, día de semana,
  régimen de vol, NR7, expansión, máximos/mínimos de 10, rachas, apertura NY…).
- F2. Horarios: hora de entrada por bloques de 1 h (sólo intradía) y sesiones Asia/Europa/NY.
- F3. Extraídos de estrategias de EdgeLab: IBS, tendencia (SMA 50/200), VIX nivel y pendiente de la curva VIX/VIX3M,
  compresión de vol (C2_VZ), ATR relativo, gap de apertura, overnight vs intradía.
- F4. Literatura/SSRN: pre-feriado, turn-of-month, deriva pre-FOMC, efecto lunes, ventana de cobertura de dealers (opex),
  carry/contango, momentum de 12 meses en el subyacente.
- Ninguno se ajusta: umbrales fijos de su fuente o percentil de la historia previa.

## 3. Medición y control de falsos positivos
- Sólo DESC (A5). REP una vez por par nominado; HOLDOUT y TERMINAL no se tocan.
- Mínimo de operaciones: la estrategia filtrada conserva ≥ 100 operaciones en DESC y opera ≥ 40 % de los meses; si no, la
  celda no se mide (regla de Nico: no probar con pocas operaciones).
- Métrica: R neto por operación y R neto por mes (un filtro que mejora por operación pero baja el R mensual no sirve).
- Nulo de cada celda: 300 filtros placebo con la misma cobertura (mismas fracciones de días, sorteados por bloques de mes).
- Nominación: BH q 0,10 sobre todas las celdas de la estrategia, y además el filtro tiene que mejorar en ≥ 2/3 de los años.
- Señal transversal: un filtro que ayuda en muchas estrategias distintas pesa más (contraste de signo sobre estrategias,
  agrupado por clase para no contar dos veces la misma exposición).
- Confirmación: REP con LORD++; potencia (K27) antes de cualquier apertura posterior.
- Número efectivo de pruebas ≈ estrategias × filtros × 2 lados (orden 50 × 120 × 2 ≈ 12.000), registrado en el contador global
  antes de correr.

## 4. Dónde corre
Kaggle (CPU) o esta PC, nunca la máquina del autopilot. Un kernel por clase de mercado, datos de los datasets DESC existentes.

## 5. Pasos
1. Script que arma el universo de estrategias con serie DESC (lista congelada + «sin serie»).
2. Script que arma la matriz de filtros por sesión (reusa `catalogo_condiciones.py` + F2–F4).
3. Pre-registro con las líneas obligatorias (Pregunta 1/2, Frecuencia, Diagnóstico, Lectura previa, K68) y registro global.
4. Corrida en DESC → BH + placebos → lista nominada → REP.

## Justificación económica
Muchas estrategias rinden poco porque operan en días o en horas donde su mecanismo no actúa; un filtro con mecanismo
(evento, régimen, flujo) puede concentrar la ventaja y bajar costos.

## Cómo podría refutarse
Si los filtros nominados no superan a sus placebos de igual cobertura, o si los que pasan DESC no mejoran en REP, el
filtrado no agrega nada y la mejora era selección.
