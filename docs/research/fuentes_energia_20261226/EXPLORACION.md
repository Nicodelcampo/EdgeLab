# Fuentes de velas de 1 minuto: gasolina, gasoil, Brent, yen, Nikkei y micro del gas

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Respuesta:** el camino gratis es NinjaTrader 8, el mismo de donde ya salieron los 14 mercados del repo.
Si no alcanza, el pago más conveniente parece Databento: un mes de Standard (US$199) incluye 16+ años de velas de los mercados de CME,
y el crédito de alta de US$125 también vale para suscripciones (quedarían unos US$74, a confirmar antes de pagar).
Hugging Face y Kaggle no tienen gasolina, gasoil ni Brent de futuros en 1 minuto en lo que se buscó.
No se midió ninguna estrategia (0 variantes). No hubo registro, pago ni descarga de series.

## Antes de bajar nada
- **6J y NKD ya se usaron en el repo con M1 de NT8 desde 2015** (`senal_nocturna_cruzada_20261217/RESULTADO.md`). Falta 2007–2014, no todo. No están en `data/m1nt8` de esta máquina.
- **MNG no hace falta para la señal:** es el mismo gas que NG, que ya está. Sólo falta su spread. Además es nuevo (CME lo anunciaba en 2023), así que no puede tener 5 años propios.

## Tabla, por utilidad
| # | Fuente | Qué tiene | Desde | Precio y licencia | Verificado | Acción exacta |
|---|---|---|---|---|---|---|
| 1 | NinjaTrader 8 | RB, HO, BZ, 6J, NKD y MNG, contrato por contrato | ~2006 en muchos (según soporte) | gratis con la conexión que ya usa Nico; uso propio | **A medias**: sólo el extracto del buscador, el foro ya no abre. No comprobado símbolo por símbolo | En la PC: Herramientas → Datos históricos → Descargar, tipo Minuto. Probar primero **RB 12-10** y **HO 12-10**; si traen velas, seguir con todos los vencimientos y exportar igual que CL. Para 6J y NKD, sólo 2007–2014 |
| 2 | Databento (CME) | los seis, OHLCV-1m; BBO para el spread | 2010-06-06 | por uso, US$/GB; o Standard US$199/mes con 16+ años de velas. Alta: US$125 de crédito, vence a los 6 meses | Página de precios y ficha de MNG abiertas. **El US$/GB de OHLCV-1m no se ve sin cuenta** | Nico crea la cuenta y pide `metadata.get_cost` (gratis) con el pedido de abajo. Menos de US$125: por uso. Más: un mes de Standard y cancelar |
| 3 | Kibot | RB, HO, BZ, 6J (JY), NKD y QG; **no MNG** | 2009-09-27/28 | US$520 las 83 series continuas en 1 min; con bid/ask US$800; licencia propia, no leída | Página abierta, símbolos y fechas vistos | Pedir muestra gratis de RB (7 días) y comparar reloj y rolls. Comprar sólo si fallan 1 y 2. No confirmado qué mercados entran en Top 25 (US$330) |
| 4 | FirstRate | RB, HO, BZ, Brent ICE (B), 6J (J1) y NKD; **no MNG** | enero–marzo 2008 | precio no visible; actualizar RB cuesta US$99,95/año. Uso privado perpetuo, sin redistribuir | Lista, fechas y licencia abiertas | Mirar el precio en el carrito del paquete de 130 futuros. Es la historia paga más larga de las vistas |
| 5 | Barchart Premier | contratos sueltos, 1 min | ~10 años móviles (≈ fin de 2016) | por suscripción, precio no verificado; tiene prueba gratis. 250 descargas/día y 20.000 filas cada una | Página abierta | Sólo como remiendo: ~10 años son unas 170 descargas por mercado (cálculo propio, 3,4 M de velas) |
| 6 | Massive (ex Polygon) | NYMEX, 1 min | 2017-04-03 | Developer US$79/mes (5 años), Advanced US$199/mes (toda) | Tabla de historia abierta; los precios salen del buscador | No conviene: mismo precio que Databento y siete años menos |
| 7 | Dukascopy, CFD | Brent, gasoil (DIESEL), gas, USDJPY y Nikkei. **No tiene gasolina** | Brent 2010-12-02; gasoil 2017-12-26; gas 2012-09-02; Nikkei 2011-09-18; USDJPY 2003 | gratis; condiciones de uso no leídas | Fechas de los metadatos de `dukascopy-node`. **El servidor ya no está bloqueado, pero limita**: un archivo de gasoil respondió (6-ene-2020, 12,9 KB, contenido sin revisar) y los demás pedidos dieron 429 o corte | En la PC: `tools/dukascopy_sondeo_cobertura.py` y luego `tools/dukascopy_velas_m1.py`, despacio. DIESEL es gasoil europeo, no HO |
| 8 | HistData | Brent (bcousd), USDJPY | lo ya bajado | gratis | ya usado en el repo | Nada nuevo |
| 9 | Hugging Face | USDJPY en ticks (`expected-value/dukascopy-ticks`) | 2003-05 a 2026-08 | dice MIT, pero remite a las condiciones de Dukascopy | Ficha abierta | Sólo si faltara yen: archivos mensuales `usd_jpy/AAAA_MM.parquet`. 5 GB en total; cortar en 2026-09-30 |
| 10 | Kaggle | nada útil: NQ 2022–2025, índices, cripto, divisas | – | – | Seis búsquedas, tres volvieron vacías; se miró la lista de archivos de `bpwqsdd/us-futures-1-minute-candlesticks`: sólo tres índices | No seguir |
| 11 | Interactive Brokers | futuros en 1 min | vencidos: sólo hasta 2 años | con cuenta y datos de mercado | Página de límites abierta | No sirve para historia larga |

