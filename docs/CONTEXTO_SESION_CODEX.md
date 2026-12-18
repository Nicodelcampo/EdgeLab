# Contexto para una sesión local de Codex en EdgeLab

Estado: VIGENTE (2026-12-17). Leer entero antes de tocar nada.

## 1. Qué es esto y quién decide

- EdgeLab busca **edges netos de costos, válidos fuera de muestra y ejecutables** en cuentas reales. El dueño es Nico, y decide todo lo que toca dinero real.
- **Prioridad actual: cuentas prop** (Lucid, FTMO y similares). Se buscan edges intradía que cierren antes de las 16:40 NY, con al menos 4 operaciones por mes y 100 en la réplica.
- **Reparto del trabajo:** EdgeLab hace lo mecánico (CLI y SDK); el agente aporta hipótesis, criterio y lectura. Si algo se repite a mano, se extiende el CLI en lugar de escribir otro script suelto.
- **Estilo de respuesta:** en español, simple y concreto. El detalle va al repo, no al chat.

## 2. Dónde trabajar

- **Worktree:** `E:\EdgeLab-rev1206`. La rama viva es `foundation/f0b-compatibility-probe`.
  - `E:\EdgeLab` sigue la misma rama y se actualiza con `git pull --ff-only`.
- **Python:** `E:\EdgeLab\.venv\Scripts\python`, con `PYTHONUTF8=1` y `PYTHONIOENCODING=utf-8`.
- **Antes de cada push**, porque otros agentes (Claude, Gemini) empujan en paralelo:
  1. `git fetch`
  2. `git pull --no-rebase origin foundation/f0b-compatibility-probe`
- **Antes de cualquier commit:** verificar con `git show --stat` que no entren archivos de `data/`. Hay muchos sin trackear: no usar `git add -A`.
- **Recursos de la PC:** 16 GB de RAM. Leer los parquets por row group, nunca enteros, y correr como máximo 2 procesos pesados a la vez.

## 3. Primeros comandos de la sesión

```powershell
python -m edgelab inicio
```
```powershell
python -m edgelab buscar "<idea>"
```
```powershell
python -m edgelab --help
```

- `inicio` muestra campañas abiertas, PR sin integrar y pistas vivas.
- `buscar` encuentra antecedentes y código que ya hace lo que se busca. Correrlo **antes** de proponer o programar nada.
- **Lecturas mínimas:** `CLAUDE.md` (reglas duras, valen igual para Codex), `docs/ESTADO_VIVO.md`, `docs/SDK_QUICKSTART.md`, `docs/research/LEER_ANTES_DE_CADA_CORRIDA.md`, `docs/cartera/EDGES_PROBABLES.md`.

## 4. Flujo obligatorio de una campaña (no saltear pasos)

1. **Antecedentes y frecuencia.** Correr `buscar`. Si la idea es intradía, correr también `movimiento <SYM> --ventana HH:MM-HH:MM`, que mide movimiento contra costo sin mirar ganancias.
2. **Crear la campaña:** `nueva-campana <id> --familia <FAM> --idea "..."`.
3. **Escribir la herramienta** en `tools/<id>.py`. Sólo arma las operaciones; mide, decide y guarda `edgelab.sdk.regla_fija.correr`. Ejemplos: `tools/ibs_dia_siguiente_rth_20261217.py` y `tools/ibs_lente_direccional_20261217.py`.
4. **Contar operaciones sin mirar resultados.**
5. **Escribir `docs/research/<id>/PREREGISTRO.md`.** Tiene que traer estas líneas:
   - `Potencia previa:`
   - `Encaje: cuenta=...; ops_mes=...; ops_rep=...; bruto_sd=...`
   - `Frecuencia:`, `Pregunta 1:` (neto con BH) y `Pregunta 2:` (placebo)
   - `K68:` y `Diagnóstico de mecanismo:`
   - la regla de decisión fijada **antes** de correr
6. **Bloquear:** `bloquear <id> --familia <FAM> --n-pruebas <k>`. Esto commitea el pre-registro y lo suma a `docs/research/TRIAL_REGISTRY_GLOBAL.jsonl`.
7. **Pasar la puerta:** `puerta <id>`.
8. **Commitear y pushear** la herramienta y el registro **antes de correr**.
9. **Correr la herramienta.**
10. **Cerrar:**
    1. `cerrar <id>` genera la plantilla de `LECTURA.json`.
    2. Completarla citando los números como `{{DESC/<regla>/<campo>}}`, sin escribir decimales a mano.
    3. `cerrar <id> --commit` corre los tests, arma `RESULTADO.md`, el factor y los índices, y commitea.

**Otros comandos útiles:**
- `potencia --t <t> --meses <m> --desde AAAA-MM`: si la potencia es baja, no se gasta la lectura de REP.
- `cuenta <serie.csv> --col <neto> --minimo <min> --plan <PLAN>`: simulación de cuentas prop.
- `auditar <archivo>`.

## 5. Reglas duras

- **Holdout:**
  - La frontera sellada es **2026-10-01**: TERMINAL está prohibido.
  - Partición A5 intercalada: 7 meses DESC, 2 REP y 3 HOLDOUT. Sólo se diseña en DESC; REP se lee una vez y sólo para lo nominado; HOLDOUT se abre una sola vez por familia (`registrar_apertura_a6`).
- **Datos sellados que no se leen nunca:**
  - `C:/EdgeLab/sellado`, `E:/dukascopy_HOLDOUT_SELLADO`, `E:\DatosNT8\*HOLDOUT_SELLADO*`, `E:\datos_HOLDOUT_SELLADO`
  - `E:\DatosNT8\holdout_kaggle_staging`
  - `docs/research/cripto_combo_holdout_a5_20261205/SERIES_HOLDOUT_A5.csv.gz`
  - De los datasets sellados de Kaggle, sólo nombres y tamaños.
