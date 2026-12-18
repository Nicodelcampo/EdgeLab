# Evaluador independiente de propuestas de fuentes V1 — plan previo

Estado: PREREGISTRADO (2026-12-18). El evaluador está listo para que Astra lo audite. No se corrió la evaluación principal: hasta ahora sólo hubo pruebas de ingeniería (tests y un piloto de 3 mundos para medir costo y número de eventos). No se usó ningún resultado neto para fijar nada de este plan.

Frecuencia: no aplica. Es una evaluación de método sobre mundos sintéticos; no se miden operaciones reales.

Lectura en dos preguntas: no aplica. No hay resultado económico. Las dos preguntas de este plan son de método:
1. ¿El detector recupera la fuente correcta (instrumento, exposición, sentido y régimen) sin recibir la respuesta?
2. ¿Con qué frecuencia confirma algo cuando no hay fuente, o cuando la fuente no está en el espacio propuesto?

## Insumos y su identidad

Los archivos se copiaron de `C:/Users/Usuario/.codex/worktrees/ipc-l2-repo-audit/EdgeLab/runs/motor/runs/puerta_fuentes` a `runs/puerta_fuentes_copia/`. Esa carpeta está ignorada por git y no se publica.

| Archivo | SHA256 | Verificación |
|---|---|---|
| `candidatos_v1.json` | `c134162dc7854ce10c25a38c8c03abda42bc25a3bb2a5852c8fd8d16d465ac64` | igual al `.sha256` y al valor del prompt |
| `CONTRATO_V1.md` | `3be4e8b6d6abbfce9dddc89710699834682f1320cb069e3b4c33eaecd5f12fc5` | igual a la firma dentro del JSON |
| `PROMPT_OPUS.md` | `f3d73dd313768278a2e6a78df3d9aaf0114ffe9b85c8377a10e2d3de16f83625` | copia de la indicación |

- El JSON tiene `estado` = SOLO_SINTETICO, `head` = 7a52be48c y el árbol de Astra sucio al generarlo (`dirty_start`/`dirty_end` = true).
- Las 9 dependencias firmadas en `firmas` coinciden byte a byte en este worktree y en el de Astra: `generador_viable.py`, `memoria_activa.py`, las plantillas, `no_repetir.json`, `FACTORES.jsonl`, `LINAJES.jsonl` y `proponer.py`.
- `cargar()` rechaza el manifiesto si cambia un byte (test incluido).
- No se modificó el generador, su cola ni los bancos activos.

## Mapa explícito de columnas

`evaluador_fuentes.mapa()` arma una fila por regla en el orden del JSON. Las 24 columnas van grupo por grupo, así que los instrumentos quedan intercalados: 0–3 son D0830 ES, 4–7 D0830 NQ, 8–11 HRV ES, y así. No es 0–11 ES y 12–23 NQ.

Cada fila guarda columna, id, grupo, instrumento, exposición (t0, t1, u, entrada, salida, stop), plantilla madre, régimen (base o compresión) y sentido (cont o rev). El mapa verifica que cada grupo sea exactamente base/compresión × cont/rev de una misma exposición. Cualquier otro filtro, condición o reloj se informa como `Incompatible`; no se improvisa una equivalencia.

## Separación de procesos

1. **Coordinador.** Conoce la verdad: arma el mundo, planta la fuente y guarda la etiqueta aparte. Calcula el régimen con la definición del contrato (ATR5 anterior < 0,75 ATR20 anterior) y código propio, no el del generador.
2. **Medición.** Corre las 24 reglas con `generador_viable.eventos_de` mediante `banco_m1.panel`, sobre los precios del mundo. No recibe la etiqueta.
3. **Detector.** Recibe sólo M (R neto por sesión y regla) y N (operaciones), con las columnas permutadas al azar. No recibe ids, nombres, grupos, intensidades ni semillas del generador; su semilla es fija del evaluador.
   - Busca entre todas las columnas con al menos 30 operaciones. Cada sentido es una columna, así que la búsqueda incluye los dos.
   - Estadístico: máximo z de una cola, con p de familia por nulo de signos de sesión.
   - Ordena las columnas por contenido antes del nulo, para que nada dependa del orden ni de los nombres.
   - Si hay empate, devuelve todas las columnas empatadas y no desempata.
