# Pre-registro: noche_arriba_con_miedo_rep_holdout_20261226 (`NOCHE_ARRIBA_MIEDO_INDICES`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-26
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-26: «Abri rep y holdout en noche arriba con miedo».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `canasta_total_rep_holdout_20261226` (la regla sin VIX, ya leída); `ibs_miedo_noche_arriba_20261226` (de donde sale el filtro); `panico_rep_holdout_20261226`.
Cambio respecto a falla previa: la regla sin filtro dio +0,282 R en REP y +0,003 en HOLDOUT. Acá sólo se opera si el VIX cerró en su media de 10 o arriba, filtro elegido en DESC antes de aquella lectura o aparte de ella.
Potencia previa: remuestreo de los 144 meses DESC a 105 meses, p <= 0,05: 0,87 con el efecto medido, 0,36 con la mitad, 0,05 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** con el miedo en alza, los que cubren opciones y los fondos con límite de volatilidad venden de día lo que la noche había subido; quien compra ese cierre cobra por dar liquidez hasta que la venta termina.
- **Cómo podría refutarse:** neto <= 0 en los meses nuevos, o que con miedo no rinda más que sin miedo.

## Regla congelada (`FICHAS.json`, sha256 `7f31a490cebb24a4…`; código y datos en `SELLOS.json`)

- ES, NQ, YM y RTY. La noche (18:05 a 09:30) subió más de 0,3 rangos, el día (09:30 a 15:55) cayó más de 0,3 y el VIX cerró ese día en su media de 10 o arriba.
- Compra 18:05. Vende 15:55 del primer día que cierra arriba del 70 % de su rango, o al quinto día. Sin stop.
- **Unidad: el día**, promedio de los índices con señal. 1 R es el rango verdadero medio de 20 sesiones. Costo de micros. Toda la historia, desde 2006.
- En DESC, con la historia continua: 113 días, 223 operaciones, neto +0,314 R por día, Sharpe 0,89.

## Decisión declarada antes de leer

- Decide REP y HOLDOUT juntos: `A_FAVOR` si neto > 0, p mensual <= 0,05 y neto con costo adverso > 0; `NO_CONCLUYE` si neto > 0 sin llegar; `EN_CONTRA` si neto <= 0.
- **Aunque dé `A_FAVOR`, es orientativa:** estos días son parte de los que ya leyó la regla sin filtro. No confirma ni habilita dinero real por sí sola.
- **Descriptivo, no decide:** REP y HOLDOUT por separado, tramos, años, cada índice y con miedo contra sin miedo (p mezclando los días).
- No se ajusta nada después de leer ni se leen vecinos (otro umbral de VIX, de noche o de día, otra salida). El nivel de LORD++ se publica aparte.
- Lo esperado: unos 82 días; entre +15 y +38 R con el efecto medido, entre −1 y +25 R con la mitad.

## Lo que hay que saber para auditarla

- **Selección:** el VIX se eligió mirando DESC, entre 17 contextos. A favor: en SPY, DIA y QQQ de 1993 a 2005 va para el mismo lado (p 0,08).
- **Los meses no son vírgenes:** del total ya conocido (+0,109 R en 127 días) esta lectura sólo separa los días con miedo de los otros.
- **Antes de registrar** no se calculó ni contó nada de REP ni de HOLDOUT con el filtro; el ensayo muestra sólo DESC.
- **Verificación en DESC:** rehecha desde los minutos coincide en 223 de 223 operaciones. Del repo sale sólo el calendario de cambios de contrato y huecos.
- Cruza noches: no entra en una cuenta que obliga a cerrar todos los días.

K68: excluye — si entre la señal y las cinco sesiones siguientes hay un empalme roll_nt8 o un hueco, no opera.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en REP y HOLDOUT juntos contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre el placebo (la misma compra sin señal) y con miedo contra sin miedo.
Encaje: cuenta=swing_prop; ops_mes=1.5; ops_rep=163; potencia_rep=0.87
Frecuencia: ~0,8 días por mes, ~1,5 operaciones de índice por mes; ~82 días en 105 meses.
