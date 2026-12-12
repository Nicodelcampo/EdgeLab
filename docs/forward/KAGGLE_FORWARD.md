# Forward y motor en Kaggle, sin la PC (2026-12-11)

Estado: VIGENTE — procedimiento operativo. Nico pidió (2026-12-11) no tener que correr nada en su PC. Reemplaza, para el forward con
e-proceso y el motor V3-C, los pasos en la PC de `FLUJO_SEMANAL.md` y `REGENERACION_MOTOR_20270101.md`. Los ticks de NT8 y Dukascopy
siguen saliendo de la PC (NinjaTrader y JForex corren ahí).

## Una sola vez (Nico)
1. **Datos de desarrollo:** no hace falta subir nada desde la PC. Claude los armó en Kaggle con `tools/kaggle_armar_desarrollo.py`
   (notebook privado `edgelab-forward-desarrollo`, con internet y con `edgelab-nt8-m1-futuros` adjunto). La **versión 3** (2026-12-11,
   commit `7ea02551`) es la congelada: de ella sale `CALIBRACION.json`, y su salida trae también el caché del pozo V3-C reconstruido
   (`metasimu_cache`: catálogo, universo y barras), que reprodujo la cartera 2026 oficial pieza por pieza (`POZO_V3C_KAGGLE.json`). Con
   eso la paridad del motor y la regeneración del 1 de enero corren en Kaggle; el caché completo de la PC ya no hace falta.
   No volver a correr ese notebook: Yahoo reajusta precios viejos con cada dividendo, y una versión nueva no sería la calibrada.
2. **Notebook semanal propio** (privado, Python, tipo script, con internet), por ejemplo `edgelab forward semanal`:
   - adjuntar sólo la salida del notebook `edgelab-forward-desarrollo`, **versión 3** (Add data → Notebook output; si Kaggle ofrece
     actualizarla a una versión más nueva, no aceptarlo);
   - Add-ons → Secrets: `KAGGLE_USERNAME` y `KAGGLE_KEY` (una credencial de API de Kaggle nueva, sólo para este notebook);
   - código:
     ```
     !git clone -q --depth 50 -b claude/forward-eproceso-motor-20270101 https://github.com/Nicodelcampo/EdgeLab /kaggle/working/EdgeLab
     !cd /kaggle/working/EdgeLab && python tools/kaggle_forward_semanal.py
     ```
   Si el repo pasa a privado, el clon necesita un token de GitHub de sólo lectura como secreto (`GITHUB_TOKEN`) en la URL del clon.

## Lo hace Claude (sólo datos de desarrollo, por los puentes de Kaggle)
- **Calibración:** hecha el 2026-12-11 (v3 de `edgelab-forward-desarrollo`, `CALIBRACION.json` sha256 `cfefff1e…5426`), commiteada
  y con los dos pre-registros contados (`FORWARD_EPROCESO`, 7, y `FORWARD_REVERSION_INDICES`, 1).
- **1 de enero de 2027:** un notebook privado nuevo (por ejemplo `edgelab-motor-2027`) con la salida v3 de `edgelab-forward-desarrollo`
  adjunta y `python tools/kaggle_forward_desarrollo.py motor2027` (se niega antes de esa fecha y si el caché pasa del 2026-09-30); Claude
  commitea `CARTERA_2027.json` y corre `python tools/forward_mensual.py foto --mes 202701`.

## Cada semana (Nico, desde el navegador o el celular)
Abrir el notebook semanal y «Save version». Hace, en orden: baja la última versión del diario sellado (`edgelab-diario-sellado`, por la
API, no la adjunta), agrega los días cerrados sin reescribir ninguno, verifica que las filas viejas sigan idénticas, publica la versión
nueva del diario y corre el e-proceso. La salida `salida/FORWARD_<AAAAMMDD>.json` (sólo estados y e-valores) se commitea.
El diario sellado no lo lee ningún agente: los puentes bloquean «-sellado» y «terminal» a propósito.