4. **Adjudicación.** Vuelve a los ids originales fuera del detector y compara con el mapa de verdad fijado antes de medir.
   - El contraste de régimen usa sólo la estructura pública del manifiesto (qué columna es la base de cuál).

## Mapa de verdad (ex ante)

| Clase | Fuentes | Columna verdadera | Aproximación |
|---|---|---|---|
| nulo | sin fuente | — | — |
| propuesta | 24, una por columna: misma ventana, instrumento, sentido y régimen | exactamente una; si no es única, `Incompatible` | — |
| no_propuesta (en la gramática V1, fuera del manifiesto) | AEU ES rev y AEU NQ cont (descartadas por presupuesto en el registro); D0830 ES cont sólo los lunes | ninguna | base con la misma ventana, instrumento y sentido |
| fuera (no expresable en V1) | HRV ES cont en expansión (ATR5 > 1,25 ATR20); D0830 NQ cont si la sesión anterior subió; D0830 ES volatilidad sin dirección | ninguna | igual que arriba; la fuente sin dirección no tiene aproximación |

- **La aproximación nunca cuenta como acierto.** Se informa aparte, como «aproximación».
- **No se imputa dirección** a la fuente que no la define: su error de sentido queda «no aplica».
- **Operaciones de compresión = operaciones de la base.** Cada operación de compresión debe ser la misma operación de su base, y se verifica en cada contraste. En el piloto se cumplió en las 12 columnas de compresión.
- **Las dos definiciones de régimen coinciden en el 99,8 %.** El generador calcula el ATR por bloque DESC y el coordinador de forma continua. Coincidieron en 1.678 de 1.682 sesiones con eventos base del piloto; el test exige al menos 95 %.
- **Casos sin eventos.** Una columna con menos de 30 operaciones no es elegible. Si es la verdadera, el mundo cuenta como «propuesta, no activa» y queda en el denominador; nunca se trata como un cero económico.
- **Reglas equivalentes.** Si dos columnas dan exactamente el mismo z, es un empate. Un empate que incluye la verdad se informa como «empate», no como acierto.

## Qué se registra por mundo

- **Pasos:** fuente, clase, representable (propuesta o no_propuesta), propuesta, activa (la columna verdadera tiene al menos 30 operaciones), elegida (conjunto empatado con ids originales) y confirmada (p ≤ α).
- **Resultado:** correcta / correcta_sin_regimen / incorrecta / aproximación / empate / falso / abstención.
- **Errores por separado:** de instrumento, de exposición, de sentido (None si la fuente no tiene dirección) y de régimen.
- **Contraste de régimen:** z, p, régimen afirmado y p del contraste.
- **Recuperar el sentido y recuperar el régimen son preguntas distintas.** Se afirma compresión sólo si se elige una columna de compresión y su contraste con el complemento da p ≤ 0,05. En cualquier otro caso se afirma la base.
- **Diagnóstico, fuera del detector:** el z de las 24 columnas en orden del mapa, para comparar cada regla condicionada con su base sobre los mismos mundos (pareado).

**No medido** (el manifiesto no permite distinguirlo):
- Si el generador consideró y descartó las fuentes «fuera»: el registro sólo lista plantillas que vio.
- Ejecución real: el contrato no certifica fills.

## Diseño

- **Mundos:** los del banco DR (`banco_dr.mundo`, régimen amplio). Cada mundo de evaluación apila 8 réplicas nuevas de 958 sesiones. Los niveles 2, 4 y 8 réplicas son prefijos del mismo mundo, igual que en Frontera V2.
- **Calibración (semillas propias, antes de la corrida principal):** por exposición e instrumento (6 casos × 20 mundos), la intensidad que da una mediana de z = 3 en la columna verdadera base con 8 réplicas, medida por un oráculo que conoce la columna. Se miden intensidades, no rentabilidades de la búsqueda.
- **Intensidades:** 0,5×, 1× y 2× la calibrada.

| Clase | Fuentes | Mundos por fuente | Intensidades | Mundos |
|---|---|---|---|---|
| nulo | 1 | 300 | — | 300 |
| propuesta | 24 | 8 | 3 | 576 |
| no_propuesta | 3 | 20 | 1× | 60 |
| fuera | 3 | 20 | 1× | 60 |
| **Total** | | | | **996** (+120 de calibración) |

## Multiplicidad

