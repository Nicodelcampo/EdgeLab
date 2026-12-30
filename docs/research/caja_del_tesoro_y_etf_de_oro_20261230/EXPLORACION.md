# Caja del Tesoro y ETF de oro: seis ideas, ninguna paga (2026-12-30)

Estado: CERRADA. Sólo DESC. Motivos escritos y subidos antes de medir (`IDEAS.md`, commit 9780c07d6).
Variantes miradas: 6 ideas, una versión de cada una, más 12 réplicas informativas en otros mercados.
Frecuencia: de 1,8 a 13 operaciones por mes desde 2020.
Lectura en dos preguntas: Pregunta 1 (¿gana neto?): no, ninguna. Pregunta 2 (¿de dónde sale?): la causa no separa en ninguna (p de 0,47 a 0,96).

| Idea | Operaciones | Bruto (rangos) | Costo | Neto | t neto | p de la causa |
|---|---|---|---|---|---|---|
| 1 Liquidación de deuda, Russell | 357 | −0,036 | 0,016 | −0,052 | −2,1 | 0,96 |
| 2 Igual, con el mercado a favor | 107 | −0,017 | 0,016 | −0,033 | −0,8 | 0,68 |
| 3 Después de la subasta, Russell | 431 | −0,020 | 0,017 | −0,037 | −2,7 | 0,88 |
| 4 Oro que entra o sale de GLD | 1.204 | −0,012 | 0,035 | −0,047 | −4,1 | 0,91 |
| 5 Igual, con la noche a favor | 364 | +0,011 | 0,036 | −0,025 | −1,1 | 0,50 |
| 6 Prima de GLD contra su oro | 1.688 | −0,001 | 0,038 | −0,039 | −4,1 | 0,47 |

- **El flujo del ETF mueve el oro, pero el mismo día.** Con el dato de ese día, que se publica a la noche, el bruto a favor es +0,079 rangos (t 7,1). Puede ser que el flujo mueva al precio o que el precio traiga al público. Al día siguiente no queda nada.
- **La caja del Tesoro no se ve en los índices dentro del día.** En S&P, Nasdaq y Dow el signo también es contrario o nulo. Después de la subasta los cuatro índices caen un poco (−0,013 a −0,020), menos que el costo.
- **Réplicas:** las 12 pierden neto. Plata −0,050 a −0,073.

**Controles.** Alterar los precios desde la hora en que se mira no cambió ningún lado (0 de 7.145 sesiones). El dato de GLD usado es siempre el de la sesión anterior.

**Qué dejó.** `edgelab.sdk.flujos_publicos` (liquidaciones del Tesoro, días de subasta y toneladas y prima de GLD) y tandas el doble de rápidas: `en_cuenta.movimiento` ya no vuelve a cargar el mismo mercado.

**Qué sigue.** Con la tanda de la Fed ya son nueve ideas con flujo público diario y en ninguna el flujo agregó ventaja. El patrón: el flujo pesa mientras ocurre y se publica después. Sirve buscar lo que se conoce **antes** y con hora, o lo que se ve en vivo.
