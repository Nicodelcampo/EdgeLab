# Petróleo y oro con motivo propio: ocho ideas (2026-12-29)

Estado: PLAN, escrito y subido antes de calcular nada. Sólo DESC.

**Por qué así.** Sólo con precio y horario ya se probó casi todo en estos mercados y no paga. Lo nuevo acá es información que ellos miran y nunca usamos: la cifra real de inventarios de la EIA (`EIA_SEMANAL.csv`), la volatilidad implícita del petróleo (`OVX.csv`, CBOE) y la curva entre vencimientos, que sale del salto de cada cambio de contrato. Una versión de cada idea y un control que tiene que dar menos si el motivo es cierto.

Todas: entrada un minuto después de conocerse la señal, stop de 1 rango medio (20 sesiones), costo por hora de `edgelab/costos.py`. Energía sale 14:28 (antes de la liquidación de 14:30); oro, 13:28.

| # | Idea | Quién está obligado | Regla | Mercados | Control |
|---|---|---|---|---|---|
| 1 | DATO_CONFIRMA | Refinerías y coberturas que reacomodan cuando el dato cambia de verdad el balance | Informe de inventarios con sorpresa mayor que 1 desvío y golpe de 10:30–10:35 para el lado que manda el dato → **seguir** desde 10:36 | CL NG | golpe para ese lado con sorpresa menor que 0,5 |
| 2 | DATO_DESMENTIDO | Los que compraron la noticia y quedaron atrapados | Misma sorpresa, pero a las 10:45 el precio va contra el dato → **seguir al precio** desde 10:46 | CL NG | precio en ese mismo movimiento con sorpresa menor que 0,5 |
| 3 | ESCASEZ | Con pocos inventarios el refinador tiene que comprar la baja; con muchos, el que almacena vende la suba | Ayer cayó más de 0,5 ATR y los inventarios están bajo el promedio de 5 años de esa semana → comprar 09:01. Ayer subió más de 0,5 y están arriba → vender | CL NG | la misma caída o suba con el inventario al revés |
| 4 | CURVA | Con el vencimiento cercano más caro falta petróleo ya: el que está corto paga por esperar | Igual que la 3, pero el estado lo da el último cambio de contrato: siguiente más barato = falta; más caro = sobra | CL | la misma caída o suba con la curva al revés |
| 5 | SUSTO_DE_OFERTA | Compradores de protección que pagan de más por un corte de suministro que casi nunca llega | Ayer CL subió más de 0,75 ATR y OVX también subió → **vender** 09:01 | CL | misma suba con OVX en baja |
| 6 | SUSTO_EN_ORO | Lo mismo en oro, con refugio | Ayer GC subió más de 0,75 ATR y GVZ también subió → **vender** 08:21 | GC | misma suba con GVZ en baja |
| 7 | ORO_SIN_MOTIVO | Un comprador que no mira el precio (bancos centrales, físico) sigue comprando aunque el dólar y las tasas digan lo contrario | A las 10:00 GC va más de 0,3 ATR arriba desde ayer 16:00 con 6E y ZN en baja → **comprar** 10:01; al revés, vender | GC | mismo movimiento de GC con 6E y ZN a favor |
| 8 | DEMANDA | Si petróleo, cobre y bolsa caen juntos es demanda, que tarda en acomodarse; si cae solo es ruido de oferta | A las 10:00 CL va más de 0,5 ATR desde ayer 14:30 y ES y HG van para el mismo lado más de 0,25 → **seguir** 10:01 | CL | mismo movimiento con ES y HG al revés o quietos |

**Definiciones.** Sorpresa = cambio semanal menos el promedio de ese cambio en la misma semana de los 5 años previos, dividido por el desvío de las 52 sorpresas anteriores. Petróleo suma crudo, nafta y destilados; gas usa el almacenamiento de los 48 estados. No es la sorpresa contra el consenso de analistas, que no es gratis: es una aproximación. El informe se ubica como en `energia_inventarios_20261226` (vela de 10:30 con más de 2 veces el rango y 3 veces el volumen de las previas; miércoles petróleo, jueves gas). El nivel de inventarios se usa desde la sesión siguiente al informe.

## Qué tiene que pasar (fijado ahora)
1. Bruto mayor que el costo y neto con t de 2 o más (error por día);
2. t bruto mayor que el 95 % del mejor de las ocho cuando cada día se da vuelta al azar;
3. rinde más que su control;
4. gana neto en años pares e impares.

La que no pasa el punto 1 se cierra sin variantes. **Además, por lo aprendido hoy con las diez mejores:** se mira también el grupo de las ocho juntas (neto y t), para no confundir «ninguna está probada» con «ninguna vale».

**No se mide:** reuniones de la OPEP. Son pocas, sin horario fijo, y el FMI no encontró sesgo en 101 reuniones.

**Lo que espero:** que la 1 y la 8 vayan para su lado y que casi todo quede cerca del costo.
