# IBS con giro en cuentas LucidFlex, sola y con VIX y Fed (DESC)

Estado: EXPLORACION (sólo DESC; nada confirmado). `medir.py`, números en `MEDIDAS.json`.

- **Qué se miró:** 5 canastas y 6 tamaños de riesgo, con el mínimo intradía del día, 250 días de tope por fase y la media contraída a la mitad.
- **IBS con giro sola es sana pero lenta:** Sharpe 1,01 y caída máxima 2,5 R, con 1,8 días por mes. En 50K a 800 USD por R cobra el 7 % (2 % sin ventaja).
- **Sumar patas de otra fuente es lo que ayuda:** con VIX9D y Fed (minutas, testimonio, víspera de FOMC) llega a 3,8 días por mes, Sharpe 1,36 y 20 % de chance de cobrar en 50K (7 % sin ventaja). La Fed aporta más que el VIX.
- **Corrige una lectura previa:** que la caída máxima entre en la cuenta no la hace viable; falta frecuencia para llegar al objetivo en un año.
- **Límites:** las patas se eligieron en DESC, así que los números son optimistas. El simulador no modela el plan de escalado, y Lucid no pone plazo: el tope de 250 días es nuestro.

Aporte al referente: para props rápidas el cuello es la frecuencia de patas distintas, no afinar IBS.
