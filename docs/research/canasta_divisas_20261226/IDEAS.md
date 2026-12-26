# Canasta de divisas: qué se mide (escrito antes de correrla)

Dos patas ya definidas, sin tocar nada: **YEN_PAGO** (`docs/research/yen_mejorar_20261226/FICHA.json`) y **Asia atrapada** con 0,3 ATR en 6E, 6B, 6J, AUDUSD y USDCHF (`docs/research/momentum_con_motivo_20261226/divisas.py`).
Sólo DESC. 1 R = el stop de cada una, 0,5 ATR. No se pisan: el yen sale a las 02:00 y Asia entra después de las 03:00.

- **Principal:** toda operación arriesga 1 R.
- **Una por día:** sólo el primer cruce de Asia de cada día, porque las cinco son la misma apuesta sobre el dólar.
- **Sólo futuros medidos:** 6E, 6B y 6J, lo operable en props de futuros.

Suma si la canasta mejora el Sharpe del yen solo y la mejora aguanta en remuestreo y desde 2020. La cobertura de fin de mes no entra: se gastó en 2014 (`F-FIX-FIN-DE-MES-FX-GASTADO`).
Las dos patas ya se conocían como positivas en DESC: esto mide si se complementan, no si son reales.
