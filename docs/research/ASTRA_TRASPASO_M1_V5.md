# Traspaso a Astra: mercados sintéticos V4–V5 y buscador (2026-12-18)

Estado: VIVO. Lo escribió Claude mientras Astra no tenía créditos. Rama `codex/trz-motor` en este worktree; no está integrada a `foundation`.

Pedido de Nico:
1. **auditar** todo lo que sigue, sin dar nada por bueno;
2. **continuar** desde «Siguiente».

Nada de esto tocó REP, HOLDOUT ni TERMINAL. Lo único real es DESC ya leído: el control IBS y los resúmenes de las compuertas.

## Qué se hizo, en orden (cada resultado tiene un plan commiteado antes de correr)

| Paso | Doc | Commit | Resultado en una línea |
|---|---|---|---|
| V4: motores A y B con escalas causales noche/día | `M1_V4_DIAGNOSTICO.md` | 95dfc6440 | No pasan el AUC por año: 2022 queda en 0,78–0,81. El criterio por año choca con generadores causales, porque el régimen de colas cambia de año a año. |
| Signo por sesión | adenda del mismo doc | 8229894f8 | No arregla las colas. |
| Banco DR (aleatorización de dominio) + compuerta por sondas | `M1_V5_BANCO_DR.md` | c8096581e | Cambio de criterio: compatibilidad en vez de fidelidad. El real cae en la banda en 81 % de los resúmenes y 92 % de las sondas. |
| Línea base de recuperación | `M1_V5_RECUPERACION_BASE.md` | 7c610ce31 | El buscador actual recupera 7/100 ventajas fuertes, con 0/100 falsos. |
| Comparación 1 (buscadores) | `M1_V5_DETECTORES_*` | d276cbadf → 0728f7ea4 | `completo` (todo DESC más signo en cada mitad) recupera 60/300 contra 9/300 de `base`. |
| Comparación 2 (3 mecanismos, ES+NQ, 300 nulos) | `M1_V5_DETECTORES2_*` | 35d56f756 → 7cf5ce52d | `agrupado` 119/600, `completo_es` 95, `base_es` 21. |
| Comparación 3 (ventaja en uno o en los dos índices) | `M1_V5_DETECTORES3_*` | f10bc29fd → 3886f11c6 | **Corrige la 2**: agrupar diluye las ventajas de un solo índice. Se elige `completo_ambos`: 222/900 contra 31, con 6/300 falsos. |
| Control real con IBS | `M1_V5_CONTROL_IBS_*` | af16e5438 → b274942d6 | `completo_ambos` confirma IBS en NQ; `base` lo elige y no replica. |
| Comparación 4 (horario desalineado) | `M1_V5_DESALINEADO_PLAN.md` | bba8d4cc9 | Ver su resultado si ya está; si no, se corre con el comando de abajo. |

Código:
- nuevo: `edgelab/discovery/regimen_v4.py`, `banco_dr.py`, `recuperacion_dr.py`, `recuperacion_dr2.py` y `control_ibs.py`;
- cambiado: `forma_m1.py` (opción `signo_por`, `PASOS` por tick y huellas de YM, RTY y EMD).

Tests: `tests/research/test_regimen_v4.py`, `test_banco_dr.py`, `test_recuperacion_dr.py` y `test_control_ibs.py`.

Los JSON de salida están en `runs/kreg4local/`, ignorado por git; se regeneran con los comandos de cada doc.

## Qué auditar (sospechas concretas, de mayor a menor)

1. **Circularidad plantar ↔ plantillas.**
   - Hasta la comparación 3, las ventajas se plantaron con el horario de alguna plantilla, y eso sube la recuperación de todos los buscadores.
   - La comparación 4 mide cuánto cae al desalinear. Revisar `recuperacion_dr2.desalinear` y si ±60 min y ×0,5–2 son razonables.
2. **La consistencia entre mitades es débil.**
   - `recuperacion_dr._completo` sólo exige suma > 0 en cada mitad. Con IBS-NQ pasó con +0,9 R en la segunda mitad.
   - Ver si conviene exigir más (por ejemplo, t > 1 en cada mitad) y cuánto cuesta en recuperación y en falsos.
