# El redondeo hacía que un stop tocado justo en el tick no contara (2026-12-25)

Estado: CORREGIDO en `edgelab/sdk/fichas.py` y `edgelab/sdk/disparadores.py`.

**Qué pasaba:** el stop se compara con el mínimo de la vela. Si el stop calculado cae exactamente en un precio que se operó, la resta deja un error de 0,0000000000000002 y a veces el motor no lo veía tocado. Lo mismo, al revés, con el objetivo y el límite.

**Cuánto afecta:** en las 22 estrategias del catálogo, 2 operaciones, las dos de control (SI 2022-03-02 y 6E 2008-10-21). Ningún número publicado cambia.

**Cómo se encontró:** `piezas.verificar` rehace cada operación desde las velas sin usar el motor. **Cómo se evita:** margen de 1e-9 R y la prueba `test_tocar_el_stop_justo_cuenta_aunque_el_redondeo_no_quiera`.
