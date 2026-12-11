# Forward y motor en Kaggle, sin la PC (2026-12-11)

Estado: VIGENTE — procedimiento operativo. Nico pidió (2026-12-11) no tener que correr nada en su PC. Reemplaza, para el forward con
e-proceso y el motor V3-C, los pasos en la PC de `FLUJO_SEMANAL.md` y `REGENERACION_MOTOR_20270101.md`. Los ticks de NT8 y Dukascopy
siguen saliendo de la PC (NinjaTrader y JForex corren ahí).

## Una sola vez (Nico)
1. **Subir el caché de desarrollo:** `python tools/subir_desarrollo_kaggle.py` en la PC (o `--solo-armar` y arrastrar la carpeta
   `C:\EdgeLab\desarrollo_forward` en la web de Kaggle como dataset privado `edgelab-desarrollo-forward`). Sólo datos < 2026-10-01: el
   script recorta lo posterior y escribe `MANIFIESTO.json` con filas, fechas y sha256.
2. **Notebook semanal propio** (privado, Python, tipo script, con internet), por ejemplo `edgelab forward semanal`:
   - adjuntar sólo el dataset `edgelab-desarrollo-forward`;
   - Add-ons → Secrets: `KAGGLE_USERNAME` y `KAGGLE_KEY` (una credencial de API de Kaggle nueva, sólo para este notebook);
   - código:
     ```
     !git clone -q --depth 50 -b claude/forward-eproceso-motor-20270101 https://github.com/Nicodelcampo/EdgeLab /kaggle/working/EdgeLab
     !cd /kaggle/working/EdgeLab && python tools/kaggle_forward_semanal.py
     ```
   Si el repo pasa a privado, el clon necesita un token de GitHub de sólo lectura como secreto (`GITHUB_TOKEN`) en la URL del clon.

## Lo hace Claude (sólo datos de desarrollo, por los puentes de Kaggle)
- **Calibración:** notebook con el dataset de desarrollo y `python tools/kaggle_forward_desarrollo.py calibrar`. Claude commitea
  `CALIBRACION.json`, anota su sha256 en el pre-registro y lo registra (`tools/registro_global.py preregistrado …`).
- **1 de enero de 2027:** el mismo notebook con `motor2027` (se niega antes de esa fecha); Claude commitea `CARTERA_2027.json` y corre
  `python tools/forward_mensual.py foto --mes 202701`.

## Cada semana (Nico, desde el navegador o el celular)
Abrir el notebook semanal y «Save version». Hace, en orden: baja la última versión del diario sellado (`edgelab-diario-sellado`, por la
API, no la adjunta), agrega los días cerrados sin reescribir ninguno, verifica que las filas viejas sigan idénticas, publica la versión
nueva del diario y corre el e-proceso. La salida `salida/FORWARD_<AAAAMMDD>.json` (sólo estados y e-valores) se commitea.
El diario sellado no lo lee ningún agente: los puentes bloquean «-sellado» y «terminal» a propósito.