- **Por mundo:**
  - Una prueba de familia sobre la búsqueda completa: el máximo entre hasta 24 columnas elegibles, en los dos sentidos. El nulo de signos controla el error de familia. α = 0,05 principal y 0,01 secundario; 999 sorteos, p mínimo 0,001.
  - Además, como mucho un contraste de régimen condicional (α = 0,05).
- **Sesgo de selección en el contraste.** Se contrasta sobre los mismos datos en que se eligió la columna, lo que sesga hacia confirmar compresión. Su tasa real se mide con los mundos cuya verdad es base: es la tasa de error de régimen.
- **Entre mundos:** no hay multiplicidad. Son réplicas de evaluación. Intervalos de Clopper-Pearson al 95 %.

## Potencia (antes de calibrar)

Operaciones esperadas por columna con 8 réplicas, del piloto sin señal:

| Exposición | Base ES | Base NQ | Compresión ES | Compresión NQ |
|---|---|---|---|---|
| D0830 | ≈ 280 | ≈ 280 | ≈ 55 | ≈ 50 |
| HRV | ≈ 300 | ≈ 220 | ≈ 18 | ≈ 12 |
| LNY | ≈ 520 | ≈ 600 | ≈ 70 | ≈ 45 |

- **HRV en compresión no llega a 30 operaciones ni con 8 réplicas.** Esas 2 columnas, ES y NQ en los dos sentidos (4 fuentes propuestas), quedarán como «propuesta, no activa» en todos los niveles. Se informa así, no como fallo del detector.
- **La compresión es rara en el banco.** Cae en el 7,5 % de los eventos base (126 de 1.682), así que con 1 réplica ninguna columna de compresión es elegible.
- **Umbral del máximo.** Con unas 16 a 20 columnas elegibles, correlacionadas por pares cont/rev, el z que exige el máximo al 5 % es de 2,7 a 2,9.
- **Potencia esperada.** Con la mediana del oráculo en 3, la potencia de elegir y confirmar la columna exacta debería rondar el 50–60 % a 1×, ser casi nula a 0,5× y casi total a 2×.
- **Precisión.** Con 192 mundos por intensidad, ±7 puntos. Con 300 nulos, la tasa de falsos al 5 % se estima con ±2,5 puntos.
- Son estimaciones previas: la calibración fija las intensidades y la tabla final da la potencia medida.

## Costo

- Piloto: 4 réplicas y 24 reglas tardaron 8–10 s por mundo en esta PC, así que 8 réplicas tardan unos 18 s.
- Corrida: 996 mundos × 18 s ≈ 5 h en un proceso, 2,5 h con 2 procesos locales, o unos 20 minutos en Kaggle (2 cuentas secundarias, 10 kernels).
- La calibración agrega unos 3 minutos en Kaggle.
- Memoria: menos de 2 GB por proceso.

## Discrepancias e incompatibilidades a informar a Astra

1. Ninguna incompatibilidad en el manifiesto: los hashes coinciden, el mapa queda completo y la equivalencia de régimen es del 99,8 %.
2. El banco sintético casi no produce compresión. HRV en compresión queda inactiva y D0830/LNY en compresión sólo son elegibles desde 4–8 réplicas. Es una limitación de representación del banco, no del manifiesto.
3. `eventos_de` sólo opera en bloques DESC de A5 (7 de cada 12 sesiones) y reinicia el ATR en cada bloque. Las primeras 20 sesiones de cada bloque no generan eventos.
4. El contraste de régimen sobre la misma muestra está sesgado. El plan lo mide en lugar de suponerlo.

## Código y reproducción

- `edgelab/discovery/evaluador_fuentes.py`: cargar, mapa, fuentes, plantar, medir, detectar, contraste y adjudicar.
- `tests/research/test_evaluador_fuentes.py`, 14 tests:
  - hash y alteración del manifiesto, y mapa intercalado;
  - filtro sin equivalencia;
  - recuperación con respuesta conocida;
  - invariancia al permutar columnas, también con empates y bajo nulo;
  - uniformidad aproximada del p nulo;
  - elegibilidad;
  - detector igual al reemplazar la verdad;
  - todas las clasificaciones;
  - contraste contra el complemento;
  - integración de la cadena completa en mundos del banco (se salta si faltan los datos locales).
- Pendiente tras la auditoría: la herramienta de lote (reusa el empaquetado de Frontera V2 en `tools/frontera/`) y la corrida.
