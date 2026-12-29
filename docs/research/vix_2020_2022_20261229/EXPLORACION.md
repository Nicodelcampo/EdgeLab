# El VIX a favor entre 2020 y 2022: en N queda la mitad, en T desaparece (2026-12-29)

Estado: EXPLORACION, sólo DESC. Plan previo: [IDEAS.md](IDEAS.md). Código: `medir.py`.
Frecuencia: N con el VIX a favor, unas 4 operaciones por mes de DESC; T, unas 12.
Lectura en dos preguntas: ¿gana? N con VIX a favor deja +0,051 rangos netos (75 operaciones), pero la diferencia no pasa. ¿De dónde sale? En T no viene del VIX: gana igual a favor y en contra.

**Cuánto se miró:** 2 pruebas que deciden (N y T) y ORB_NQ de informe.

| Regla | A favor | En contra | Diferencia | p | p a igual precio a favor | Antes (2022-10 a 2026-09) |
|---|---:|---:|---:|---:|---:|---:|
| N | +0,051 (75) | −0,002 (56) | +0,053 | 0,071 | 0,042 | +0,112 |
| T | +0,054 (228) | +0,055 (97) | −0,001 | 0,50 | 0,51 | +0,059 |
| ORB_NQ | +0,035 (190) | +0,059 (50) | −0,024 | 0,67 | 0,76 | −0,003 |

- **N no pasa** (pedía p ≤ 0,025). La diferencia es a favor los tres años (+0,057, +0,022 y +0,081) y es la mitad de la que se vio al elegir la regla. Con esa mitad la prueba tenía 35 % de chances de verla: queda en duda, no descartada.
- **T: se retira la pista.** La prueba tenía 43 % de potencia, pero el resultado es cero.

**El reemplazo es justo:** VIXY y el VIX diario coinciden en el signo 80,7 % de 662 días (se pedía 80 %) y su correlación es 0,76. Ese ruido achica cualquier diferencia real.

**Qué sigue:** no operar N con este filtro ni gastar REP. El VIX por minuto anterior a 2022 sólo cambiaría algo para N, que opera poco: no vale comprarlo.
