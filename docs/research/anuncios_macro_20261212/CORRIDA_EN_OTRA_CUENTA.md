# Cuarto lote en otra cuenta de Kaggle (ruta de respaldo, 2026-12-12)

Escrito antes de correr. No cambia la prueba: mismos datos, mismo script, mismo conteo en el registro global.

1. En la cuenta principal, `tools/kaggle_copia_desc_20261212.py` arma un cuaderno que copia como salida sólo las sesiones DESC de
   A5 (hasta 2026-09-30) de ES, RTY, ZN y ZB, con el mismo filtro del mapa de potencia y un `assert` por sesión. Ni una vela REP,
   HOLDOUT, TERMINAL ni posterior entra en la copia.
2. En la segunda cuenta, el script del lote 4 (`tools/kaggle_anuncios_macro_20261212.py`, md5 80347ae3abbb1f298070f60cf313fc93)
   corre sin cambios con esa salida como entrada.
3. Prueba sintética (2026-12-12): el lote 4 sobre la copia da el mismo bloque RES_INICIO…RES_FIN, byte por byte, que sobre la
   entrada original (md5 931491ef40dd784d39e2a0bfb478a684 en los dos).

Copiar datos de desarrollo entre las cuentas de Nico: autorizado por Nico según el coordinador del proyecto (tarea «Copiar datos
de desarrollo en Kaggle»). Si la cuenta principal tiene lugar antes, el lote 4 corre ahí directo y esta ruta no se usa.
