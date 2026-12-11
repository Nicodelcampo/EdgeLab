# Flujo semanal y mensual del forward (2026-11-30)

Estado: VIGENTE — procedimiento operativo. Es el paso 1 de `docs/research/revision_motor_20261130/REVISION.md`: la palanca de N independiente
más barata.

## Por qué
Todo lo que está en PROBABLE o POSIBLE (`docs/cartera/EDGES_PROBABLES.md`) se confirma o se refuta con datos nuevos.
- Sin datos nuevos el forward no avanza. T+R, por ejemplo, necesita ≈ 13–33 meses.
- El terminal (desde la sesión del 2026-10-01) sólo vigila y da tamaño: se lee con los runners pre-registrados, nunca para elegir.

## Cada semana (máquina de Nico, ≈ 10 minutos)
1. **Datos sellados:**
   - futuros NT8: `python tools/nt8_sellado_diario.py diario --espejo C:\EdgeLab\sellado --fuente E:\DatosNT8\HOLDOUT_SELLADO`;
   - spot Dukascopy: JForex4 `HDAUTO_SPOT_NOV.java` y luego `python tools/sync_jforex_bin_sellado.py`;
   - ETF, FX y tasas diarios (desde 2026-12-11): `python tools/forward_diario_sellado.py diario --espejo C:\EdgeLab\sellado`. Agrega
     a `C:\EdgeLab\sellado\diario\` los días cerrados que faltan, sin reescribir ninguno; imprime sólo conteos. Va ANTES de subir;
   - subir: `kaggle datasets version -p C:\EdgeLab\sellado -m "semana AAAAMMDD"` (la versión lleva ticks y diarios juntos).
2. **Runners pre-registrados** (los que ya existen, sin cambios):
   - `python tools/regimen_forward.py <AAAAMMDD>`: T, R, Z-banda, SOM, Franklin y la canasta T+R, con e-proceso;
   - `python tools/seguimiento_forward.py <AAAAMMDD>`;
   - `python tools/forward_eproceso.py correr <AAAAMMDD>`: motor V3-C, Tesoros fin de mes y las cinco familias de la fábrica de primas,
     con e-proceso sobre el diario sellado (`docs/research/forward_eproceso_20261211/`). Se niega hasta que su pre-registro esté firmado
     y contado; una sola vez antes: `python tools/forward_eproceso.py calibrar` y commit de `CALIBRACION.json`.
3. **Ver qué quedó atrasado:** `python tools/forward_mensual.py estado`.
4. **Commit** de las salidas de forward. Si una serie cruza su corte (e ≥ 20, futilidad o caída), se agrega al libro de evidencia como
   muestra `forward` y se corre: `python tools/vias_rentabilidad.py --write && python tools/edges_probables.py --write`.

## Cada mes (primer día hábil)
1. `python tools/forward_mensual.py foto`: congela la cartera del motor V3-T, los niveles y tamaños de los edges y las reglas nuevas.
   - Ejemplo de regla nueva: Tesoros a fin de mes.
   - La foto no se reescribe: el forward de ese mes se mide contra ella.
2. **Motor V3-C:** la cartera vigente es la del año (2026: `docs/research/motor_v3c_20261208/RESULTADO.json`; 2027: `CARTERA_2027.json`).
   Su forward se mide en exceso de caja con las posiciones del mes. La foto elige la cartera del año del mes y falla si falta.
3. **El 1 de enero de 2027 (antes de la foto de enero):** ver `docs/forward/REGENERACION_MOTOR_20270101.md`. En corto:
   `python tools/motor_v3c_regenerar_20270101.py`, después `python tools/forward_mensual.py foto --mes 202701` y commit de los dos.

## Qué no se hace
- No se cambia una regla ni un tamaño por lo que dio el forward en una semana. Los cambios los decide el e-proceso o el libro de evidencia.
- No se lee el TERMINAL fuera de los runners pre-registrados.
