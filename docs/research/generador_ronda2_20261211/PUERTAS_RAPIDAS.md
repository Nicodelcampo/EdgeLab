# Puertas rápidas: reconocer en un minuto si una idea vale una prueba (2026-12-12)

Pedido de Nico (2026-12-12): «Profundizá en las técnicas que te permiten reconocer fácil que vale la pena».
Esto no reemplaza al asignador (`edgelab/generador_prior/presupuesto.py`), que calcula lo exacto; es la cuenta
de servilleta que lo anticipa, con lo que ya enseñaron los lotes 1 a 4. Ninguna puerta mira datos de la candidata:
todo sale del paper, del mapa de potencia (sólo DESC) y de `edgelab/costos.py`.

## Las tres cuentas, en este orden

1. **Costo.** `d_bruto ≥ 2 × c`, los dos en desvíos del retorno del horizonte de tenencia.
   `c = fricción ida y vuelta / precio / vol del horizonte`. Como el costo es fijo por operación y la vol crece con
   √tenencia, **alargar la tenencia es la palanca más barata**: un día entero cuesta ~0,03 desvíos en ES y RTY; una
   barra de 30 min cuesta varias veces más (la vol baja con √tiempo); en ZN y ZB el día cuesta 0,12 a 0,13 y casi nada económico lo paga.
2. **Potencia.** Con 130 meses DESC (10,8 años) el Sharpe anual neto que se necesita es fijo:

   | α de la prueba | potencia 0,5 | potencia 0,8 |
   |---|---|---|
   | 0,05 (exploración) | 0,50 | 0,76 |
   | 0,01 (confirmación) | 0,71 | 0,96 |
   | 0,005 (LORD++ típico) | 0,78 | 1,04 |

   Para una regla de eventos, `Sharpe anual ≈ d_neto · √(12 · k · N_eff)`, con k eventos por mes y N_eff de la canasta
   (mapa de potencia: Equity_US 1,28; una por clase 4,16; todas 5,05). Efecto neto mínimo por evento a α 0,05 y potencia 0,5:

   | eventos/mes | N_eff 1 | N_eff 1,2 | N_eff 4 |
   |---|---|---|---|
   | 1 | 0,144 | 0,132 | 0,072 |
   | 3 | 0,084 | 0,077 | 0,042 |
   | 20 | 0,032 | 0,029 | 0,016 |

   Lectura: **subir N_eff (otra clase de activo) vale tanto como cuadruplicar la frecuencia**, y no sube el costo por evento.
   Una canasta de índices de EE. UU. casi no suma (ES+RTY: 1,2).
3. **Prior.** El FDR de una confirmación es ≤ 0,5 sólo si `β ≥ α(1−π)/π`. Con α 0,05: π 0,10 (económica) pide β ≥ 0,45;
   π 0,05 pide β ≥ 0,95 (casi imposible); π 0,02 nunca alcanza. **Por eso una transferencia a otra clase (0/6) o una
   regla técnica sin mecanismo no se corren aunque tengan potencia**: el problema no se arregla con más datos.

## Lo que enseñaron los lotes

- Lote 3 (volumen y reversión): en ZN y ZB el bruto fue 0,05 a 0,08 contra 0,12 a 0,13 de costo. La cuenta 1 lo decía antes.
- Lote 4 (anuncios macro): con el efecto publicado pasa justo (β 0,54); con la mitad cae en costo y potencia. La prueba
  dice si la prima sigue cerca de su tamaño publicado, que es lo único que puede decir con 3 eventos por mes y N_eff 1,2.
- Carry por salto de roll en 14 futuros: prior fuerte y tenencia mensual (costo casi nulo), pero un Sharpe de canasta
  ~0,56 tras encoger lo deja en `VALOR_ESPERADO` a α de confirmación: no confirmable en DESC, candidata de la cartera de
  ventajas débiles y de forward.
- Regla general: **con sólo DESC, lo que puede confirmar algo es una prima económica con Sharpe neto ≥ 0,75 en canasta
  de varias clases, o una regla diaria o más frecuente con N_eff alto**. Lo demás no se descarta por eso: si pasa el costo y
  tiene valor esperado neto positivo plausible va a la cartera de ventajas débiles (Nico, 2026-12-12: «La mayoría no tendrá
  potencia y eso lo sabemos. Se puede ser rentable igual.»), además de forward o más historia.

## Cruces de candidatas vivas (pedido del 2026-12-12)

Un cruce A×B condiciona una candidata con otra. Pasa por las mismas tres cuentas, con dos reglas más:

- k baja: un filtro que deja una fracción f de los eventos multiplica k por f; el efecto por evento tiene que crecer
  más que 1/√f para que el cruce gane potencia. Un filtro que deja la mitad necesita +41 % de efecto sólo para empatar.
- π no sube por cruzar: el cruce hereda el menor de los dos priors, salvo que el mecanismo explique la interacción.
- Las piezas que ya se probaron en DESC (GEX y días de tendencia, según `REVISION.md` del PR 215) no se re-prueban en
  DESC ni como filtro: el cruce sólo puede ir a forward o a datos nuevos.

## Regla del MDE en la réplica (enmienda MDE-A1, aprobada por Nico el 2026-12-12)

El MDE no frena una réplica después de verla. Antes de gastar la REP, la celda pasa sólo si la cantidad de operaciones
REP esperada da potencia ≥ 0,5 a la mitad del efecto DESC (mínimo 0,10 R) al α que le toca en LORD++ (`CONFIRMABLE`); si
no, queda `SOLO_VALOR_ESPERADO` y su ruta es la cartera de ventajas débiles. La potencia clasifica, nunca descarta; el costo sí.
Después, `NO_GANA` sólo cuando el extremo alto del IC 90 queda bajo la utilidad (LECTURA-A1). Razón: el banco del PR 210
mide que la puerta MDE80 ≤ 0,1 R corta la potencia de 0,38 a 0,16 a 0,10 R y sólo baja el falso realista de 0,015 a 0;
la mitad del efecto DESC descuenta la maldición del ganador. Cambiaría si el banco con REP real mide un falso por familia
> 0,05 en el mundo realista sin la puerta.
