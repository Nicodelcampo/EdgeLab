# LXR-PB — resultado DESC (2026-12-06): REFUTADA en ES

Estado: RESULTADO. Pre-registro: `PREREGISTRO.md` (54 celdas, familia `LUXIMB_REACCIONES`, contadas antes de correr).
Datos: ES M1 continuo (contrato líder), 1.695 sesiones DESC de A5 (2015 → 2026). REP **no se corre**: no hubo nominadas.
Archivos: `RESULTADO_DESC.json`, `DESC_CELDAS.csv`, `CONTROL_SINTETICO.json`.

## Veredicto
- **Tamiz BH q 0,10: 0 nominadas de 54** (q mínimo 1,0). **REFUTADA** para este espacio de 54 en ES.
- **Neto:** entre −1,12 y −1,47 pts/op en las 54 celdas; p unilateral 1,0 en todas. Acierto 13–26 %.
- **Bruto:** entre −0,23 y −0,58 pts/op. Frecuencia: de 0,4 a 13,6 operaciones por sesión.
- **La zona no aporta:** el placebo con zonas desplazadas da un bruto de −0,13 a −0,32, igual o mejor que el real.
- **El bruto real ≈ el sesgo conservador del simulador sobre un random walk** (−0,09 a −0,27, `CONTROL_SINTETICO.json`). Leído así,
  el mercado se comporta como azar para esta regla. Aun suponiendo llenados al toque (devolver ~0,25 de sesgo), el bruto queda ≈ 0 y
  la fricción de 0,89 pts lo deja muy negativo: **la conclusión no depende del supuesto de llenado**.
- **Largos y cortos:** los dos negativos, sin asimetría útil.

## Alcance de la muerte
- Muere: retroceso límite a una zona LUX-IMB (OG+VI, cuerpos) dentro de una secuencia de reacciones confirmada, con objetivo en el
  pico y stop estructural, en ES M1, sesión sin overnight, para a, v ∈ {1, 2, 4} u, e ∈ {−0,5, 0, +0,5} u, n_act ∈ {1, 2}.
- No muere: el detector como herramienta descriptiva (visor), otros instrumentos (no medidos), salidas distintas del pico, ni la
  observación visual de Nico como fenómeno. Pero el placebo dice que lo que se ve en el visor es la forma normal de una tendencia
  (retrocesos que se frenan en algún nivel), no algo propio de las zonas.
- Coincide con F-STOP-GRANDE-FRENTE-A-FRICCION: en M1 de ES con objetivos estructurales cortos la fricción domina.

## Errores de esta corrida
- Corrida 1 descartada (cargó 0 sesiones por unidad de tiempo; Adenda 1). Sin resultados de mercado.

Aporte al referente: descarta con potencia (≈ 1.700 sesiones, miles de operaciones por celda) una fuente de alta frecuencia que se
veía clara en el visor, y deja medido que la zona no suma frente a un placebo.