- **Costos:** sólo de `edgelab/costos.py` (`config/costos/costos_canonicos.json`).
- **Reutilizar, no reescribir:** usar `edgelab.sdk` (datos, indicadores, stats, `bh_fdr`, `bootstrap_p_mensual`, regla_fija) y `edgelab.research.movimiento_costo` (aperturas, `costo_pb`, `sesiones_y_velas_nt8`).
  - `tests/test_existente.py` falla si copiás una función que ya existe, aunque cambie el nombre.
- **Código:**
  - No importar `scipy`, `matplotlib` ni `requests` en `edgelab/` o `tools/`; los gráficos van en `viz/`.
  - No usar defaults ligados a constantes en MAYÚSCULAS.
  - No nombrar funciones `simular*` ni `_sim*` sin calibración.
  - Un módulo nuevo en `edgelab/` se registra en `config/modules.json`, con tests; se verifica con `tools/check_modules.py`.
  - Un doc nuevo lleva una línea `Estado:`.
- **No tocar:**
  - `nt8_tools/EdgeLabTickHistory.cs` y `EdgeLabTickLogger.cs`.
  - La visibilidad del repo (es público).
  - Planes o facturación de AlgoTradingHub. Tampoco hacer deploys en vivo.
  - El autopilot del Debian.
- **No descargar datos** (Dukascopy u otros): las descargas las hace Nico. Los datos con licencia de SQX no salen de la PC.
- **Credenciales:** no imprimir tokens ni credenciales, y no dar consejos de inversión.
- **Muestras chicas:** no hacer pruebas con pocas operaciones. Si no llega a 4 por mes, no se corre: se informa la frecuencia y se descarta.
- **Commits:** terminan con el trailer de autoría que corresponda a Codex. `cerrar --commit` no lo agrega, así que se hace `--amend`.

## 6. Cartera y estado (2026-12-17)

- **Núcleo confirmado (swing, no prop):** `IBS_US2` (YM + RTY), `TEMPORADA_INTL4` (DAX/CAC/JPN/AUS) y `CRIPTO_COMBO`. La boleta sale de `tools/boleta_diaria_nucleo3p.py`.
- **Cartera prop:** las 8 estrategias NT8 de `tools/cartera_lucid.py` (T, R, Z, V, RQ5 NQ/ES, ES5N, Franklin).
  - Simulada en LucidFlex 150K: chance de cobrar más que la evaluación ≈ 0,27 con la ventaja reducida a la mitad.
  - Las cuentas de 25K y 50K no entran.
- **Lo medido hoy:**

| Campaña | Resultado |
|---|---|
| `ibs_dia_siguiente_rth_20261217` | **PISTA_VIVA**. Tras un IBS < 0,10, comprar la sesión regular siguiente (09:30 → 15:55) en ES/NQ/YM/RTY con micros. DESC +0,125 R neto (5,8 por mes, placebo 0,0025); REP +0,13 sin potencia. La noche previa da ≈ 0. HOLDOUT contaminado: se confirma por forward. |
| `ibs_lente_direccional_20261217` | **Módulo nuevo `edgelab/research/lente_direccional.py`**: 22 entradas técnicas en la dirección de una señal, comparadas día a día contra la entrada base. Ninguna le gana a la base en REP. Las de tendencia (ruptura, Donchian, cruce de medias) **destruyen** una señal de reversión. |
| `ibs_multiplicador_prop_20261217` | **NO_REPETIR**. El IBS bajo no multiplica a la cartera prop. |
| `ibs_cuenta_lucid_20261217` | La pata IBS en LucidFlex 150K suma dinero esperado pero casi no cambia la chance de cobrar. |
| Lote de ideas de Gemini (ID01–ID62) | 0 confirmadas. Varias descartadas por frecuencia. Ver `docs/research/frentes_props_20261217/AVANCE_IDEAS_GEMINI.md`. |

- **Línea de trabajo que pidió Nico:** usar lo técnico como *lente* de señales direccionales que ya funcionan, es decir, como generador de la entrada en el lado de la señal y como multiplicador o filtro de otras lógicas en la misma dirección.

## 7. Pendientes concretos

1. **Extender `lente_direccional`** para señales que se conocen recién a un minuto dado (entrar sólo después de ese minuto, con la base en ese minuto). Después aplicarlo a señales de impulso diarias: Franklin (10:00) y SOM (09:35) en NQ.
2. **Costo real de la entrada pasiva** (límite con penetración de 1 tick) a partir de los ticks de NT8.
3. **Metaanálisis:** señal externa contra señal del propio precio. Ver `docs/research/frentes_props_20261217/QUE_MAS_PROBAR_20261217.md`.
4. **Campañas abiertas que `inicio` marca:** `orb_v2_multiclase_20261201` y `fabrica_sqx_20261130`, para correr o descartar.

## 8. Errores frecuentes

- **`rolling(n).std()` con NaN dispersos** devuelve casi todo NaN: usar `min_periods`.
- **Umbrales causales:** `rolling(...).quantile(p).shift(1)`. Nada que mire el futuro, tampoco en el grupo de comparación.
- **Un nulo puede venir del estimador:** si Nico ve algo en el gráfico que no medimos, revisar la definición antes de matar la idea.
- **Ranking no es edge:** mirar la consistencia entre épocas, no sólo el P&L.
- **La unidad de una permutación** es la sesión de cada mercado, no el día compartido entre mercados.
