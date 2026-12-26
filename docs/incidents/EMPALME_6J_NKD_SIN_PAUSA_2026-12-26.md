# El cambio de contrato de 6J y NKD no se detectaba, y siete sesiones de 2020 tienen el reloj corrido
Estado: empalme CORREGIDO en `edgelab/sdk/datos.py`. Reloj de 2020 ANOTADO, sin corregir.

## 1. Empalme sin pausa (6J y NKD)
- **Qué pasaba.** El detector busca la pausa que deja NT8 al cambiar de contrato. Los archivos de 6J y NKD cambian a la 01:00 de Nueva York, en plena sesión y sin pausa: el jueves ocho días antes del tercer viernes de marzo, junio, septiembre y diciembre. El motor lo leía como movimiento del precio: hasta +1,5 % en 6J, hasta 2,6 rangos medios de «ganancia» falsa para el que estaba comprado.
- **Cómo se vio.** Se comparó cada futuro con su par al contado, minuto a minuto. En 6J, 38 de los 46 saltos sin marcar eran cambios de contrato; después del arreglo quedan 8, todos por datos sueltos.
- **Arreglo.** `datos.coser_sin_pausa` ubica ese jueves por calendario, pasa las velas previas de la sesión al contrato nuevo y marca el empalme, así se excluye como en los demás. Sólo toca a 6J y NKD. Prueba: `tests/test_empalme_sin_pausa.py`.
- **Control.** Días sin pago en 6J: +0,035 antes, +0,024 después; al contado, +0,023.
- **Los demás están bien.** En ES, 6E y 6B (2016 en adelante, DESC) todos los cambios de contrato estaban marcados. En los otros futuros se miró sólo si había saltos a la 01:00: nada parecido.

### A qué alcanza
- `YEN_PAGO`: no toca sus días (25 y fin de mes). Cambia sólo el control.
- `F-YEN-CHOQUE-SPY`: neto DESC 0,138 → 0,132. Ya no había replicado en REP: la conclusión no cambia.
- `F-YEN-DESINFLE-VOL`: no se pudo remedir acá (falta el archivo de volatilidad). Tampoco había replicado, y el error la favorecía.
- Lo que use 6J o NKD de noche en las PR 241 y 242 se midió sin este arreglo: hay que repetirlo.
- **Sin cambiar:** las herramientas viejas que llaman directo a `catalogo_condiciones.saltos_por_empalme` siguen sin ver este empalme en 6J y NKD.

## 2. Reloj corrido en 2020 (todos los futuros de NT8)
- El 10 y 11 de septiembre de 2020 las velas están corridas 8 minutos; del 19 al 23 de octubre, 11 horas y 12 minutos. Aparece igual en ES, 6E, 6B y 6J contra cuatro series al contado. En las demás sesiones DESC comparadas no hay otro corrimiento.
- En 6J, el 10 de febrero de 2026 las velas hasta las 10:41 tampoco son de ese día.
- **Peso:** sacar esas sesiones cambia el bruto de las estrategias auditadas en 0,001 a 0,007 R (la que más, PRIMA_QQQ: +0,146 → +0,154). No cambia ninguna conclusión, por eso no se tocó el motor.
- NKD trae además una vela suelta en cero el sábado 20 de enero de 2024.
- **Lo correcto** es volver a exportar esas semanas desde NT8. Sólo se miraron meses DESC; en REP y HOLDOUT puede haber otras.