3. **Nulo familiar de signos** (`banco_m1.elegir`, `scan.max_null`):
   - sortea el signo por sesión con 399 sorteos y p ≤ 0,05;
   - verificar validez con autocorrelación entre sesiones y con operaciones que duran varias sesiones (IBS);
   - en los nulos sintéticos dio entre 0,7 % y 2,3 %, bajo el nominal.
4. **McNemar** exacto unilateral con corrección 0,05/2: comprobar la cuenta de ganadas y perdidas en el JSON (`filas[*][detector]["recupera"]`).
5. **Banco DR:**
   - un tercio de los mundos son calmos;
   - quedan fuera de la banda las colas de ES en 2022 (demasiado calmo) y en 2024 (agosto), el peso de la noche y la proporción de cuerpos nulos;
   - `banco_dr.validos` descarta los primeros 20 días de cada bloque, que usan una escala de relleno.
6. **Causalidad de `regimen_v4.escalas` y `perfiles_moviles`**: tienen tests, pero conviene una mirada independiente.
7. **Cambio en `forma_m1.leer`**: el tick ahora es por instrumento (`PASOS`); confirmar que YM cotiza en enteros y es múltiplo de 0,25.
   - Agregar YM, RTY y EMD a `HUELLAS` rompió por un rato el banco, que recorría `HUELLAS` como lista de activos.
   - Se corrigió con `PANEL = ("ES", "NQ")` en ff61d9975.
   - Las comparaciones 1 a 3 se corrieron antes del cambio. Revisar que no quede otro lugar que use `HUELLAS` como panel.
8. **Cambio de recomendación entre las comparaciones 2 y 3**:
   - el plan de la 3 se commiteó antes de correr (f10bc29fd);
   - verificar que la regla de desempate no se acomodó al resultado.

Archivos modificados sin commitear en este worktree que **no son de Claude** (trabajo previo de Astra, sin tocar):
- `PENDIENTES_ASTRA_20261218.md`;
- `cli_workflow.py`, `calibrate.py` y `generador_viable.py`;
- `test_motor_fuentes.py` y `cartera_lucid.py`;
- `density_field_golden.json`.

## Reproducir

```
set PYTHONPATH=. & set PYTHONUTF8=1
python -m pytest -q tests/research/test_regimen_v4.py tests/research/test_banco_dr.py tests/research/test_recuperacion_dr.py tests/research/test_control_ibs.py
python -m edgelab.discovery.recuperacion_dr2 E:/EdgeLab-fabrica/data/m1nt8 runs/kreg4local/recuperacion_dr3.json 300 100 20261220 un_indice
python -m edgelab.discovery.recuperacion_dr2 E:/EdgeLab-fabrica/data/m1nt8 runs/kreg4local/recuperacion_dr4.json 0 300 20261222 desalineado
python -m edgelab.discovery.control_ibs E:/EdgeLab-fabrica/data/m1nt8 runs/kreg4local/control_ibs.json 20261221
```

La salida no se sobreescribe (abre con `"x"`). Corre con 2 procesos: la PC tiene 16 GB, así que no subirlos.

## Siguiente

1. **Decisión de Nico, no del agente:** llevar `completo_ambos` al buscador real del embudo. Esto cambia cómo se nominan los candidatos; la réplica sigue en REP.
2. Si la comparación 4 sale optimista, ampliar la grilla de horarios de las plantillas y repetir. Si sale robusta, buscar mecanismos que ninguna plantilla describe (la lista de 8 puntos de `PENDIENTES_ASTRA_20261218.md`).
3. Londres a intensidad media casi no se recupera con ningún buscador: ver si es un problema de potencia (pocas operaciones) o de forma.
4. Medir el costo de una familia más grande con más índices (YM, RTY): con ventaja sólo en ES, `completo_es` recupera 101 y `completo_ambos` 68.
5. Fortalecer la consistencia entre mitades (punto 2 de la auditoría) y volver a medir recuperación y falsos.
