# Pre-registro: yen_pago_rep_20261226 (`YEN_PAGO_JAPON`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-26
Etapa del embudo: EF3 (**una sola lectura de `REP`** de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados). Autorizada por Nico el 2026-12-26: «Si abrí rep solo para la regla del yen», y «Si» a hacer la excepción de frecuencia para esta regla.
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-YEN-PAGO-BANCOS-Y-STOP; F-YEN-PAGO-6J-REAL; F-YEN-TRAS-FIX-TOKIO-25-Y-ULTIMO; F-YEN-TOKIO-LIMITE-NO; F-YEN-DESINFLE-VOL-REP-NO; F-YEN-CHOQUE-SPY-REP-NO; F-JAPON-NOCTURNO-NO-CONFIRMA.
Cambio respecto a falla previa: las dos reglas del yen que no replicaron seguían a la volatilidad y al S&P. Ésta es de calendario: un pago con fecha y hora conocidas.
Potencia previa: remuestreo de los 137 meses DESC a 41 meses, p <= 0,10: 0,87 con el efecto medido, 0,43 con la mitad, 0,06 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** los importadores japoneses compran sus dólares en el fix de Tokio de las 09:55 los días de pago; terminado ese pedido, el yen se recupera.
- **Cómo podría refutarse:** neto <= 0 en REP, o un neto que no supere al de los demás días a la misma hora.

## Regla congelada (`FICHAS.json`, motor `edgelab/sdk/fichas.py`)

- 6J. El día 25 (o el hábil anterior en Japón) y el último hábil japonés del mes, con feriados de `edgelab/sdk/calendario_japon.py`.
- Compra a mercado 09:55 de Tokio, vende 02:00 de Nueva York. Stop de 0,5 rangos medios de 20 sesiones.
- **1 R es el stop.** En DESC: 224 operaciones, neto +0,184 R (+0,092 rangos), t 3,9; desde 2020 +0,072 rangos.

## Decisión declarada antes de leer

- `REPLICA`: neto > 0 y p mensual <= 0,10 en REP. `SIN_POTENCIA`: neto > 0 y p > 0,10. `NO_REPLICA`: neto <= 0.
- Si replica, sigue como pista y pata chica de canasta; no entra a una cuenta sin decisión de Nico. Sólo un rechazo de LORD++ permitiría decir «confirmado».
- No se ajusta nada después de leer ni se leen vecinos. Tramos de años y día 25 contra último hábil son descriptivos y no deciden.
- Lo esperado: unas 67 operaciones; entre +5 y +20 R con el efecto medido, entre 0 y +14 R con la mitad.

## Lo que hay que saber para auditarla

- **Selección:** el 25 y el último se eligieron en DESC entre los días de pago; los días 5, 10, 15 y 20 no ganan. Feriados y stop se agregaron en DESC, tras 39 cortes. El efecto está inflado.
- **REP del 6J no es virgen:** se leyeron dos reglas del yen en otros días. Ésta, no.
- **La noche del Brexit** (24-jun-2016) está en DESC y es la mejor operación.
- **Reloj:** en 2020, del 10 al 11 de septiembre y del 19 al 23 de octubre, los futuros tienen la hora corrida; no se corrige.
- **Antes de registrar** no se calculó ni contó nada de REP para esta regla.
- **Excepción de frecuencia:** hace 1,6 operaciones por mes y el mínimo es 4. Nico la autorizó sólo para esta campaña (`excepciones` en `config/necesidades.json`).

K68: excluye — sesión con cambio de contrato, la siguiente y las que siguen a un hueco.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en REP contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre el placebo: la misma compra a la misma hora los días sin pago.
Encaje: cuenta=intradia_prop; ops_mes=1.6; ops_rep=67; potencia_rep=0.87; bruto_sd=0.2
Frecuencia: ~1,6 operaciones por mes; ~67 en 41 meses de REP.
