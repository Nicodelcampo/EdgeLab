# Lo congelado antes de abrir los meses reservados

Base: ruptura de la vela de los primeros 5 minutos, a favor, en las 20 acciones con más volumen relativo; stop de 1 ATR; plana al cierre. Cortes en `CONGELADO.json`, con los nombres de `congelar.py`:

- **A** volumen antes de las 09:30 mayor a 20,7 veces el de los 14 días previos (tercio alto).
- **B** balance presentado entre el cierre de ayer y las 09:30.
- **C** a lo sumo 13 velas de 5 minutos, de hoy y de los 5 días previos, pasaron por la zona entre la entrada y el stop (tercio bajo). Es la idea de Nico: no entrar si hay historia en el camino al stop.
- **D** abrió con un salto de más de 1 ATR en contra de la ruptura.
- **E** no comprar las del quinto más fuerte de los últimos 5 días.

**Principal:** al menos 2 de A a D, con E; stop que sigue los picos de giro (*k* = 4). En «elegir»: 4.443 operaciones, bruto 35,5 pb, neto 29,0 (t 5,8), entrando un minuto tarde 19,5 (t 3,9). Está inflado: salió de unas 660 lecturas.
**Secundarias** (con la misma salida): E sola; C sola; A sola; B sola. **Contraste:** ninguna de A a D.

**Pasa** la principal con neto positivo y t por día de 2 o más, neto positivo entrando un minuto tarde, y neto positivo sin los 10 mejores días. Si pasa, falta todavía REP. Estos meses ya se leyeron para la base, no para estos filtros.
