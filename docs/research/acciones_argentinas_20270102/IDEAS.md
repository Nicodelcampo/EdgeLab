# Acciones argentinas: comprar las más fuertes y rotar poco (ideas escritas antes de medir)

Estado: IDEAS (escritas y subidas antes de medir; el resultado está en `EXPLORACION.md`)

Fecha: 2027-01-02. Carril EXPLORAR, sólo DESC. Para capital propio; no entra en cuentas prop.

**Quién paga y por qué sigue.** El mercado local es chico, con poca cobertura y mucho operador minorista que vende rápido lo que ganó y aguanta lo que perdió: la noticia entra de a poco. Comisión y punta (1,2 a 1,5 % ida y vuelta) frenan a quien podría corregirlo. El cepo además encerró plata local en pocas acciones.

**Qué se tendría que ver si es verdad.** Las elegidas le ganan al promedio de las mismas 20 acciones, después de costos, también contra 5 acciones elegidas al azar con la misma rotación, y en por lo menos dos de los tres tramos.

**Antecedentes.** `buscar` no trae ninguna medición de acciones locales. Cercano: CRIPTO_COMBO compara monedas entre sí y aguantó afuera; las acciones de EE. UU. intradía no pagaron.

**Regla principal.** Último día de cada mes: las 20 acciones con más plata operada en los tres meses previos (con precio en 80 % de las ruedas). Se ordenan por lo que subieron en los seis meses anteriores al último. Se compran 5 al cierre de la primera rueda del mes; se vende sólo la que sale de las 10 primeras. Partes iguales.

**Variantes (5 más, seis en total):** 12 meses sin el último, 3 meses con el último, y las tres mirando sólo cada tres meses.

**Costo.** 1,4 % ida y vuelta; adverso 2,2 %. No hay instrumento de BYMA en `edgelab/costos.py`; se usa lo ya anotado en el repo.

**Qué la descarta.** Exceso neto de la principal con t menor que 2, o que 5 al azar lo igualen más de 5 % de las veces (contando las seis).

**Trampas del dato (vistas antes de medir, sin mirar rendimientos de la regla).** data912 trae sólo empresas que cotizan hoy: faltan Tenaris, Petrobras y otras retiradas. Precios sin ajustar por división (YPFD y MIRG 10 a 1 en 2026). El 2023-08-03 está mal en casi todas. Se limpian antes y se prueba también sin limpiar.
