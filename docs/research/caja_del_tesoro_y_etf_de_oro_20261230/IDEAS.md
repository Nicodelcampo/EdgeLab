# Caja del Tesoro y oro que entra al ETF: quién paga y quién compra (2026-12-30)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC. No abre REP ni HOLDOUT.

**Datos nuevos, sin precio:** `edgelab.sdk.flujos_publicos`. Caja que el Tesoro saca o devuelve al público en cada liquidación (se conoce días antes), días de subasta larga y toneladas y prima del ETF GLD (se conocen la noche anterior).

| # | Idea | Quién está obligado | Regla |
|---|---|---|---|
| 1 | LIQUIDACION Russell | Quien compró deuda en la subasta tiene que pagarla ese día: vende otra cosa o pide prestado. Cuando el Tesoro devuelve, ese efectivo busca destino | Tercio más alto de caja sacada contra las 120 liquidaciones previas → vender; tercio más bajo → comprar. 09:32 a 15:55 |
| 2 | LIQUIDACION con mercado a favor | Igual: el que tiene que juntar caja empuja más si el precio ya va para ese lado | Igual, sólo si a las 10:00 el Russell va más de 0,2 rangos hacia ese lado contra las 16:00 de ayer. 10:01 a 15:55 |
| 3 | DESPUES_DE_SUBASTA Russell | Los operadores primarios se cubren antes de la subasta de las 13:00 y desarman la cobertura después; bajan las tasas y respira la empresa chica | Día de subasta de notas o bonos → comprar 13:05 a 15:55 |
| 4 | ORO_ENTRA_SALE | El participante autorizado tiene que entregar o retirar metal cuando el público compra o vende el ETF, y el público repite varios días | Toneladas de GLD cambiaron más de 0,1 % en el último dato → seguir ese lado al día siguiente. 08:20 a 13:28 |
| 5 | ORO_ENTRA_SALE con precio a favor | Igual, con la noche confirmando | Igual, sólo si a las 08:20 el oro va más de 0,2 rangos hacia ese lado contra las 16:00 de ayer. 08:21 a 13:28 |
| 6 | PRIMA_DEL_ETF | Con el ETF caro contra su oro a las 16:15, el arbitrajista crea cuotas y compra metal; barato, al revés | Prima en el tercio alto de 60 días → comprar; bajo → vender. 18:30 a 08:20 |

**Definiciones.** Rango = rango medio de 20 sesiones; stop 0,5 rangos; una operación por día; costo de `edgelab/costos.py` en micros (M2K, MGC). El dato de GLD de un día se usa recién en la sesión siguiente. Una versión de cada una.

## Qué tiene que pasar (fijado ahora)
0. `causa.alcanza` antes de mirar ganancias: la que dé EN VANO no puede pasar.
1. Bruto mayor que el costo y neto con t de 2 o más.
2. Neto positivo antes de 2020 y desde 2020; si sólo desde 2020, en 2020-2022 y en 2023-2026.
3. La causa separa: p ≤ 0,05 con `causa.p_corrida` (la serie de lados corrida en el tiempo).
4. t bruto mayor que el 95 % del mejor de las seis con el lado sorteado.
5. El bruto en dólares por micro desde 2020 alcanza lo que pide la cuenta.

La que falla la 1 se cierra sin variantes. **Sólo informe:** 1 a 3 en S&P, Nasdaq y Dow; 4 a 6 en plata.

**Se descartó sin medir porque ya falló:** recompras de empresas, emisión de bonos corporativos, reacción al resultado de subasta, ventas en corto, SOFR suelta.

**Lo que espero:** 1 con signo correcto y chica; 4 confundida con el impulso del propio oro. La 6 es la más mecánica, pero quizás ya está en el precio a las 18:30.
