# Valor relativo intradía: plata contra oro y euro contra libra (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`VALOR_RELATIVO_INTRADIA_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/valor_relativo_intradia_20261217.py`.

**Veredicto: NO_PASA_DESC: las cuatro reglas pierden. La diferencia de la mañana no vuelve en el día. REP queda sin leer**

Lectura en dos preguntas: ¿gana? No. Neto por operación: plata/oro −0,253 y −0,3984 R; euro/libra −0,294 y −0,1794 R. ¿De dónde? De nada que se pueda cobrar: el bruto es casi cero (0,0508, −0,1012, −0,0944 y 0,0235 R) y las dos patas cuestan entre 0,1996 y 0,3038 R. Ir en contra de un desvío grande no rinde de forma distinguible más que hacerlo un día cualquiera.

## DESC, en R por operación
| Regla | Ops | Bruto | Costo | Neto | Sharpe | p | p placebo |
|---|---|---|---|---|---|---|---|
| PLATA_ORO_NOCHE | 293 | 0,0508 | 0,3038 | −0,253 | −0,99 | 0,999 | 0,100 |
| PLATA_ORO_MANANA | 280 | −0,1012 | 0,2972 | −0,3984 | −1,54 | 1,000 | 0,993 |
| EURO_LIBRA_NOCHE | 314 | −0,0944 | 0,1996 | −0,294 | −1,39 | 1,000 | 0,983 |
| EURO_LIBRA_MANANA | 303 | 0,0235 | 0,2029 | −0,1794 | −0,67 | 0,983 | 0,349 |

## Por época
| Regla | Años | Ops | Bruto | Neto | t |
|---|---|---|---|---|---|
| PLATA_ORO_NOCHE | 2008-2014 | 87 | 0,0259 | −0,2278 | −1,7 |
| PLATA_ORO_NOCHE | 2015-2021 | 117 | 0,0857 | −0,3453 | −2,75 |
| PLATA_ORO_NOCHE | 2022-2026 | 89 | 0,0293 | −0,1561 | −0,85 |
| PLATA_ORO_MANANA | 2008-2014 | 88 | −0,1919 | −0,4486 | −3,45 |
| PLATA_ORO_MANANA | 2015-2021 | 117 | −0,0604 | −0,4669 | −3,8 |
| PLATA_ORO_MANANA | 2022-2026 | 75 | −0,0584 | −0,2326 | −1,25 |
| EURO_LIBRA_NOCHE | 2008-2014 | 139 | −0,137 | −0,3003 | −3,48 |
| EURO_LIBRA_NOCHE | 2015-2021 | 107 | −0,0969 | −0,28 | −1,9 |
| EURO_LIBRA_NOCHE | 2022-2026 | 68 | −0,0035 | −0,3033 | −2,02 |
| EURO_LIBRA_MANANA | 2008-2014 | 136 | −0,0326 | −0,2016 | −2,02 |
| EURO_LIBRA_MANANA | 2015-2021 | 106 | 0,2237 | 0,0395 | 0,29 |
| EURO_LIBRA_MANANA | 2022-2026 | 61 | −0,1995 | −0,5101 | −3,21 |

## Qué se aprendió
- Un desvío grande entre mercados ligados es información que queda en el precio, no presión pasajera que se deshace en seis horas.
- Al revés tampoco sirve: el bruto más negativo es −0,1012 R y no cubre el costo.
- ZN contra ZB se descartó antes de pre-registrar: con las dos patas, el costo se lleva casi todo el movimiento de la diferencia (`python -m edgelab movimiento ZB:ZN --ventana 10:00-15:55`).

## Límites
- Una sola hora de señal y una sola salida; no se buscaron otras.
- Beta de 120 sesiones; no se probó cointegración.
- El redondeo a contratos enteros no se cobró: empeoraría el resultado.

## Sin medir
- Valor relativo a varios días entre materias primas ligadas (petróleo, gas, metales): no sirve para cuentas que exigen cerrar en el día.

Frecuencia: PLATA_ORO_NOCHE 2,46 operaciones por mes; PLATA_ORO_MANANA 2,35 operaciones por mes; EURO_LIBRA_NOCHE 2,53 operaciones por mes; EURO_LIBRA_MANANA 2,4 operaciones por mes.
Diagnóstico de grilla: 4 reglas fijas, sin grilla: cero perillas elegidas.
Episodios: PLATA_ORO_NOCHE: media -0.253 (n 293); sin los 3 peores meses -0.190; sin los 3 mejores -0.312; peores {'202405': -8.76, '202504': -6.7, '201501': -6.22}; mejores {'202312': 3.53, '202602': 4.03, '202309': 5.59}. PLATA_ORO_MANANA: media -0.398 (n 280); sin los 3 peores meses -0.337; sin los 3 mejores -0.449; peores {'202003': -9.06, '201411': -7.74, '201410': -6.12}; mejores {'202309': 3.13, '202203': 3.2, '202205': 3.88}. EURO_LIBRA_NOCHE: media -0.294 (n 314); sin los 3 peores meses -0.238; sin los 3 mejores -0.341; peores {'201903': -9.13, '201506': -5.81, '201411': -5.73}; mejores {'202006': 2.57, '202602': 3.21, '201910': 6.13}. EURO_LIBRA_MANANA: media -0.179 (n 303); sin los 3 peores meses -0.121; sin los 3 mejores -0.261; peores {'202411': -7.52, '200810': -7.4, '200712': -5.76}; mejores {'200811': 4.75, '201108': 4.8, '202003': 10.0}.
K68: excluye — sesiones con empalme en cualquiera de las dos patas afuera.
