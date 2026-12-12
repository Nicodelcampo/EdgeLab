# Catálogo de condiciones baratas para la ronda 2 — plan (2026-12-12, escrito antes de correr)

Estado: PLAN — calibración descriptiva del PROCESO, no prueba. No mira retornos hacia adelante ni desenlaces, no evalúa ninguna regla y
no suma al contador global (mismo criterio que el banco de señales plantadas, PR 210, y el mapa de potencia, PR 211). Pedido de Nico
2026-12-12 («Aprovecha con lo que se pueda en paralelo») sobre el plan de reutilización de datos del 2026-12-11.
North Star sha256 (`preflight.north_star_sha256`): 16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345.

## Para qué
El mapa de potencia de la ronda 2 dice que la palanca es la frecuencia: 1 evento/mes da potencia ≈ 0,25, 4/mes ≈ 0,65 y 20/mes ≈ 0,99,
y que dentro de una clase los mercados aportan poca información independiente (N efectivo 1,1–2,0). El motor de hipótesis prioriza
≥ 4 eventos/mes y cruza pistas como filtros. Antes de gastar pruebas hace falta saber, para cada condición barata que se puede usar como
filtro o como evento, cuántas veces ocurre de verdad en desarrollo, cuántos episodios independientes tiene, cuánto se mueve junta entre
mercados y con qué otra condición es casi la misma.

## Qué se construye (`edgelab/research/catalogo_condiciones.py`)
28 condiciones por sesión, cada una con mecanismo, justificación económica y cómo se refutaría declarados en `CONDICIONES`, y con su
momento de decisión:
- calendario y eventos macro, comunes a los 14 mercados (FOMC, día previo al FOMC, IPC, NFP, cualquier dato de primer nivel, dato a
  las 08:30, vencimiento mensual y su semana, semana del vencimiento trimestral, fin e inicio de mes, lunes, viernes);
- régimen de volatilidad al cierre previo (ATR20/precio en percentil > 80 o < 20 de las 250 sesiones previas, ATR5/ATR20 > 1,3, NR7,
  rango de ayer > 2 ATR) y VIX común (percentil > 80 de 252 días, VIX9D > VIX);
- posición del precio al cierre previo (máximo o mínimo de 10 sesiones contiguas, racha de 3, a más de 1,5 ATR de la media de 10,
  cierre en el 10 % extremo del rango);
- apertura de Nueva York con datos hasta la vela de las 09:30 (hueco > 0,5 ATR contra el cierre de las 16:00, apertura fuera del rango
  de ayer, noche estrecha en percentil < 20 de 120).
Parámetros fijados por regla mecánica antes de mirar: ventanas de nivel de 10 sesiones (muchos meses de desarrollo vienen sueltos),
umbrales por percentil de la historia previa propia, contigüidad = huecos ≤ 5 días corridos.

## Qué se mide (corrida en Kaggle, `tools/kaggle_catalogo_condiciones_20261212.py`)
Por condición y mercado: sesiones definidas, días activos, tasa base, días y episodios (rachas) por mes, meses con al menos uno,
persistencia (autocorrelación de 1 día) y variación anual. Entre mercados: phi media general, dentro y entre clases, N efectivo general y
por clase, y episodios efectivos por mes de cada canasta (episodios × N efectivo / mercados). Entre condiciones: phi promedio sobre los
mercados y lista de pares con |phi| ≥ 0,4 (redundantes como filtro). Etiqueta por episodios efectivos/mes: `apto` ≥ 4,
`solo_canasta_amplia` 1–4, `raro` < 1.

## Qué no se hace
Nada fuera de DESC; nada desde la sesión 2026-10-01; REP sin tocar. El VIX se recorta a días DESC antes de cualquier cálculo. No se lee
ningún retorno posterior al momento de decisión ni se mide ningún resultado: el catálogo no puede decir qué condición «funciona». K68:
empalmes con el criterio conservador de `roll_nt8` y ajuste por suma a nivel sesión. Notebook privado sin internet en la cuenta dueña
del dataset.

## Cómo se usa
`CATALOGO_CONDICIONES.json` es un menú para la ronda 2: el generador elige condiciones `apto` como eventos o filtros, evita combinar
pares redundantes y usa la persistencia para no contar días de un mismo episodio como independientes. Cualquier prueba de ventaja con
estas condiciones es de la ronda 2 y va al contador global allí.

Aporte al referente: más hipótesis con potencia suficiente por el mismo presupuesto de pruebas, sin gastar datos de validación.
