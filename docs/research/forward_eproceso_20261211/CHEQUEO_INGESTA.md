# Chequeo de la ingesta diaria (2026-12-11)

Corrida: notebook privado de Kaggle `edgelab-chequeo-ingesta-diaria` v1, con `tools/forward_diario_sellado.py` del commit c0988403,
Yahoo 2005-01-01 a 2025-12-31 (sólo desarrollo; ningún dato ≥ 2026-10-01). Se guardaron sólo agregados.

- 53 símbolos, sin errores de descarga ni NaN.
- ETF: el retorno total que arma el parser contra el `adjclose` de Yahoo da diferencia máxima ≤ 0,0034 (EWP) y p99 ≤ 4·10⁻⁵;
  a lo sumo 3 días por símbolo con diferencia > 10⁻³ (EWT). Los splits se resuelven (EEM 2, otros 1). Días con |r| > 25 %:
  EWZ 1 y USO 2 (movimientos reales de 2008 y 2020, y el reagrupamiento de USO).
- FX: retorno igual al `adjclose`. Pero Yahoo trae días con OHLC incoherente (máximo por debajo de la apertura o del cierre, o mínimo
  por encima): EURUSD 105, GBPUSD 77, JPYUSD 220, AUDUSD 114, CADUSD 92, CHFUSD 82, NZDUSD 261 en 21 años. En los ETF, 0.
- IRX y TNX: nivel, sin comparación.

## Decisión sobre el OHLC incoherente del FX

Se informa y no se corrige. El diario sellado es append-only y guarda lo que da la fuente; ninguna pata medida usa apertura, máximo o
mínimo (el motor V3-C corre con `has_ohlc=False` sobre el cierre, la pata de tesoros usa cierres, y las cinco familias de la fábrica
leen sólo `c`). Corregir cambiaría datos sin cambiar ninguna medición, y si una pata futura usara o/h/l, corregir sólo el forward la
haría distinta del desarrollo, que viene de la misma fuente sin limpiar. `forward_diario_sellado.ohlc_incoherente` cuenta esos días;
`estado` los muestra por símbolo y cada `FORWARD_<hasta>.json` los lista en `ohlc_incoherente_forward`. El test
`test_ohlc_incoherente_se_cuenta_y_no_cambia_ninguna_pata` fija que un OHLC roto no mueve ninguna pata.