**Pedido para cotizar en Databento** (cuesta cero preguntar):
`metadata.get_cost(dataset="GLBX.MDP3", schema="ohlcv-1m", stype_in="continuous", symbols=["RB.v.0","HO.v.0","BZ.v.0","6J.v.0","NKD.v.0"], start="2010-06-06", end="2026-10-01")`
Tamaño máximo estimado: 5 series × 16,3 años × ~350.000 velas × 56 bytes ≈ **1,6 GB**. `v.0` es el contrato de más volumen, sin ajustar por roll.
`end` no incluye ese día, así que no toca nada desde 2026-10-01.

## Spread del MNG
**No encontré ninguna medición.** Lo único firme: el tick es 0,001 y vale US$1 en MNG contra US$10 en NG. No corresponde usar «1 a 3 ticks» como dato.
Señal indirecta de liquidez (Databento, 2026-12-24, víspera de Navidad): MNGG7 5.940 contratos y MNGF7 2.326; el tercer vencimiento, 453.
Cómo medirlo: `EdgeLabTickHistory` de NT8 en MNG, igual que `costo_1805_multiactivo_20261221`, con días anteriores a 2026-10-01; o Databento `bbo-1m`
(Standard incluye sólo los últimos 12 meses de ese nivel). Separar 09:00–14:30 NY de la noche.

## En contra
- La opción 1 no está probada para RB, HO y BZ: hay que bajar un contrato viejo antes de contar con ella.
- BZ de NYMEX no es el Brent principal, que es el de ICE: puede tener pocas velas en los primeros años.
- Una serie continua ajustada mueve precios del pasado: pedir sin ajustar.
- GitHub no se revisó a fondo: una sola consulta, sin resultados legibles.

## Qué sigue
1. Nico prueba RB 12-10 y HO 12-10 en NT8.
2. Si no hay velas, cotizar en Databento.
3. Medir el spread de MNG con ticks de NT8 antes de darle un costo.

Sin líneas de factor: no se midió ninguna ventaja.

## Páginas
databento.com/pricing · databento.com/catalog/cme/GLBX.MDP3/futures/MNG · kibot.com/buy.html · kibot.com/historical-data/continuous-futures-contracts-1-minute-intraday-data.html ·
firstratedata.com/b/29/futures-most-active · firstratedata.com/i/futures/RB · firstratedata.com/about/license · barchart.com/futures/quotes/RBF27/historical-download ·
massive.com/docs/flat-files/futures/minute-aggregates/nymex.md · interactivebrokers.github.io/tws-api/historical_limitations.html ·
github.com/Leo4815162342/dukascopy-node · foro NinjaTrader, hilo 1234283 (sólo extracto)
