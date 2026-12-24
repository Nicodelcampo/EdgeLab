# ORB de NQ con contexto en papel

Estado: LISTO PARA CARGAR (falta la paridad dentro de NinjaTrader). Regla congelada de [RESULTADO.md](RESULTADO.md): positiva en REP, sin confirmar.

- **Estrategia:** `nt8/strategies/EdgeLabOrbContexto.cs`. No tiene perillas de la regla, sólo tamaño. Se bloquea fuera de cuentas de simulación.
- **Verificada:** el cálculo, extraído del mismo archivo, reproduce 815 de 817 operaciones DESC de `regla.py`, con diferencia nula. La estrategia completa compila contra las librerías de NinjaTrader instaladas.
- **Lo sellado no se toca:** en histórico no opera desde el 2026-10-01. Desde esa fecha sólo anota lo que pasa en vivo.
- **Registro:** `Documentos\NinjaTrader 8\EdgeLab\candidatas\ORBCONTEXTO_PAPEL_<NQ o MNQ>.csv`, que nunca se borra.
- **VIX:** hay que actualizarlo cada día antes de las 9:30 de Nueva York con `python tools/exportar_vix_nt8.py --bajar`. Si tiene más de 5 días, no opera y avisa.
- **Diferencias conocidas:** el cierre de las 15:55 sale a la apertura del minuto siguiente. Las medias sesiones se saltean según el horario de la plantilla.

## Cómo cargarla
1. NinjaScript Editor, F5.
2. Gráfico de NQ o MNQ, 1 minuto, plantilla `CME US Index Futures ETH`, 500 días de historia.
3. Agregar `EdgeLabOrbContexto` en la cuenta Sim101.
4. Paridad: Strategy Analyzer, NQ, 1 minuto, 2024-01-01 a 2026-09-30, y comparar sólo días DESC.

## Qué puede decir, fijado de antemano
- **Sirve para la ejecución:** si las señales salen iguales y cuánto se pierde por deslizamiento. Se revisa a las 30 operaciones.
- **No decide pronto si hay ventaja:** con el efecto de REP (0,057 R, desvío 0,80 R) hacen falta unas 530 operaciones para un t esperado de 1,64: unos tres años.
- **Se frena** si pierde 25 R desde su máximo o si las señales no coinciden con `regla.py`. No se cambia ninguna regla por lo que se vea.
