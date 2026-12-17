# Estrategias sistemáticas en prop firms

Estado: REFERENCIA EXTERNA (deep research de Gemini, pedido por Nico con PROMPT_DEEP_RESEARCH.md; convertido de `Estrategias Sistemáticas en Prop Firms.docx` el 2026-12-17). El código Python perdió la sangría al convertir; las fórmulas en Office Math no se exportaron. No es evidencia de EdgeLab: toda afirmación se verifica antes de usarla.

## Alternativas Sistemáticas en Cuentas de Fondeo: Auditoría de Reglas, Matemática de Supervivencia y Candidatas Ortogonales (Diciembre de 2026)

### Resumen ejecutivo

Operar estrategias sistemáticas en cuentas de fondeo (prop firms) a diciembre de 2026 exige diseñar una arquitectura modular donde cada mecanismo económico se asigna al reglamento exacto que maximiza su valor esperado neto en 12 meses, en lugar de buscar una firma universal. Una auditoría verificada al 17 de diciembre de 2026 detecta tres quiebres estructurales recientes que dejan obsoletas las comparativas previas: Topstep restringió el acceso a residentes de Argentina desde el 15 de diciembre de 2026, bloqueando la compra de Trading Combines y Resets para cuentas nuevas y limitándolas a Challenges de pago único1; FTMO endureció a partir de hoy (17 de diciembre de 2026) su cuenta 2-Step Swing para países seleccionados, recortando la pérdida diaria máxima del 5% al 3% y subiendo el objetivo de Verificación del 5% al 6%2; y CME Group notificó el 1 de diciembre de 2026 que desde el 1 de marzo de 2027 (plazo de reclasificación 1 de julio de 2027) los traders con reparto de beneficios dejarán de calificar como usuarios no profesionales de datos, lo que podría multiplicar por ~116 el costo de datos en futuros fondeados (de $4,80/mes a $556,80/mes por los cuatro mercados, aunque el encuadre final sobre cuentas simuladas sigue abierto)3.

Al someter estas reglas a simulaciones Monte Carlo reproducibles bajo tu estándar de validación (ventaja recortada a la mitad en simulación, SR_sim = 0,5 × SR_bt, puerta de costo bruto ≥ 2 × costo y criterio P(1er cobro ≤ 12m) ≥ 0,50 con neto superior al benchmark sin ventaja), surgen dos hallazgos centrales [Evidencia sólida]. Primero, una prop firm con resets baratos opera matemáticamente como una opción call: incluso con SR_sim = 0,0 sin fricción, una LucidFlex 50K arroja +$481 esperados en 12 meses5, lo que vuelve indispensable tu filtro contra la estrategia sin ventaja y demuestra que el cushion scaling puro destruye valor en evaluación al crear cuentas lentas que no cobran a tiempo5. Segundo, tus descartes previos —IBS en FTMO Swing y el combo cripto market-neutral en HyroTrader— se explican por geometría de límites y velocidad de cobro, no necesariamente por ausencia de señal5.

Las cinco recomendaciones priorizadas para tu operativa sistemática en 2027 son [Opinión fundamentada en evidencia sólida]:

Migrá tus patas swing (IBS, núcleo internacional y futuros/CFDs multi-día) a Darwinex Zero, FundedNext Stellar y The5ers High Stakes, descartando FTMO Swing y props de futuros para overnight: porque Darwinex Zero elimina los límites de drawdown y plazos por 56/mes premiando baja correlación (< 0,50) entre estrategias propias6, mientras que el límite diario del 3% vigente desde hoy en FTMO Swing hunde el valor esperado de IBS a -$1.440 en 12 meses2.

Conservá LucidFlex y diversificá tu contraparte intradía CME en Tradeify Select Flex (y FTMO Futures Growth si habilita tu residencia), descartando Apex y Topstep para cuentas nuevas: porque Apex prohíbe bots y algoritmos en su política verificada en octubre de 20269, Topstep bloqueó Combines nuevos a Argentina el 15 de diciembre de 2026 y prohíbe VPS/bots en Live1, mientras LucidFlex y Tradeify Select Flex ofrecen drawdown EOD, cero consistencia en fase fondeada y soporte para NinjaTrader 812.

Dimensioná evaluaciones a fracción fija del drawdown (15%–20% del DD por trade) y escalá con 3 a 5 cuentas paralelas de patas ortogonales (ρ ≈ 0) en vez de copiar una única estrategia (ρ = 1): porque copiar una estrategia en 5 cuentas deja plano el Sharpe del neto anual (0,77) y lleva el VaR al 5% a -1.238)5.

Priorizá en tu primera ola de investigación Python/NT8 tres anomalías de flujo con puerta 2× mínima (2,3–4,5 bps): gamma hedging de última media hora en ES/MES, deriva nocturna europea condicional en ES/M2K y rebalanceo 60/40 de fin de mes en ES/MES: porque poseen evidencia académica sólida en revistas de primer nivel, operan fuera de la apertura de NQ (baja correlación con tus cuatro patas actuales) y evitan las barreras prohibitivas de costos de commodities delgados y CFDs cripto5.

Rediseñá tu operativa cripto en HyroTrader hacia eventos de purga de Open Interest/liquidación y flujo ortogonalizado con ejecución Maker (puerta 2× = 11 bps), descartando FTMO Crypto CFD y Breakout para sistemas automáticos: porque FTMO CFD impone una puerta 2× de 54 bps intradía y -30%/año de swap bilateral5, Breakout carece de API documentada para bots y cobra 0,033%/día de swap bilateral20, y un t ≈ 1 en 39 meses en cripto otorga apenas 0,3% de probabilidad conjunta de pasar tu partición DESC/REP/Holdout bajo Benjamini-Hochberg al 10%5.

### 1. Mapa de reglas de props vigentes a diciembre de 2026

El sector de cuentas de fondeo cambió de fisonomía durante 2026. En futuros CME, la mayoría de los operadores competitivos migraron desde suscripciones mensuales hacia el pago único sin cuota de activación y el drawdown End-of-Day (EOD)22. Sin embargo, en paralelo se endurecieron las exclusiones geográficas en Latinoamérica, se consolidó el veto a bots no supervisados en firmas líderes y apareció el riesgo regulatorio-comercial de las tarifas profesionales de datos del CME para marzo–julio de 20271. En FX/CFD, FTMO completó en diciembre de 2025 la compra del bróker regulado OANDA (por $422 millones según Finance Magnates23) y lanzó FTMO Futures entre agosto y septiembre de 202624, mientras ajustaba su consistencia 1-Step y endurecía su cuenta Swing2. En cripto, Kraken adquirió Breakout en septiembre de 202520 y HyroTrader reconvirtió toda su línea a drawdown estático en octubre de 202628.

#### Tabla comparativa maestra de firmas vigentes (futuros, FX/CFD y cripto)

Todas las condiciones reflejan páginas oficiales o auditorías independientes fechadas entre septiembre y diciembre de 2026 [Evidencia sólida sobre reglas publicadas; verificar siempre en checkout por alta rotación comercial].

#### Encaje estructural: swing versus intradía y el filtro argentino

La separación entre swing e intradía obedece a restricciones físicas y contractuales [Evidencia sólida]. En futuros CME, los márgenes nocturnos de cámara compensadora rondan entre 1,5× y 2× los intradía, y los saltos de precio en la reapertura de las 18:00 ET o durante el fin de semana atraviesan instantáneamente cualquier drawdown trailing estrecho48. Por eso las firmas de futuros más amigables para bots en NinjaTrader 8 —LucidFlex y Tradeify Select Flex— exigen cerrar toda posición antes del cierre diario30. Las excepciones que admiten overnight y fin de semana en futuros chocan con la operativa algorítmica pura: Phidias Premium prohíbe bots desatendidos y exige una consistencia estricta del 30% en fase fondeada14; Elite Trader Funding Diamond Hands prohíbe bots sin autorización escrita14; y The5ers Futures Swing (lanzada en febrero de 2026) limita a 1 mini / 10 micros nocturnos y obliga a operar sobre la plataforma BlackArrow, incompatible con tu entorno NinjaTrader 850.

En consecuencia, conviene estructurar tu operativa en tres carriles independientes [Opinión basada en evidencia sólida]. Para el carril intradía CME (NT8 / Python), LucidFlex constituye el núcleo principal por combinar pago único sin cuota de activación, EOD sin consistencia en fase fondeada, permiso explícito de bots y cobros directos en USDT/USDC desde Argentina12; Tradeify Select Flex aporta la segunda contraparte necesaria para mitigar riesgo de firma, con la cautela de verificar su cláusula de que los bots propios deben ejecutarse en una sola firma13 (es decir, asignale a Tradeify una pata diferente de la que corres en LucidFlex, lo que además refuerza tu diversificación). FTMO Futures Growth queda como tercera alternativa sujeta a verificar residencia argentina y política explícita de bots en checkout36. Para el carril swing multi-día, Darwinex Zero ($56/mes en Futuros CME/Eurex o $50/mes en CFDs/Acciones-ETFs) actúa como vehículo estructural sin riesgo de ruina por drawdown ni horizonte forzado de 12 meses6, complementado por FundedNext Stellar 2-Step y The5ers High Stakes (verificando en FundedNext si el reset diario a las 00:00 se rige por balance puro o por max(balance, equity), dado que fuentes secundarias discrepan59, y contemplando en The5ers su bloqueo de ±2 minutos en noticias y la comisión de retiro del 3,5%53). Para el carril cripto sistemático, HyroTrader sigue siendo la opción dominante con API de Bybit y drawdown estático, siempre que la estrategia se diseñe alrededor de su tope de 2× nocional y de 5% por retiro29; BrightFunded queda como respaldo secundario si decidís correr cripto vía MT5/cTrader con comisión de 0,024%77.

#### Cambios críticos de los últimos 12 meses y mapa de cierres (2024–2026)

La dinámica de riesgo de contraparte cambió cualitativamente entre 2024 y fines de 2026 [Evidencia sólida]. Entre febrero de 2024 y fines de 2025 cerraron entre 80 y 100 prop firms (estimación de Finance Magnates Intelligence, con una tasa de cierre de 1 de cada 7 operadores en una muestra de 82 firmas analizada por Brokeree Solutions en Q4 2024), empujadas por la revocación de licencias MetaTrader por MetaQuotes y la salida de Eightcap79. Durante 2026 el epicentro se desplazó hacia firmas de futuros estranguladas por acceso a plataformas (sin acuerdos con NinjaTrader ni Tradovate) o pérdida de procesadores de pagos79. Entre los ceses documentados en 2026 figuran FundingTicks (cierre anunciado el 18 de enero tras endurecer reglas y recortar ganancias retroactivamente en diciembre de 2025)80, SeacrestFunded / ex-MyFundedFX (cierre de la unidad prop el 6 de febrero para concentrarse en corretaje CFD)79, OANDA Prop Trader (concluido el 31 de marzo tras la adquisición por FTMO)82, ATFunded (pausado indefinidamente el 6 de junio)79, Alpha Futures Premium Plan (cerrado en julio tras perder NinjaTrader/Tradovate, aunque la firma mantiene otros planes)82, Rev One Trading (agosto)79, FundedSeat (28 de septiembre, pese a reportar casi $700.000/mes en pagos, por carecer de NinjaTrader/Tradovate)79 y Nexgen ProTrader Funding (1 de octubre, por pérdida de procesamiento de tarjetas, pagando solo parte de los retiros aprobados)79. Un relevamiento independiente de Phoenix Technologies (noviembre de 2026) muestra la vulnerabilidad operativa real: 15 de 17 cierres con fecha documentada dieron exactamente 0 días de aviso previo84.

En paralelo, seis modificaciones de reglas de los últimos 12 meses alteran directamente tu decisión en diciembre de 2026 [Evidencia sólida]. Topstep eliminó el 100% sobre los primeros $10.000 el 12 de enero de 2026 (pasando a 90/10 desde el primer dólar), sufrió múltiples caídas graves de TopstepX entre diciembre de 2025 y septiembre de 2026, perdió el canal Wise en noviembre y bloqueó Combines y Resets nuevos para residentes de Argentina el 15 de diciembre de 20261. FTMO reemplazó el 12 de octubre de 2026 la Best Day Rule de su 1-Step por una consistencia del 50% sobre el beneficio neto total (incluyendo días negativos) y aplicó desde el 17 de diciembre de 2026 el endurecimiento de su 2-Step Swing (3% DLL y 10%+6% para países seleccionados)2. Apex lanzó Apex 4.0 el 1 de marzo de 2026 (pago único con límite de 30 días calendario, 6 retiros máximos y Safety Net permanente) y formalizó en su normativa verificada en octubre de 2026 el veto plano a bots y algoritmos (pese a guías previas desactualizadas)9. Lucid Trading ejecutó cuatro reestructuraciones en doce meses (90/10 en marzo, LucidDaily en julio, DLL opcional pago en agosto y topes de 10/5 cuentas por hogar en noviembre)34. HyroTrader eliminó todo drawdown trailing el 12 de octubre de 2026 y subió el piso estático del 1-Step de 6% a 8% el 5 de noviembre, manteniendo el tope de retiro del 5% con reseteo del balance28. Finalmente, CME Group emitió el aviso del 1 de diciembre de 2026 redefiniendo al usuario no profesional a partir del 1 de marzo de 2027 (con límite al 1 de julio de 2027 para distribuidores) e incorporando un cargo separado de 200/mes por los cuatro mercados) para feeds headless por API en servidor3.

### 2. Matemática de cuenta: dimensionamiento, velocidad de cobro y cuentas paralelas

Juzgar una estrategia por su Sharpe anualizado fuera de contexto conduce a decisiones erróneas dentro de una prop firm, porque una cuenta fondeada no es un fondo abierto sino un proceso de barrera absorbente asimétrico con opción de reinicio pagada [Evidencia sólida]. Modelando la curva de capital como un movimiento browniano con deriva , objetivo , drawdown máximo  y parámetro , la probabilidad exacta de aprobar un intento con piso estático frente a un trailing drawdown continuo (resultado de Taylor 1975 sobre el máximo antes de una caída de magnitud ) es:

En el límite sin ventaja (),  y . Para una cuenta estándar de 50K (, ), una estrategia sin ventaja aprueba con 40,0% de probabilidad bajo piso estático pero apenas 22,3% bajo trailing continuo —una penalización relativa del 44%—; incluso con un Sharpe simulado real de 1,0 (equivalente a SR_bt = 2,0 antes de tu recorte del 50%), la aprobación por intento cae del 76,4% al 48,9%5. El drawdown EOD ocupa un terreno intermedio favorable al ignorar fluctuaciones intradía no realizadas, siempre que las pérdidas abiertas no toquen el piso vigente ni disparen la consistencia de evaluación5.

Para trasladar esta mecánica a tu criterio exacto —cobrar el primer retiro en ≤ 12 meses con probabilidad ≥ 0,50 y neto anual positivo superior al del azar, con ventaja recortada a la mitad (SR_sim = 0,5 × SR_bt)— corrimos simulaciones Monte Carlo discretas (N = 3.000 a 10.000 trayectorias por celda) con las reglas exactas de diciembre de 2026 de LucidFlex 50K, Apex 50K (EOD e Intraday), FTMO 2-Step Swing 100K (5% vs 3% DLL) y HyroTrader 1-Step 25K5.

#### Interpretación cuantitativa: dimensionamiento, opcionalidad y sesgo de distribución

La simulación arroja tres resultados contraintuitivos que alteran la gestión de riesgo en props [Evidencia sólida]. El primero es la paradoja de la opción call: en una LucidFlex 50K (tarifa $115, reset $90, target $3.000, DD $2.000), un sistema sin ventaja y sin fricción (SR_sim = 0,0) que arriesga 18%–30% del DD por operación obtiene un neto anual esperado de +886 porque las pérdidas quedan truncadas en $90 por intento mientras cada ciclo ganador paga hasta $1.800 netos5. Recién cuando se incorpora el arrastre real de comisiones y slippage (SR_sim = -0,30), el valor esperado del ruido se aplasta en torno a cero (-131)5. Esto valida tu requisito de superar holgadamente al benchmark sin ventaja para evitar confundir convexidad contractual con alfa.

El segundo hallazgo refuta el uso indiscriminado del cushion scaling (tipo Grossman-Zhou91) durante la fase de evaluación. Cuando simulamos LucidFlex 50K (SR_bt = 2,0 recortado a SR_sim = 1,0, 30 ops/mes) escalando el riesgo por operación al 15% del colchón vivo en lugar del 15% del DD inicial, los intentos fallidos caen de 5,2 a 1,4, pero la probabilidad de cobrar en 12 meses se desploma de 67,1% a 27,5% y el neto esperado baja de +5305. Como el reset cuesta apenas 4,5% del drawdown, achicar el tamaño dentro de un pozo crea una «cuenta zombi» que consume meses intentando salir en vez de ejercer la opción de reinicio. La política óptima es usar fracción fija del DD (15%–20% del DD por trade, modulada por la raíz de operaciones diarias para que la volatilidad diaria no supere ~25–30% del DD) durante toda la evaluación, y reservar el cushion scaling moderado únicamente para la cuenta fondeada una vez bloqueado el piso en $50.1005.

El tercer resultado muestra la interacción entre la distribución de pérdidas y la consistencia. En LucidFlex (40% en evaluación, 5 días de ≥$150 en fondeada, sin límite diario si comprás DLL OFF), una distribución con sesgo positivo fuerte (skew = +1,68, típica de rupturas/tendencia) rinde peor (P_12m = 57,0%, E[Neto] = +1.582) o que una de sesgo negativo moderado (73,4%, +$1.877) a igual Sharpe5. Los días atípicos gigantes penalizan el objetivo efectivo vía la regla del 40% () mientras las rachas erosivas muerden el trailing. En cambio, en cuentas con límite diario duro sobre equity (FTMO 3% DLL o HyroTrader 4%), el sesgo negativo es letal porque una sola cola en -4σ termina la cuenta en una sesión5.

#### Autopsia cuantitativa de tus despliegues fallidos y valor de cuentas paralelas

El mismo simulador reproduce con exactitud tus dos despliegues descartados y cuantifica la brecha entre copiar una misma estrategia en varias cuentas (ρ = 1,0) frente a diversificar en K = 2, 3, 5 cuentas ortogonales (ρ = 0,0) [Evidencia sólida].

En la autopsia de IBS en FTMO Swing 100K (6 ops/mes, sesgo negativo -1,94, SR_bt = 1,2 recortado a SR_sim = 0,6), bajo las reglas clásicas de 5% DLL y 10%+5% el modelo solo alcanza P(12m) = 32,4% a 1,5% de riesgo por operación (y 49,5% forzando 2,0%, al borde del quiebre diario)5. Si el cambio del 17 de diciembre de 2026 (3% DLL y 10%+6%) alcanza tu país, la probabilidad cae a 22,4% y el neto esperado se hunde a -$1.4402. De forma general, aprobar FTMO 2-Step clásico con P(12m) ≥ 0,50 bajo ventaja a la mitad exige ≥ 10 operaciones/mes con SR_bt ≥ 1,4 (o 20 ops/mes con SR_bt ≥ 1,0)5. Por su parte, en la autopsia del combo cripto market-neutral en HyroTrader 25K, el tope fondeado de 2× nocional total (y 25% de margen) comprime una cartera 1× larga / 1× corta a una volatilidad anual efectiva de ~12%; a ese techo, un SR_bt = 1,2 solo logra P(12m) = 42,4% con mediana de 7,4 meses, y aun con SR_bt = 1,8 tarda 7,1 meses de mediana con +1.387 alcanzables a 20% de volatilidad)5. Finalmente, en Apex 50K (SR_sim = 1,0, 30 ops/mes), el vencimiento duro de 30 días obliga a arriesgar 20%–30% del DD para no expirar, y optar por Intraday trailing en lugar de EOD recorta el neto esperado anual entre 37% y 43% (de +1.207 con f_dd = 0,20) por arrastre de ganancias flotantes5.

#### Protocolo reproducible de simulación de cuenta en Python

Para auditar cualquier candidata sobre tus retornos fuera de muestra (REP/Holdout) antes de pagar una evaluación, ejecutá estos cuatro pasos:

Construí la serie de retornos simulados al 50% de la ventaja mediante r_sim = 0,5 × media(r_oos) + (r_oos − media(r_oos)), remuestreando con block bootstrap de bloques de 5 días para preservar autocorrelación y agrupamiento de volatilidad; construí también el benchmark sin ventaja (r_zero = r_oos − media(r_oos) − costo_extra).

Fijá el tamaño por operación  con  en evaluación (topado por  si existe pérdida diaria dura).

Simulá 252 días hábiles (360 días en cripto) actualizando el piso intradía (si es intraday trailing) o al cierre diario (si es EOD), aplicando el bloqueo permanente en +$100 (o $0) al llegar al umbral o al primer retiro; al quebrar, cargá el fee de reset/evaluación y reiniciá en fase 0; al fondear, retirá solo cuando se cumplan los días mínimos y quede colchón de supervivencia (p. ej., ≥ 1,1× DD antes del retiro en LucidFlex).

Corré 5.000 trayectorias para r_sim y 5.000 para r_zero; aprobá la combinación estrategia–cuenta únicamente si P(1er cobro ≤ 12m) ≥ 0,50 y E[Neto_12m(r_sim)] > max(0, E[Neto_12m(r_zero)] + 3 × SE).

### 3. Familias de estrategias con evidencia publicada, costos y vida útil

Auditamos las diez familias solicitadas separando explícitamente Evidencia sólida, Evidencia débil y Opinión (estimación prudente de Sharpe neto post-costos aplicando un recorte del 40%–60% sobre resultados académicos, en línea con McLean y Pontiff 201692). Primero fijamos la barrera exacta de tu puerta de costo 2× a diciembre de 2026 (2 × [Comisión RT + Spread medido + 2 ticks de slippage]) en todos los mercados relevantes5.

#### 3.1 Anomalías de calendario y flujos institucionales

El rebalanceo de fin de mes 60/40 (acciones vs bonos) cuenta con [Evidencia sólida]: fondos de pensión, Target Date Funds (TDFs) y gestores overlay con mandatos rígidos venden la clase ganadora y compran la rezagada hacia fin de mes (o al exceder una banda  mensual), con frecuencia mediante futuros de S&P 500 y Treasuries18. El working paper NBER w33554 (2025; seminario en Duke/CMU; https://www.nber.org/system/files/working_papers/w33554/revisions/w33554.rev0.pdf y https://people.duke.edu/~charvey/temp/Harvey_CMU_seminar.pdf) documenta sobre 2003–2022 que, cuando las acciones quedan sobreponderadas, las ventas de rebalanceo inducen una caída media de -17 bps en renta variable y una suba de +3 bps en bonos concentrada en los últimos 4 días hábiles del mes, revirtiendo casi totalmente en las dos semanas posteriores18. Esta dinámica se alinea con la evidencia de TDFs de Parker, Schoar y Sun (NBER w28028; https://www.nber.org/system/files/working_papers/w28028/w28028.pdf)96 y el ciclo de liquidez mensual (Dash for Cash: ventas en T−8 a T−4 y rebote en T−3 a T+3) de Etula, Rinne, Suominen y Vaittinen (RFS 2020; https://www.researchgate.net/publication/308617399_Dash_for_Cash_Month-End_Liquidity_Needs_and_the_Predictability_of_Stock_Returns)97. En ES/MES la puerta 2× es de 2,3–2,8 bps (superable en meses extremos), pero en ZN la puerta es 9,0 bps (los +3 bps medios no cubren costo, por lo que ZN solo sirve como señal)5. La capacidad es multimillonaria y tenés los datos en NT8, aunque el riesgo de front-running crece (varios fondos de pensión anunciaron en 2024 mover su rebalanceo a T−594) y el flujo se atenúa cuando acciones y bonos caen juntos como en 202299. Sharpe neto prudente [Opinión]: 0,55–0,85 (solo pata equity; demasiado infrecuente para fondear una cuenta sola, valiosa como satélite).

El ciclo de subastas y fin de mes en Treasuries tiene [Evidencia sólida en bonos cash, débil en futuros intradía]: Lou, Yan y Zhang (2013) documentaron retornos negativos antes de subastas del Tesoro y positivos después, y Schwarz (https://www.kristaschwarz.com/EOM.pdf) halló retornos positivos al cierre de mes en 55%–70% de los meses por rebalanceo de aseguradoras100. La puerta 2× de 9,0 bps en ZN5 restringe esta idea a swing puro en Darwinex Zero. Sharpe neto prudente [Opinión]: 0,35–0,55.

Respecto a anuncios macro programados, hay que distinguir radicalmente el pre-anuncio del post-anuncio [Evidencia sólida de decaimiento en Pre-FOMC; sólida en Post-FOMC bonos]. Lucca y Moench (JF 2015; NY Fed SR 512; https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr512.pdf) hallaron +49 bps en las 24h previas al FOMC (1994–2011, t > 4,5; SR = 0,92 en 1980–2011)102 y Hu, Pan, Wang y Zhu (https://web.mit.edu/wangj/www/pap/HuPanWangZhu19.pdf) ampliaron el patrón a NFP, ISM y GDP en regímenes de VIX alto104. Sin embargo, Kurov, Wolfe y Gilbert (FRL 2021; https://pmc.ncbi.nlm.nih.gov/articles/PMC7525326/) demostraron que el Pre-FOMC drift cayó de +49 bps a +9,2 bps en 2016–2019 (insignificante)105. En cambio, el Post-FOMC Announcement Drift en bonos del Tesoro —Brooks, Katz y Lustig (NBER w25127; https://www.nber.org/system/files/working_papers/w25127/w25127.pdf), que muestran continuación de rendimientos largos hasta 50 días tras sorpresas monetarias por flujos lentos de fondos mutuos— junto con la sensibilidad confirmada por Bauer y Swanson (2023)106, mantiene sustento económico y permite entrar 15–75 minutos después del comunicado, evitando bloqueos de ±2 minutos en props35. (El ciclo de semanas pares del FOMC de Cieslak, Morse y Vissing-Jorgensen, https://www.stern.nyu.edu/sites/default/files/assets/documents/cycle_paper_cieslak_morse_vissingjorgensen.pdf, tuvo SR ≈ 0,8108 pero conlleva alto riesgo de sobreajuste de muestra). Sharpe neto prudente [Opinión]: 0,20–0,40 (Pre-FOMC), 0,45–0,70 (Post-FOMC bonos/FX, solo 8 eventos/año).

En vencimientos de opciones (OpEx y 0DTE) existe [Evidencia sólida en mecanismo de flujo, moderada en alfa direccional neta]: la caída del delta de dealers hacia el tercer viernes mensual genera deriva overnight previa al OpEx109 y las opciones 0DTE superan ya la mitad del volumen en SPX110. Sin embargo, el estudio del Cboe (enero de 2025; https://cdn.cboe.com/resources/education/research_publications/gammasqueezes.pdf) advierte que en promedio los market makers operan long gamma en 0DTE (reduciendo la volatilidad), y solo amplifican la tendencia cuando el precio los empuja a short gamma111. Su traducción operable en futuros se analiza en la sección 3.7.

#### 3.2 Carry y valor en futuros y FX

Koijen, Moskowitz, Pedersen y Vrugt (JFE 2018; https://spinup-000d1a-wp-offload-media.s3.amazonaws.com/faculty/wp-content/uploads/sites/3/2019/04/Carry.pdf) y Asness, Moskowitz y Pedersen (JF 2013) consolidaron el carry y el valor multi-activo [Evidencia sólida histórica; evidencia sólida de decaimiento reciente en FX puro]112. No obstante, la evidencia contraria en divisas es severa: en el siglo 1900–2012 el carry FX rindió solo SR = 0,2–0,4, padece colas izquierdas sincronizadas con caídas bursátiles (repetidas en el desarme del yen carry de agosto de 2024), y una literatura reciente de replicación en divisas (reseñada en https://paperswithbacktest.com/strategies/carry-trade-strategy) reporta caídas del Sharpe out-of-sample promedio desde +0,39 a -0,32 post-publicación115. Además, Sarno et al. (https://www.wu.ac.at/fileadmin/wu/d/ri/isk/VSFX_2022/Paper/Session_V_2a_Sarno_Currency_Risk_Premia_Redux_0629.pdf) confirman que el factor Valor FX ofrece un Sharpe diminuto frente a Carry y Momentum116. En prop firms CFD, los swaps OTC suelen llevar markups que devoran el diferencial de tasas48 y un solo desarme de carry viola el 3%–5% diario. Solo resulta defensible combinar carry con momentum sobre futuros CME (6A, 6B, 6C, 6E, 6J, 6M, 6N, 6S) más bonos y commodities dentro de Darwinex Zero Futures (necesitarías descargar tasas cortas FRED o curvas de futuros). Sharpe neto prudente [Opinión]: 0,25–0,45 (FX carry puro), 0,50–0,70 (carry multi-activo + tendencia).

#### 3.3 Momentum y tendencia de series de tiempo diversificada (TSMOM)

Moskowitz, Ooi y Pedersen (JFE 2012) mostraron que el retorno de 1 a 12 meses predice el mes siguiente en ~55–58 futuros, mientras Baltas y Kosowski optimizaron la señal mediante pendiente lineal y estimador de volatilidad Yang-Zhang en frecuencia semanal/mensual, hallando reversión a escala diaria [Evidencia sólida en cartera diversificada, con debate metodológico serio]118. Las críticas obligan a moderar expectativas: Kim, Tse y Wald (JFM 2016) mostraron que el volatility scaling explica gran parte del desempeño119; Huang, Li, Wang y Zhou (JFE 2020; https://ink.library.smu.edu.sg/context/lkcsb_research/article/7520/viewcontent/Time_series_momentum_JFE_sv.pdf) hallaron evidencia débil activo por activo119; y Zakamulin y Giner (2020; https://www.researchgate.net/publication/341597627_Time_Series_Momentum_in_the_US_Stock_Market_Empirical_Evidence_and_Theoretical_Implications) probaron que en 5 a 10 años la probabilidad de batir al buy-and-hold es inferior al 60%122. Frente a tus descartes (indicadores intradía en CME) y tus patas actuales, TSMOM multi-activo (12–16 mercados simétricos long/short: bonos, energía, metales, granos, divisas e índices) aporta convexidad positiva en crisis (correlación negativa con IBS y con tu núcleo swing internacional) con costos mínimos (<10 bps/año en futuros)112. Encaja mal en props con consistencia y reloj de 12 meses, y muy bien en Darwinex Zero Futures (requiere construir series continuas ajustadas por roll desde NT8/Dukascopy). Sharpe neto prudente [Opinión]: 0,50–0,75 en ≥ 12 mercados.

#### 3.4 Reversión de corto plazo en índices distinta del IBS

Dado que ya operás IBS swing y descartaste reversión a VWAP con bandas, dos mecanismos con base revisada por pares se diferencian genuinamente [Evidencia sólida en mecanismo; costos críticos]. El primero es el Overnight Drift en apertura europea condicional a desequilibrio vendedor al cierre US: Boyarchenko, Larsen y Whelan (RFS 2023; NY Fed SR 917; https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf) demuestran retornos altamente significativos (p = 1,1 × 10⁻¹²) en futuros S&P 500 entre 02:00 y 03:00 ET (04:00–05:00 ET en las 3 semanas de DST asincrónico US/Europa) por riesgo de inventario asimétrico de dealers con restricciones VaR tras ventas en la última hora US (15:15–16:15 ET)16. El propio estudio advierte que la regla incondicional cae de SR = 1,1 bruto a -0,5 neto tras spread (y de 1,3 a 0,3 en 01:30–03:30 ET)16. Por ello solo tiene sentido condicional a venta fuerte en la última hora US, con la gran ventaja operativa de ejecutarse 100% intradía dentro de la sesión Globex (01:30–03:30 ET), totalmente apta para LucidFlex y Tradeify. El segundo mecanismo es la reversión de liquidez condicionada al VIX (Nagel, RFS 2012; https://www.nber.org/system/files/working_papers/w17653/w17653.pdf) y la reversión overnight-intraday por desarme de arbitrajistas al cierre US (Lou, Polk y Skouras 2019; Bogousslavsky 2021; https://academicweb.nd.edu/~zda/EOD.pdf)124. Requiere filtro duro de pánico (VIX < 45127) porque las ventas sistémicas encadenan varias sesiones bajistas. Tenés los datos en NT8 (ES, RTY) más VIX diario de Cboe. Sharpe neto prudente [Opinión]: 0,55–0,85 (apertura europea condicional), 0,40–0,65 (reversión gap condicionada al VIX).

#### 3.5 Estacionalidad y estructura temporal en materias primas

Aunque Keloharju, Linnainmaa y Nyberg (JF 2016; https://ideas.repec.org/a/bla/jfinan/v71y2016i4p1557-1590.html) documentaron estacionalidades de mismo mes calendario128, la evidencia reciente muestra un deterioro profundo de la estacionalidad calendario pura en commodities [Evidencia sólida de decaimiento]. Li et al. (2024) hallaron sobre 26 commodities (1970–2023) un debilitamiento claro en años recientes130; un preprint de septiembre de 2026 (https://arxiv.org/html/2609.12227) obtuvo Sharpes fuera de muestra de apenas 0,09 a 0,24130; y un estudio empírico publicado por Tradeify (2006–2025, contratos ajustados por roll) mostró que la estacionalidad de gas natural abril–octubre (+22,29% en gráficos sin ajustar) desaparece al mantener contratos reales (-1,06%, t = -0,12), igual que maíz julio–octubre (-0,35%, t = -0,09), sobreviviendo solo ventanas puntuales como Heating Oil abril–octubre (t = 2,27) y Oro Q1 (17 de 20 años al alza)131.

Lo que sí conserva [Evidencia sólida] es el Carry / Estructura Temporal (Basis y Relative Basis) combinado con Momentum: Gorton, Hayashi y Rouwenhorst (NBER w13249; https://www.nber.org/system/files/working_papers/w13249/w13249.pdf), Fuertes et al. (https://www.bayes.citystgeorges.ac.uk/__data/assets/pdf_file/0017/251702/No.-34-Fuertes_Commodity-Strategies.pdf, retorno long-short triple-screen 7,39%/año) y un working paper de Dong Lou y coautores en LSE (https://personal.lse.ac.uk/loud/RelativeBasis.pdf), quienes muestran que el Relative Basis (basis cercano menos basis lejano) aísla el convenience yield ligado a inventarios físicos132. La puerta 2× es razonable en GC (2,1 bps), HO (3,3 bps), HG (7,1 bps) y CL (8,4 bps), pero prohibitiva en ZC maíz (38,0 bps)5. Encaja únicamente en Darwinex Zero Futures y requiere descargar curvas F1, F2, F3. Sharpe neto prudente [Opinión]: 0,10–0,25 (estacionalidad calendario — descartar), 0,55–0,85 (Relative Basis + Momentum en ≥ 8 commodities).

#### 3.6 Volatilidad: prima de riesgo y estructura temporal en props

La prima de riesgo de varianza (VRP) en futuros VIX posee [Evidencia sólida] (Eraker y Wu 2017; datos en QFE 2017, https://www.aimspress.com/article/doi/10.3934/QFE.2017.3.288?viewType=HTML, muestran media diaria de -0,1365% en STVIX; una replicación en arXiv de Simon y Campasano 2014, https://arxiv.org/pdf/2207.04887, reporta SR = 1,01 vendiendo futuros VIX con convergencia esperada > 0,10 puntos, pero con drawdown máximo de -67%)135. Por el contrario, los portafolios gestionados por volatilidad de Moreira y Muir (JF 2017) tienen [Evidencia débil fuera de muestra]: Cederburg, O'Doherty, Wang y Yan (JFE 2020; https://ideas.repec.org/a/eee/jfinec/v138y2020i1p95-117.html) refutaron su viabilidad en tiempo real, y una replicación independiente de código abierto hasta agosto de 2026 (https://www.carlohofer.com/volatility-managed-portfolios/dashboard/) confirmó que 0 de 6 factores de French mejoraron significativamente al original en los 136 meses posteriores (2015–2026)138.

Para prop firms, el obstáculo es instrumental [Evidencia sólida]: las props de futuros CME (Lucid, Tradeify, Topstep, FTMO Futures) no listan futuros CFE de VIX (VX/VXM)141. Darwinex Zero solo cubre futuros CME y Eurex más acciones/ETFs de EE. UU. (los futuros CBOE aparecen en la integración de bróker real Darwinex-IBKR con capital propio, sujeta además a elegibilidad DARWIN)63, y no verificamos disponibilidad operable de CFD de VIX con costos razonables en FTMO ni The5ers. El uso óptimo y sin cola catastrófica es emplear VIX y VIX/VIX3M (datos gratis de Cboe) como filtro de régimen sobre índices (ES/NQ), en vez de vender volatilidad desnuda en una prop. Sharpe neto prudente [Opinión]: 0,50–0,80 (short VIX filtrado con riesgo de cola extremo); +0,15–0,25 como filtro sobre índices.

#### 3.7 Microestructura de minutos a horas en futuros líquidos

Conviene separar tajantemente dos horizontes [Evidencia sólida]. Primero, el Order Flow Imbalance (OFI) puro de libro (Cont, Kukanov y Stoikov 2014; Cont, Cucuringu y Zhang https://arxiv.org/html/2112.13213v4; Kolm, Turiel y Westray, Math Finance 2023 https://ideas.repec.org/a/bla/mathfi/v33y2023i4p1044-1081.html) explica 50%–65% de los cambios contemporáneos, pero Kolm et al. demuestran que el alfa predictivo alcanza su pico a los ~2 cambios de precio (segundos) y decae enseguida145. Con prohibiciones de micro-scalping (<5–10s en Lucid y Tradeify13) y puerta 2× de 2,3 bps en ES, el OFI sirve como filtro de ejecución, no como señal autónoma.

Segundo, el Market Intraday Momentum por Gamma Hedging en la última media hora (15:30–16:00 ET) tiene [Evidencia sólida] y encaje perfecto: Baltussen, Da, Lammers y Martens (JFE 2021; https://academicweb.nd.edu/~zda/intramom.pdf) demostraron en más de 60 futuros (1974–2020) que el retorno acumulado hasta las 15:30 ET predice la última media hora debido a cobertura inelástica de dealers con gamma negativa (NGE) y rebalanceo de ETFs apalancados17. Estudios recientes (2024–2025; https://portal.northernfinanceassociation.org/viewp.php?n=2240183764) precisan que la aceleración ocurre al perforarse el Gamma-Theta Breakeven Range (GTBR), aproximable cuando el movimiento intradía excede la volatilidad diaria esperada149. Cierra a las 15:59 ET (45 minutos antes del corte de LucidFlex), posee puerta 2× de 2,30 bps en ES y 0,89 bps en NQ5, usa tus datos NT8 y es ortogonal a tu apertura de NQ. En cambio, los flujos de CME Trade-at-Settlement (TAS) en CL y GC (Pirrong, JFM 2023 https://www.bauer.uh.edu/spirrong/TAS_Manipulation.pdf; Quantitative Brokers 2019 https://static1.squarespace.com/static/5df018ec4c9d61288094246c/t/5e861a257bff26175a54cec6/1585846824053/QB+_+Trade+At+Settlement.pdf) presentan [Evidencia débil para retail]: el desequilibrio TAS en energía se redujo desde 2016151, exige datos de libro CLT/GCT y concentra riesgo de slippage extremo en 2 minutos (CL puerta 2× = 8,4 bps5). Sharpe neto prudente [Opinión]: 0,75–1,15 (gamma hedging 15:30–16:00 condicional; 8–14 señales/mes).

#### 3.8 Sesiones asiática y europea

Krohn, Mueller y Whelan (Journal of Finance, febrero de 2024; https://www.oar-rao.bank-banque-canada.ca/record/4983, paquete reproducible de 1,6 GB en https://www.oar-rao.bank-banque-canada.ca/record/711) demostraron en 21 años sobre las 9 divisas principales que el USD se aprecia antes de los fixings de Tokio (09:55 JST), Frankfurt/ECB (14:15 CET) y Londres (16:00 GMT/BST) y revierte después, trazando una «W» intradía por intermediación de inventario de dealers152, ampliando a Breedon y Ranaldo (JMCB 2013; https://econpapers.repec.org/RePEc:wly:jmoncb:v:45:y:2013:i:5:p:953-965)155. [Evidencia sólida en mecanismo; evidencia débil si se opera sin filtro]: el movimiento medio incondicional es solo ~2 bps antes y después del fix, y los autores muestran que el comercio incondicional arroja retornos netos negativos tras costos de cliente152 (la puerta 2× en EURUSD FTMO es 3,8 bps y en 6E es 3,4 bps5). La única variante defendible es condicional: concentrarse en días de fin de mes (rebalanceo de coberturas de renta variable internacional, Melvin y Prins 2015156) o de alta volatilidad + apreciación fuerte del USD pre-fix en el London 4 PM Fix sobre una cesta G6. A diferencia del Gotobi en USDJPY descartado, no depende del calendario japonés ni de Tokio. Por otro lado, el London PM Gold Fix (Caminschi y Heaney, JFM 2014; https://ideas.repec.org/a/wly/jfutmk/v34y2014i11p1003-1039.html) posee [Evidencia débil post-2015] porque la reforma electrónica de la LBMA (ICE Benchmark) eliminó la antigua llamada telefónica con filtraciones157. Sharpe neto prudente [Opinión]: < 0 incondicional; 0,50–0,80 post-London Fix condicional (15–25 ops/mes en cesta G6, datos JForex).

#### 3.9 Cripto: basis, funding, liquidaciones, flujo y momentum transversal

La microestructura cripto de 2026 invalida varios supuestos de 2021–2024 [Evidencia sólida]. Aunque He, Manela, Ross y von Wachter (https://arxiv.org/html/2212.06888v7) formalizaron los desvíos persistentes perp-spot159, datos de Talos (2026) revelan que el funding de BTC y el basis a 30 días —que rendían 20%–40% anualizado a inicios de 2024— se comprimieron a 3%–5% anualizado en 2026 (llegando a negativo en Q2 2026) por la entrada masiva de capital delta-neutral161; además, HyroTrader prohíbe operar spot66. En momentum, Liu, Tsyvinski y Wu (JF 2022; https://ideas.repec.org/a/bla/jfinan/v77y2022i2p1133-1177.html) documentaron un factor de 1 a 4 semanas en 2014–2018163, pero un trabajo del ACFR (https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf) muestra que el momentum cross-sectional puro es frágil tras liquidez y costos (5 de 21 carteras sufrieron liquidación por rebotes violentos de perdedores), favoreciendo el time-series momentum en monedas líquidas165.

Dos frentes mantienen potencial genuino con [Evidencia moderada]. Primero, el flujo de órdenes neto internacional ortogonalizado a retornos rezagados: un working paper de EFMA 2025 (noviembre de 2024; http://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2025-Greece/papers/OrderFlowpaper.pdf) halló que, controlando por la fuerte reversión diaria de precios (t = -10,63), el flujo neto comprador-vendedor predice retornos diarios (t = 5,54) y entrega alfa semanal de 1,44% (SR = 1,68, t = 2,02) sobre el modelo de 3 factores166. Segundo, la reversión reactiva post-cascada de liquidación: los episodios del 10–11 de octubre de 2025 ($19.000M liquidados, correlaciones saltando de 0,55 a 0,89167) y del 29 de octubre al 21 de noviembre de 2026 (tras el ataque a hot-wallets de Binance reportado por Finance Magnates y prensa financiera, con BTC cayendo hacia $55.000 y $2.400M liquidados antes de rebotar el mismo día168) confirman la mecánica endógena del apalancamiento. Garcia Seuma (arXiv agosto de 2026; https://arxiv.org/html/2608.03616v1) auditó 7 cascadas (2022–2025) y mostró que ningún indicador previo anticipa su severidad, pero durante el colapso el impacto de precio se multiplica 3,2×–9,1× y el Open Interest cae 25%–70%170. Esto habilita entradas reactivas Maker tras purgas confirmadas de OI, distintas del fade de euforia o el funding horario descartados. Sharpe neto prudente [Opinión]: 0,60–1,00 (flujo ortogonalizado Maker), 0,70–1,10 (post-purga OI Maker, con cola severa ante segundas olas).

#### 3.10 Mercados nuevos fuera de tu dataset actual

#### Síntesis comparativa de las diez familias auditadas

### 4. Cripto en prop firms: costos reales, encaje corto y potencia estadística en 39 meses

El segmento cripto en props a fines de 2026 está dominado por cuatro nombres —HyroTrader, Breakout (Kraken), Crypto Fund Trader (CFT) y BrightFunded— junto con operadores jóvenes con API como Propr y My Funded Perps sin historial prolongado todavía20. Al cruzar tarifas reales, financiamiento y permisos de automatización, la selección se estrecha drásticamente [Evidencia sólida].

HyroTrader (Bybit demo API / BloFin / Hyro) aplica tarifas VIP0 reales de Bybit (0,020% Maker / 0,055% Taker por lado = 4 bps Maker o 11 bps Taker por viaje redondo) más el funding nativo cada 8 horas66. Sumando spread y slippage, la puerta 2× resulta 11,0 bps en Maker sobre BTC/ETH, 28,6 bps en Taker sobre BTC/ETH y 41,0 bps en Taker sobre altcoins top-305. Operativamente exige diseñar alrededor de tres restricciones: tope del 5% por retiro con reseteo del balance (el excedente se pierde), tope fondeado de 25% de margen / 2× nocional (5% máx. en monedas <$100M) y una regla en Bybit demo API según la cual las ganancias de fills «imposibles en mercado real» pueden recortarse al 40%29. Breakout (Kraken Prop) cuenta con el respaldo más sólido —Kraken opera incluso registrada como PSAV ante la CNV en Argentina190— y carece de consistencia, pero no documenta API para bots (opera solo en terminal propia) y cobra 0,04%/lado más un swap bilateral de 0,033%/día cada 4 horas (12,05%/año), llevando la puerta 2× a 25,0 bps intradía y 44,8 bps a 3 días5. Crypto Fund Trader (CFT) ofrece tarifas competitivas (0,0325%/lado) y admite EAs en Bybit/MT5, pero acumula riesgo inaceptable de contraparte: figura en la lista de advertencias pública de la FINMA desde el 23 de agosto de 2024, redacta los pagos como «becas» discrecionales, impone tope de $10.000/día o trade y varios análisis reportan un 5% de comisión en retiros cripto71. FTMO Crypto CFD queda descartada por costos (54 bps puerta 2× intradía y 103 bps a 3 días por su swap bilateral de -30%/año5).

Para encajar en HyroTrader, una estrategia cripto de horizonte corto debe cumplir tres requisitos simultáneos: generar un movimiento bruto esperado ≥ 20–35 bps por operación (superando 11 bps Maker y absorbiendo stops Taker), mantener volatilidad anualizada de 18%–25% dentro del tope 2× nocional (lo que requiere sesgo direccional neto o episodios de alta convicción, no un market-neutral amortiguado a 12% vol5), y operar horizontes de horas a 2–3 días mediante ejecución Maker (reversión post-purga de OI, flujo ortogonalizado direccional o rupturas de compresión de volatilidad en top-15 líquidos).

#### Análisis de potencia estadística en 39 meses: la trampa de t ≈ 1

Tu consulta sobre cuántos eventos mensuales se necesitan para confirmar una ventaja con t ≈ 1 en 39 meses (3,25 años) expone un cuello de botella estadístico severo [Evidencia sólida]. Para  eventos independientes con Sharpe por operación , el valor esperado del estadístico  y la frecuencia mensual requerida  ajustada por asimetría (), curtosis () y autocorrelación () según Lo (2002) y Mertens (2002) satisfacen:

Despejando  sobre datos cripto, un t ≈ 1,0 en 39 meses no confirma ventaja alguna: equivale a un Sharpe anualizado de solo 0,555 (0,277 recortado a la mitad) y tiene un p-valor bilateral de 0,3175. Para un efecto realista neto de d = 0,08 por trade (p. ej., media +0,20% y desvío 2,5%), llegar a t = 1,0 pide apenas 4,0 eventos/mes en normalidad (4,6–5,8/mes con colas pesadas cripto, M_NN = 1,16×–1,45×), pero superar Benjamini-Hochberg al 10% en una familia de M = 10 pruebas (t_crit = 2,58 bilateral) exige 26,7 eventos/mes en normalidad y 30,8–38,6 eventos independientes/mes con colas pesadas5. Si el efecto por trade baja a d = 0,05, t = 1,0 pide 10,3/mes, mientras que BH al 10% (M = 10) salta a 68,1/mes en normalidad y 79–99 eventos independientes/mes con colas pesadas5. Peor aún: al dividir los 39 meses en tres particiones (DESC 18m / REP 11m / Holdout 10m), pasar BH al 10% (M = 10) solo en DESC exige un Sharpe observado de 2,10 (2,52 si M = 50)5.

La conclusión operativa es inequívoca [Evidencia sólida]: con una ventana de solo 39 meses dividida en tres bloques, tu protocolo DESC/REP/Holdout + BH al 10% únicamente alcanza potencia útil si (1) pre-registrás familias muy compactas (M ≤ 5 hipótesis económicas, evitando barridos de 50–100 celdas), (2) trabajás con ≥ 25–35 eventos independientes/mes sobre una cesta de 15–25 perpetuos líquidos (recordando que la correlación cripto de 0,55–0,89167 reduce el número efectivo de apuestas simultáneas a ~3–5 por día), y (3) extendés el historial hacia 2020–2022 en los perpetuos principales (BTC, ETH, SOL, BNB, XRP, ADA, DOGE, LINK) para duplicar la serie a 72–84 meses antes de partirla.

### 5. Diez ideas ranqueadas con especificación pre-registrable

Cada candidata aporta un mecanismo económico independiente de tus cuatro patas vigentes —(A) NQ intradía apertura/ATR/Z, (B) IBS swing índices, (C) combo cripto 1D/4H neutral y (D) núcleo swing ETFs/futuros internacional—, evita repetir tus estrategias descartadas y fija pruebas iniciales medibles antes de tocar el Holdout.

#### 1. Momentum de última media hora por gamma hedging de dealers en ES/MES [Evidencia sólida]

Especificación pre-registrable: Universo ES/MES (réplica en RTY/M2K) usando velas M1 de NT8 y serie diaria de VIX (Cboe). Se calcula el retorno acumulado desde el cierre RTH previo (16:00 ET) hasta las 15:29 ET (r_día) y la volatilidad diaria EWMA de 20 días (σ_20); se activa dirección sign(r_día) únicamente si |r_día| > 1,0 × σ_20 (proxy del quiebre del rango breakeven gamma-theta149) y el VIX previo supera su mediana móvil de 252 días (mayor propensión a gamma negativa de dealers17). Entrada agresiva a las 15:30:00 ET, salida fija a las 15:59:00 ET o stop duro en 0,5 × σ_20, con riesgo fijo del 15% del DD en evaluación (vol-scaled por σ_20).

Primer filtro, descarte y encaje: Medir primero el retorno bruto medio 15:30–15:59 ET en días activados y el spread exacto en esos minutos frente a la puerta 2× de 2,30 bps (ES) o 2,77 bps (MES)5. Descartar en DESC si el bruto medio es < 4,5 bps, si no supera BH al 10% (M ≤ 4 umbrales de |r|/σ), o si el signo se invierte en 2023–2026 por dominancia long gamma de 0DTE111. Vehículo óptimo: LucidFlex / Tradeify Select Flex. Correlación esperada: 0,05–0,15 con pata A (distinta ventana horaria y activo), ≈ 0 con B, C y D.

#### 2. Deriva nocturna de apertura europea en ES/M2K condicional a desequilibrio vendedor al cierre US [Evidencia sólida]

Especificación pre-registrable: Universo ES/MES y RTY/M2K sobre datos M1 Globex 23h en NT8. Se calcula el retorno de la última hora RTH US (15:00–16:00 ET, r_LH) y se activa posición solo larga si r_LH < -0,5 × σ_LH (venta concentrada que deja a los dealers largos al cierre16) y la sesión no registra colapso extremo (r_día > -3,5%). Entrada a las 01:30 ET (desplazando +1h en las 3 semanas de DST asincrónico US/Europa123), salida a las 03:30 ET o stop en 1,2 × ATR_2h, arriesgando 15% del DD. A diferencia del IBS descartado en LucidFlex, opera 100% intradía en ETH sin cruzar el cierre de las 16:45 ET y explota la presión de última hora más la apertura europea en vez del cierre en mínimo diario.

Primer filtro, descarte y encaje: Medir primero el spread real de Globex a las 01:30 y 03:30 ET (suele duplicar al spread RTH) y contrastar el retorno bruto medio frente a la puerta 2× ETH (estimada en 3,5–5,0 bps en ES y 6–8 bps en M2K). Descartar si la diferencia entre días filtrados y neutros es < 6 bps brutos en DESC o si desaparece en 2022–2026 tras el lanzamiento de los ETFs NightShares16. Vehículo óptimo: LucidFlex / Tradeify Select Flex. Correlación esperada: 0,0–0,10 con A, 0,15–0,25 con B, ≈ 0 con C y D.

#### 3. Rebalanceo institucional 60/40 de fin de mes en ES/MES (solo pata equity en extremos) [Evidencia sólida]

Especificación pre-registrable: Universo ES/MES (usando ZN únicamente para la señal) con series diarias/M1 de NT8. Se simula un portafolio 60% ES / 40% ZN reajustado el último día hábil del mes anterior; al cierre de T−5 se mide la desviación de peso w_eq − 0,6018. Si supera +0,012 (+1,2 pp), señal corta en ES; si es inferior a -0,012, señal larga en ES. Entrada a la apertura RTH de T−4 (o cierre T−5 en swing), salida al cierre RTH de T−1 con stop de emergencia en 2,0 × ATR_20d (o partición en 4 sesiones RTH intradía sin overnight si se corre como módulo satélite en LucidFlex). Riesgo 0,75% por evento en CFD/Darwinex o 12% del DD en futuros.

Primer filtro, descarte y encaje: Medir primero el retorno bruto acumulado T−4 a T−1 en meses extremos (~6–8 eventos/año) frente a la puerta 2× de ES (2,30 bps swing; 9,2 bps en 4 tramos intradía5) y chequear si el impacto se adelantó a T−5/T−2 en 2021–202694. Descartar si el bruto medio en meses extremos es < 25 bps en DESC o si depende de un único episodio. Vehículo óptimo: Darwinex Zero / FundedNext Stellar (o módulo overlay en LucidFlex). Correlación esperada: -0,10 a +0,05 con A, B, C y D.

#### 4. Reversión post-purga de Open Interest y cascada de liquidación en cripto perpetuos (Maker) [Evidencia moderada]

Especificación pre-registrable: Universo restringido a los 12 perpetuos USDT más líquidos en Bybit/Binance (BTC, ETH, SOL, BNB, XRP, DOGE, ADA, AVAX, LINK, SUI, LTC, DOT, cumpliendo el límite low-cap <$100M de HyroTrader29). Señal sobre velas M15/1H + Open Interest histórico: caída brusca (r_4h < -2,5 × σ_4h) simultánea a una purga mecánica de Open Interest (ΔOI_4h < -6%) y confirmación de estabilización (vela M15 cerrando sobre el mínimo previo con Taker Buy Ratio > 0,45)168. Solo largo tras purga de longs (la rama corta se testea aparte). Entrada escalonada con orden límite post-only Maker en el bid (timeout 30 min), salida a las 12h o take profit límite en +1,5 × ATR_4h, con stop duro siempre colocado al abrir en -1,5 × ATR_4h; riesgo 0,8% por evento y nocional agregado máximo 1,8× (bajo el límite 2× de HyroTrader29). Se distingue del fade de euforia descartado porque exige desapalancamiento forzado verificado en OI y opera Maker (puerta 2× = 11 bps vs 29–41 bps Taker5).

Primer filtro, descarte y encaje: Medir primero la tasa de llenado realista de órdenes Maker y el retorno bruto en eventos con ΔOI < -6% contra 11–18 bps de puerta 2× Maker. Descartar si genera < 15 eventos/mes en la cesta (baja potencia), si las segundas olas de liquidación (octubre 2025, octubre–noviembre 2026) inflan la pérdida media de stops más de 3× el riesgo planificado, o si falla en 2024–2026. Vehículo óptimo: HyroTrader 1-Step/2-Step (Bybit API). Correlación esperada: ≈ 0 con A, B y D; < 0,25 con C.

#### 5. Reversión condicional post-London Fix (16:00 GMT/BST) en cesta FX G6 [Evidencia sólida en mecanismo; condicional por costos]

Especificación pre-registrable: Universo de 6 mayores contra USD (EURUSD, GBPUSD, AUDUSD, USDCAD, USDCHF, USDJPY) sobre datos M1 bid/ask de JForex/Dukascopy. Se activa únicamente en los últimos 2 días hábiles del mes o cuando el dólar se apreció > 0,5 × ATR_día entre las 13:00 y 15:55 hora Londres152. Se toma posición corta en USD (larga en los 2 pares extranjeros con mayor caída pre-fix) entrando a las 16:01 hora Londres (1 minuto después de la ventana oficial de cálculo de 5 minutos152) y saliendo a las 17:30 hora Londres o por stop en 0,8 × ATR_2h, arriesgando 0,5% total combinado (0,25%/par). Se excluyen días con noticias US restringidas en la ventana 11:00–12:30 ET en cuentas Standard/High Stakes. A diferencia del Gotobi USDJPY descartado, explota el WM/Refinitiv London 4 PM Fix global sobre una cesta G6 filtrada por estrés/fin de mes.

Primer filtro, descarte y encaje: Medir primero el spread bid/ask efectivo a las 16:01 y 17:30 hora Londres y el bruto medio de días filtrados contra la puerta 2× (3,8 bps en FTMO EURUSD5). Descartar si el bruto medio filtrado es < 6 bps o si la diferencia frente a días no filtrados no es positiva y significativa en DESC (2015–2021) y REP (2022–2024). Vehículo óptimo: FTMO 2-Step Standard / FundedNext Stellar / The5ers High Stakes. Correlación esperada: ≈ 0 con A, B, C y D.

#### 6. TSMOM multi-activo diversificado con pendiente lineal y estimador Yang-Zhang [Evidencia sólida en cartera]

Especificación pre-registrable: Universo de 12–16 mercados de baja correlación (ES, NQ, ZN, ZB, 6E, 6J, 6A, GC, HG, CL, HO, ZC, ZS) sobre series diarias continuas ajustadas por roll (NT8/Dukascopy). Señal basada en la pendiente de regresión lineal normalizada por volatilidad de rango Yang-Zhang en 3 horizontes fijos (1, 3 y 12 meses), promediados con compresión no lineal tanh(z) para limitar concentración en extremos118. Rebalanceo semanal (viernes cierre o lunes apertura) con zona muerta del 15% para ahorrar rotación; tamaño por paridad inversa a volatilidad apuntando a 10% de volatilidad anualizada de cartera (alineado al 6,5% VaR mensual de Darwinex8).

Primer filtro, descarte y encaje: Medir primero rotación anual, costos de roll (en futuros CME no existe swap OTC192) y correlación mensual real contra tu pata D. Descartar si la correlación con tu pata D supera 0,35 o si el Sharpe neto en REP (2020–2024) cae debajo de 0,40. Vehículo óptimo: Darwinex Zero Futures ($56/mes, sin límites de drawdown ni consistencia6). Correlación esperada: ≈ 0 con A, -0,20 a 0,0 con B en caídas, < 0,25 con C y D.

#### 7. Flujo agresor cripto (CVD) ortogonalizado a retornos rezagados con filtro de tendencia (Maker) [Evidencia moderada — WP 2024/2025]

Especificación pre-registrable: Universo de top 20–25 perpetuos USDT líquidos en Binance/Bybit (capitalización >50M) usando klines de Binance con el campo gratuito taker_buy_base_asset_volume. A las 00:00 UTC se calcula el flujo agresor neto de 24h ((TakerBuy − TakerSell) / TotalVol), se regresa transversalmente contra el retorno previo de 24h y se extrae el residuo ortogonalizado166. Se compra el quintil superior de flujo residual y se vende el inferior con sesgo neto 70/30 en dirección de la tendencia 14d de BTC (para alcanzar ~18%–22% de volatilidad anual bajo el tope 2× nocional5). Rebalanceo cada 24h o 48h con órdenes límite Maker escalonadas entre 00:00 y 01:00 UTC; pesos inversos a ATR 14d con exposición bruta máxima 1,8×. Se diferencia de tu pata C y de tus descartes al aislar flujo agresor informado del ruido de reversión de precios166.

Primer filtro, descarte y encaje: Medir primero el retorno bruto 24–48h en Binance 2021–2026 frente a la puerta 2× Maker en altcoins (18–22 bps RT) y la correlación diaria contra tu pata C. Descartar si la correlación con C supera 0,40, si el Sharpe neto tras Maker 0,02%/lado, slippage y funding real es < 0,80 en DESC (2021–2023) o si decae en REP (2024–2025). Vehículo óptimo: HyroTrader (Bybit API). Correlación esperada: ≈ 0 con A, B y D; 0,20–0,35 con C.

#### 8. Post-FOMC Announcement Drift en Treasuries (ZN/ZB) y Euro FX (6E/EURUSD) [Evidencia sólida, baja frecuencia]

Especificación pre-registrable: Universo ZN (o ZB) y 6E/EURUSD usando M5 de NT8 y calendario oficial de comunicados FOMC. Se mide la sorpresa monetaria observando la variación de ZN entre 13:50 y 14:20 ET (sin operar durante la noticia). Si |ΔP_ZN| > 0,75 × σ_FOMC, se entra a las 15:15 ET (tras la conferencia de prensa, completamente fuera de los bloqueos de ±2 minutos de The5ers/FTMO35) en la dirección de la sorpresa en ZN y en la dirección coherente de diferencial de tasas en 6E/EURUSD106. Salida al cierre de T+10 (dos semanas) o stop en 2,0 × ATR_20d, arriesgando 0,75% por evento.

Primer filtro, descarte y encaje: Medir primero el retorno bruto de 15:15 ET a T+10 en los ~64 FOMCs de 2018–2026 contra la puerta 2× (ZN = 9,0 bps, 6E = 3,4 bps5). Descartar si la continuación post-conferencia es nula o negativa en el ciclo de tasas 2022–2026. Vehículo óptimo: Darwinex Zero Futures o módulo satélite en The5ers High Stakes / FundedNext Stellar (8 eventos/año no alcanzan para cobrar solos). Correlación esperada: ≈ 0 con A, B, C y D.

#### 9. Relative Basis + Momentum en cesta de commodities CME [Evidencia sólida]

Especificación pre-registrable: Universo de 8–10 futuros físicos líquidos de CME (CL, HO, RB, GC, SI, HG, ZC, ZS, ZW, LE, excluyendo NG). Mensualmente se calcula el Relative Basis anualizado (Basis(F1/F2) − Basis(F2/F3))134, combinado 50/50 por ranking transversal con momentum de 12 meses excluyendo el último mes (MOM 12-1)133. Se compran los 3 contratos de mayor puntaje y se venden los 3 inferiores, rebalanceando el primer día hábil del mes (fuera de la ventana de roll GSCI de los días hábiles 5 a 9) con paridad inversa a volatilidad de 60d (10% vol anual objetivo). Requiere descargar curvas F1, F2, F3 de CME.

Primer filtro, descarte y encaje: Medir primero el spread de roll y el retorno bruto mensual long-short 2005–2026 frente al costo medio 2× de la cesta (6–10 bps, salvo ZC con 38 bps que conviene excluir si no aporta dispersión neta5). Descartar si el Sharpe neto 2016–2026 es < 0,45 o depende de un solo producto. Vehículo óptimo: Darwinex Zero Futures6. Correlación esperada: ≈ 0 con A, B, C y D.

#### 10. Spillover nocturno de sesión asiática en Cobre (HG/MHG) y Nikkei (JP225.cash) [Evidencia débil / exploratoria]

Especificación pre-registrable: Universo HG (COMEX Cobre, evitando MHG si el tamaño de cuenta permite HG) y JP225.cash (Nikkei CFD en FundedNext/FTMO, evitando el ilíquido MNK de CME181), sobre M1 descargado en NT8 y Dukascopy (COPPER.CMD y JPN.IDX194). Se calcula el retorno de la sesión asiática (21:00–03:00 ET en cobre179; 19:00–01:25 ET en Tokio para Nikkei183) normalizado por su ATR de 20 sesiones y se pre-registran únicamente M = 2 hipótesis: continuación en Londres/NY si el retorno asiático supera 1,2 × ATR con volumen sobre el percentil 70, o reversión si es < 1,2 × ATR. Entrada a las 08:00 ET (cobre) / 03:00 ET (Nikkei), salida a las 12:00 ET / 09:00 ET o stop 1,0 × ATR; riesgo 12% del DD (futuros) o 0,5% (CFD). Se diferencia de tus aperturas descartadas por modelar la transmisión asíncrona entre bolsas asiáticas y occidentales.

Primer filtro, descarte y encaje: Medir primero el movimiento bruto en 08:00–12:00 ET para cobre contra la puerta 2× de 7,11 bps (11,16 bps en MHG) y para JP225.cash contra ~6–9 bps5. Por ser la candidata más especulativa, abortar de inmediato si el bruto por trade en DESC es < 12 bps en cobre o < 15 bps en Nikkei, o si no supera BH al 10% (M = 2). Vehículo óptimo: LucidFlex / Tradeify (HG) y FundedNext / FTMO Standard (JP225.cash). Correlación esperada: 0,05–0,20 con A, B, C y D.

### 6. Riesgos, sesgos y evidencia contraria por estrategia

Un marco cuantitativo riguroso asume que toda prima publicada llega inflada y que toda cuenta fondeada simulada contiene fricciones asimétricas en el momento del cobro [Evidencia sólida].

En el plano estadístico, McLean y Pontiff (JF 2016) auditaron 97 factores académicos y midieron caídas promedio de 26% fuera de muestra y 58% tras la publicación92; aunque estudios bayesianos posteriores (Chen y Zimmermann 2020) estiman un deterioro menor (~12% en EE. UU.) y Jacobs y Müller (2020) observan menor caída fuera de EE. UU.92, simular cuentas con el 50% del Sharpe histórico continúa siendo la cota prudente. A la vez, Harvey, Liu y Zhu (2016) y Bailey y López de Prado (JPM 2014, Deflated Sharpe Ratio; JCF 2017, PBO) muestran que seleccionar la mejor variante de M pruebas infla dramáticamente el Sharpe observado196. Tu corrección Benjamini-Hochberg al 10% solo protege si llevás un registro inmutable de intentos (trial ledger) fijando M antes de mirar los datos198.

En el plano operativo, las estimaciones de la industria sitúan el fracaso en evaluación en torno al 95% y la proporción de compradores que cobran un retiro en el 1%–7%199 (Topstep informó oficialmente que el 33,3% de quienes ya habían llegado a su nivel fondeado recibieron un pago en 202541). Dado que los ingresos provienen en su mayoría de tarifas de evaluación y que 15 de 17 cierres documentados entre 2023 y 2026 cerraron con 0 días de preaviso84, nunca debés concentrar más del 35%–40% de tus cuentas activas en una sola firma, debés retirar apenas cumplas los requisitos sin acumular saldos ociosos y tenés que vigilar entre enero y junio de 2027 cómo reaccionan las props de futuros a la reclasificación profesional de datos del CME3.

Finalmente, existe una brecha real entre evaluación y cuenta fondeada porque el control suele ejecutarse recién al revisar un pedido de retiro (post-trade compliance)81. En 2026 se verifican cinco fricciones concretas: la cláusula 7.6.6 de FTMO, que habilita a imponer un tope discrecional de 1% de riesgo por idea de trade tras revisión38; el recorte al 40% en HyroTrader sobre ganancias provenientes de fills considerados imposibles en mercado real en Bybit demo78; el cambio de regla al pasar a fondeada en MyFundedFutures Rapid (EOD en evaluación, intraday equity trailing en fondeada)41; la transición obligatoria a cuenta Live en Tradeify y Lucid cerrando todas las cuentas simuladas previas (en Tradeify Elite baja además el split de 90% a 80%)33; y la divergencia de slippage y llenados entre simuladores (Rithmic/Tradovate/TopstepX) y mercado real en Live201, donde apenas 2 ticks extra de slippage en una cuenta copiadora pueden liquidar una cuenta seguidora mientras sobreviven las demás203.

#### Evidencia contraria específica para cada una de las diez candidatas

### 7. Lagunas de verificación y lista de datos a descargar

#### Lagunas de verificación (qué no se pudo confirmar con fuente primaria a diciembre de 2026)

Países alcanzados por el recorte de FTMO 2-Step Swing del 17/12/2026: FTMO publica la nueva regla (3% DLL y 10%+6% desde hoy) para «países seleccionados» visibles solo en el checkout2; debés verificar directamente en el carrito con residencia argentina antes de considerar FTMO Swing.

Elegibilidad exacta de Argentina en FTMO Futures, Tradeify y Breakout: confirmamos que Argentina está habilitada en FTMO CFD, Lucid Trading y la comparativa de 11 firmas de futuros latam209 y restringida a solo Challenges en Topstep desde el 15/12/20261, pero no accedimos a las listas oficiales completas de países excluidos de FTMO Futures, Tradeify ni Breakout76.

Política de automatización en FTMO Futures, The5ers Futures (BlackArrow) y Funded Futures Family: las reglas específicas de bots vía NT8/Tradovate en FTMO Futures y en BlackArrow (The5ers Futures) no estaban publicadas con precisión en las fuentes oficiales recuperadas, y no se halló auditoría primaria independiente de Funded Futures Family48.

Traslado real de costos por la nueva definición profesional del CME (marzo–julio de 2027): ninguna prop firm líder anunció al 17 de diciembre de 2026 cómo reclasificará cuentas simuladas fondeadas ni si trasladará el cargo de 556,80/mes al trader3.

Disponibilidad de VIX CFD en FTMO/The5ers y rieles de cobro de Darwinex Zero hacia Argentina: aunque Dukascopy cotiza VOL.IDX/USD194, no se verificó la disponibilidad ni swaps de un CFD de VIX en FTMO/The5ers, ni las comisiones y rieles vigentes de retiro desde Darwinex Zero hacia cuentas bancarias o cripto de residentes argentinos213.

Comportamiento 2025–2026 del flujo cripto ortogonalizado (EFMA 2025): la muestra del working paper166 cierra antes de la compresión del basis cripto a 3%–5% en 2026161 y las cascadas de fines de 2025 y 2026167, por lo que exige validación propia sobre Binance 2025–2026.

#### Datos que te falta descargar (ordenados por prioridad)

##### Fuentes citadas

Am I Eligible to Trade with Topstep?, https://help.topstep.com/en/articles/8284116-am-i-eligible-to-trade-with-topstep

FTMO Trading Objectives, https://ftmo.com/en/trading-objectives/

CME's new 2027 data rule: how it affects prop firms, https://www.eltraderfinanciado.com/en/news/sector/cme-non-professional-data-2027-prop-firms

CME Tightens Market Data Discounts, Leaving Prop Account Status, https://www.traderknows.com/en/news/af5ed32176794c10bd5ffcc4db9f91e9

unknown_url

How much does it cost? - Darwinex Zero, https://www.darwinexzero.com/docs/how-much-does-it-cost

DarwinIA Allocations - Darwinex, https://www.darwinex.com/trading/darwinia-seed-allocation-programme

Darwinex Zero Trading Rules 2026: Drawdown & Consistency | Lune, https://lunefi.com/blog/darwinex-zero-rules

Apex Trader Funding: are bots allowed? 2026 rules - SwissFirmup, https://swissfirmup.com/apex-bots-trading-automatise.html

Does Apex Trader Funding Allow Automated Trading Bots?, https://www.quantvps.com/blog/apex-trader-funding-automated-trading-bots

Topstep: are bots allowed? 2026 rules - SwissFirmup, https://swissfirmup.com/topstep-bots-api-trading-automatise.html

LucidFlex Payout Rules 2026: Max Payout by Size, 5-Day Rule, https://phidiaspropfirm.com/education/lucidflex-payout-rules

Tradeify Rules 2026: Every Plan and Payout, Sourced and Dated., https://proea.app/en/blog/tradeify-rules

Futures Prop Firms That Allow a VPS: Rules Table 2026 | FXVPS, https://fxvps.biz/blog/futures-prop-firms-that-allow-vps/

Lucid Flex 100K Rules, Price & Payout - MyTradingBuddy.ai, https://mytradingbuddy.ai/prop-firms/lucid/lucid-flex-100k

The Overnight Drift - Federal Reserve Bank of New York, https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf

Hedging demand and market intraday momentum, https://academicweb.nd.edu/~zda/intramom.pdf

NBER WORKING PAPER SERIES THE UNINTENDED, https://www.nber.org/system/files/working_papers/w33554/revisions/w33554.rev0.pdf

FTMO Crypto Trading 2026: Leverage, Weekend Rules & Payouts, https://proprubric.com/crypto/reviews/ftmo/

Breakout Prop Firm Review 2026: Rules, Payouts, API - Copygram, https://copygram.app/blog/prop-firms/breakout-prop-firm-review-pass-challenge-copygram

Program Rules - Breakout, https://www.breakoutprop.com/program-rules/

Best futures prop firms 2026: full comparison - SwissFirmup, https://swissfirmup.com/meilleures-prop-firms-futures-2026.html

FTMO Review 2026: Rules, Fees, Payouts and Who It Suits | STOFS, https://stofs.com/resources/ftmo-review/

Prop Firm Payouts Compared: Payout Rules, Timing and Minimums, https://bestprops.com/payouts/

FTMO Launches Futures Prop Trading - TradingView, https://es.tradingview.com/news/financemagnates:d932e2cba094b:0-ftmo-launches-futures-prop-trading/

Trading Update | 8 Oct 2026 | FTMO.com, https://ftmo.com/en/blog/trading-updates/trading-update-8-oct-2026/

Breakout: reglas, precios y payouts (2026) - TradingNote, https://tradingnote.co/en/propfirm-rules/breakout-prop

HyroTrader Review (2026): Programs, Rules, Costs, Payouts, https://bestprops.com/prop-firms/hyrotrader/

HyroTrader Rules: Drawdown, Consistency and Hyro Instant Limits, https://bestprops.com/rules/hyrotrader-rules/

Lucid Trading rules 2026: plan-by-plan guide - SwissFirmup, https://swissfirmup.com/lucid-trading-regles.html

Lucid Trading 2026: review, reglas, payouts y cómo cobrar en cripto, https://cripto-contador.com/analisis-tecnico/lucid-trading-review-payouts-cripto/

LucidFlex Review: Rules, Price & Payouts (2026) - Prop Firms, https://www.fundedenigma.com/firms/lucid-trading/plans/lucidflex

Take Profit Trader vs Tradeify (2026): Full Comparison, https://takeprofittrader.com/blog/take-profit-trader-vs-tradeify

Prop Firm Trade Copier Rules for NinjaTrader 8 (2026), https://qmytrade.com/prop-firm-trade-copier-rules/

FTMO Rules 2026: Every Program, Sourced and Dated. - ProEA, https://proea.app/en/blog/ftmo-rules

Futures | FTMO.com, https://ftmo.com/en/futures/

Futures Trading Update | 5 Nov 2026 | FTMO.com, https://ftmo.com/en/futures/blog/trading-updates/futures-trading-update-5-nov-2026/

FTMO Review 2026: Payouts, Hidden Rules & Pass Rate, https://trader-review.io/reviews/ftmo

FTMO Futures vs The 5%ers (2026) - Prop Firms, https://propfirmcircle.com/de/compare/ftmo-futures-vs-the-5ers

Take Profit Trader vs My Funded Futures (2026) Compared, https://takeprofittrader.com/blog/take-profit-trader-vs-my-funded-futures

Prop Firm Payout Proof: Which Firms Actually Pay Traders? (2026), https://traderssecondbrain.com/guides/prop-firm-payout-proof

https://www.tradebb.ai/blog/topstep-rules

Topstep Pricing and Payment Questions, https://help.topstep.com/en/articles/14289835-topstep-pricing-and-payment-questions

Lucid Trading vs Topstep vs Apex vs Earn2Trade - Cripto Contador, https://cripto-contador.com/analisis-tecnico/lucid-vs-topstep-vs-apex-vs-earn2trade/

Apex Trader Funding Rules 2026: EOD vs Intraday Drawdown - ProEA, https://proea.app/en/blog/apex-trader-funding-rules

Apex Trader Funding Rules 2026 - MyPropFirm, https://www.mypropfirm.eu/guides/apex-trader-funding-rules-2026

Reglas de Apex Trader Funding 2026: Drawdown, Consistencia y, https://traderfondeado.net/reglas-apex-trader-funding/

https://tradingnote.co/es/blog/prop-firms-swing-trading-posiciones-overnight

All Our Rules | Phidias Propfirm, https://phidiaspropfirm.com/rules

Best Prop Firms 2026: Compare & Score - Phidias Propfirm, https://phidiaspropfirm.com/prop-firm-comparison

Phidias rules: drawdown, consistency, payouts | LynxTrades, https://www.lynxtrades.com/prop-firms/phidias

The5ers Rules 2026: Every Program, Sourced and Dated. - ProEA, https://proea.app/en/blog/the5ers-rules

FTMO vs The5ers (2026): Rules, Scaling & Payouts - ProEA, https://proea.app/en/blog/ftmo-vs-the5ers

Prop Firm EA Rules in 2026: What's Allowed, Flagged and Banned, https://www.mql5.com/en/blogs/post/779797

Challenge Programs — Evaluation Structures Explained 2026, https://the5ers.com/challenge-programs-bootcamp-high-stakes-hyper-growth-explained/

The5ers Rules (2026): Drawdown, News, Payouts | Pipster, https://www.pipster.io/research/firms/the5ers

FTMO vs The5ers (2026): Rules, Prices & Which to Pick, https://propifycompare.com/resource/ftmo-vs-the5ers

The Best Prop Firms That Allow Copy Trading in 2026 - Tradeify, https://tradeify.co/post/best-prop-firms-allow-copy-trading-2026

FundedNext vs Funding Pips (2026): Honest Fee & Rule Comparison, https://fundoratrade.com/fundednext-vs-funding-pips/

FundedNext Review 2026 | PropFirmStats, https://propfirmstats.com/fundednext-review

Performance fees - Darwinex Zero, https://www.darwinexzero.com/docs/performance-fees

Permanent allocations - Darwinex Docs, https://help.darwinex.com/permanent-allocations

Type of trading accounts & assets available - Darwinex Zero, https://www.darwinexzero.com/docs/type-of-trading-accounts-assets-available

Trading stocks and ETFs on Darwinex Zero: how it works, https://www.darwinexzero.com/blog/stocks-and-etfs-now-available

HyroTrader Review 2026: Static Limits, Payouts and 3 Catches, https://phidiaspropfirm.com/education/hyrotrader-review

HyroTrader Rules 2026: Drawdown, Leverage, News & Countries, https://propfirmbridge.com/crypto-firms/hyrotrader-crypto-prop-firm-review/details

SizeProp vs HyroTrader: Crypto Prop Firm Comparison (2026), https://www.sizeprop.com/blog/sizeprop-vs-hyrotrader

Breakout Prop Firm Rules (2026): 80% Split, $50 USDC Payouts, https://www.quantvps.com/blog/breakout-crypto-prop-firm-rules

Breakout vs Dolvero | Detailed Comparison 2026 - The God Funded, https://thegodfunded.com/en/firms/compare/breakout-vs-dolverocrypto/

Crypto Fund Trader - ﻿ Best Trading Prop Firm | Up to $300.000, https://cryptofundtrader.com/

Crypto Fund Trader Review 2026: Rules, Payouts and Fees, https://bestprops.com/crypto-fund-trader-review-for-funded-traders-in-2026/

Crypto Fund Trader Alternatives - RizeTrade, https://rizetrade.com/prop-firm/crypto-fund-trader-alternatives

Crypto Fund Trader Review 2026: Is It Safe? - CoinCodeCap, https://coincodecap.com/crypto-fund-trader-review

FAQ - Crypto Fund Trader, https://cryptofundtrader.com/faq/

Crypto Fund Trader vs RebelsFunding | Detailed Comparison 2026, https://thegodfunded.com/en/firms/compare/cryptofundtrader-vs-rebelsfunding/

Who can join FTMO Futures?, https://ftmo.com/en/futures/faq/who-can-join-ftmo-futures/

BrightFunded Rules, Challenges & Pass Rate (2026) - LuxAlgo, https://www.luxalgo.com/prop-firms/brightfunded/

Crypto Prop Firms That Allow Bots and AI Agents, Compared, https://www.hyrotrader.com/blog/prop-firms-that-allow-bots/

Prop Firms That Shut Down: Every Closure From 2020 to 2026, https://thepropfirmguide.com/prop-firms-that-shut-down/

Prop Firms That Shut Down in 2023-2026: The Full List - Trader Notion, https://www.tradernotion.com/blog/prop-firms-that-shut-down-in-2023-2026

The Hidden Cost of Prop Firms Detecting Breaches Too Late for, https://es.tradingview.com/news/financemagnates:c245f85c9094b:0-the-hidden-cost-of-prop-firms-detecting-breaches-too-late-for-payouts/

Prop Firm Shutdowns 2026: Every Firm That Has Closed, https://propifycompare.com/resource/prop-firm-shutdowns-2026

Seacrest Ends Prop Trading After Integrating MyFundedFX, Shifts, https://es.tradingview.com/news/financemagnates:02b8e992a094b:0-seacrest-ends-prop-trading-after-integrating-myfundedfx-shifts-focus-to-cfds/

Why Do Prop Firms Shut Down? Causes and Warning Time - Thor, https://thortradecopier.com/blog/why-do-prop-firms-shut-down

TopstepX Back Online After Outage; Traders Report Unintended, https://propinformer.com/news/topstepx-back-online-after-outage

Topstep Faces Prop Traders' Wrath due to Repeated Outages, CEO, https://www.tradingview.com/news/financemagnates:943930db3094b:0-topstep-faces-prop-traders-wrath-due-to-repeated-outages-ceo-sets-january-deadline-for-a-fix/

Topstep Rule Changes 2026 — Every Update [April 28 Payout Cut], https://tradecovex.com/guides/topstep-rule-changes-2026

Lucid Trading Review 2026: Rules, Payouts, Countries, is it Legit?, https://tradzu.com/blogs/lucid-trading-review

Lucid Trading Explained 2026: Every Rule, Account & Cost, https://phidiaspropfirm.com/education/lucid-trading-explained

CME's New Non-Professional Data Rules (2027) - MenthorQ, https://menthorq.com/guide/cmes-new-non-professional-data-rules-2027/

Multi-period portfolio selection with drawdown control, https://stanford.edu/~boyd/papers/pdf/multiperiod_portfolio_drawdown.pdf

Is There a Replication Crisis in Finance?, https://www.aeaweb.org/conference/2022/preliminary/paper/inGsbYZh

The Pitfalls of Asset Management Research - Duke, https://people.duke.edu/~charvey/Research/Published_Papers/P156_The_pitfalls_of.pdf

The Unintended Consequences of Rebalancing - Duke, https://people.duke.edu/~charvey/temp/Harvey_CMU_seminar.pdf

The Unintended Consequences of Rebalancing, https://afajof.org/management/viewp.php?n=144452

Retail Financial Innovation and Stock Market Dynamics - NBER, https://www.nber.org/system/files/working_papers/w28028/w28028.pdf

(PDF) Dash for Cash: Month-End Liquidity Needs and the, https://www.researchgate.net/publication/308617399_Dash_for_Cash_Month-End_Liquidity_Needs_and_the_Predictability_of_Stock_Returns

Foreign Exchange Fixings and Returns around the Clock, https://ideas.repec.org/a/bla/jfinan/v79y2024i1p541-578.html

The 60/40 Illusion: Rethinking Portfolio Resilience in a Changed World, https://resonanzcapital.com/insights/the-60/40-illusion-rethinking-portfolio-resilience-in-a-changed-world

Predictable End-of-Month Treasury Returns - Krista Schwarz, https://www.kristaschwarz.com/EOM.pdf

Unintended Consequences of Holding Dollar Assets, https://ifr.hkust.edu.hk/uploads/upload/files/20250727/2eea53d9712231639251ff8f95d93398.pdf

The Pre-FOMC Announcement Drift, https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr512.pdf

The Pre-FOMC Announcement Drift - EconPapers, https://econpapers.repec.org/RePEc:bla:jfinan:v:70:y:2015:i:1:p:329-371

Premium for Heightened Uncertainty: Explaining Pre-Announcement, https://web.mit.edu/wangj/www/pap/HuPanWangZhu19.pdf

The disappearing pre-FOMC announcement drift - PMC - NIH, https://pmc.ncbi.nlm.nih.gov/articles/PMC7525326/

Stock Market Responses to Economy-Wide Events - EventStudyTools, https://www.eventstudytools.com/stock-market-responses-economy-wide-events

Post-FOMC Announcement Drift in US Bond Markets - NBER, https://www.nber.org/system/files/working_papers/w25127/w25127.pdf

Stock Returns over the FOMC Cycle - NYU Stern, https://www.stern.nyu.edu/sites/default/files/assets/documents/cycle_paper_cieslak_morse_vissingjorgensen.pdf

The Overnight Drift | Request PDF - ResearchGate, https://www.researchgate.net/publication/370365166_The_Overnight_Drift

0DTE Options, Gamma Exposure (GEX) & Dealer Hedging Flows, https://rsmonographs.com/monographs/0dte-options-gamma-exposure-dealer-flows

0DTE Index Options and Market Volatility: How Large is Their Impact?, https://cdn.cboe.com/resources/education/research_publications/gammasqueezes.pdf

Factors | Man Group, https://www.man.com/insights/factors

Journal of Financial Economics Carry - AWS, https://spinup-000d1a-wp-offload-media.s3.amazonaws.com/faculty/wp-content/uploads/sites/3/2019/04/Carry.pdf

Navigating the factor zoo around the world: an institutional investor, https://pmc.ncbi.nlm.nih.gov/articles/PMC8074275/

Carry Trade Strategy Explained (Algo Trading), https://paperswithbacktest.com/strategies/carry-trade-strategy

Currency Risk Premia Redux, https://www.wu.ac.at/fileadmin/wu/d/ri/isk/VSFX_2022/Paper/Session_V_2a_Sarno_Currency_Risk_Premia_Redux_0629.pdf

FTMO Challenge Price 2026: Every Account Size - FXNX, https://fxnx.com/en/blog/ftmo-challenge-cost-2026-fees-refunds-total-funded

Time Series Momentum Effect - Quantpedia, https://quantpedia.com/strategies/time-series-momentum-effect

Time-series momentum: Is it there? - InK@SMU, https://ink.library.smu.edu.sg/context/lkcsb_research/article/7520/viewcontent/Time_series_momentum_JFE_sv.pdf

Cross-sectional momentum in crypto - Unravel, https://unravel.finance/learn/cross-sectional-momentum

Time Series Momentum: Theory and Evidence - Alpha Architect, https://alphaarchitect.com/time-series-momentum-theory-and-evidence/

(PDF) Time Series Momentum in the US Stock Market - ResearchGate, https://www.researchgate.net/publication/341597627_Time_Series_Momentum_in_the_US_Stock_Market_Empirical_Evidence_and_Theoretical_Implications

The Overnight Drift - Sign in, https://research-api.cbs.dk/ws/portalfiles/portal/101311522/nina_boyarchenko_et_al_the_overnight_drift_acceptedversion.pdf

End-of-Day Reversal - University of Notre Dame, https://academicweb.nd.edu/~zda/EOD.pdf

The cross-section of intraday and overnight returns - ResearchGate, https://www.researchgate.net/publication/349675327_The_cross-section_of_intraday_and_overnight_returns

Evaporating Liquidity - NBER, https://www.nber.org/system/files/working_papers/w17653/w17653.pdf

S&P 500 Forecast: VIX Above 30 Could Signal a Tactical Buying, https://www.fxempire.com/forecasts/article/sp-500-forecast-vix-above-30-could-signal-a-tactical-buying-opportunity-1589696

Return Seasonalities - ResearchGate, https://www.researchgate.net/publication/295687769_Return_Seasonalities

Return Seasonalities - IDEAS/RePEc, https://ideas.repec.org/a/bla/jfinan/v71y2016i4p1557-1590.html

Seasonal Trading in Commodity Futures:Evidence from Regression, https://arxiv.org/html/2609.12227

Commodity Seasonality: What 20 Years of Futures Data Show, https://tradeify.co/education/commodity-seasonality

The Fundamentals of Commodity Futures Returns - NBER, https://www.nber.org/system/files/working_papers/w13249/w13249.pdf

No. 34 Commodity Strategies Based on Momentum, Term Structure, https://www.bayes.citystgeorges.ac.uk/__data/assets/pdf_file/0017/251702/No.-34-Fuertes_Commodity-Strategies.pdf

Relative Basis and the Expected Returns of Commodity Futures *, https://personal.lse.ac.uk/loud/RelativeBasis.pdf

(PDF) Portfolio Effects of VIX Futures Index - ResearchGate, https://www.researchgate.net/publication/320377297_Portfolio_Effects_of_VIX_Futures_Index

Portfolio Effects of VIX Futures Index - AIMS Press, https://www.aimspress.com/article/doi/10.3934/QFE.2017.3.288?viewType=HTML

A note on VIX for postprocessing quantitative strategies - arXiv, https://arxiv.org/pdf/2207.04887

Volatility-Managed Portfolios: Evidence and Limits, https://www.bridgholds.com/post/volatility-managed-portfolios-moreira-muir-2017

Volatility-managed portfolios: the results - Carlo Hofer, https://www.carlohofer.com/volatility-managed-portfolios/dashboard/

On the performance of volatility-managed portfolios - IDEAS/RePEc, https://ideas.repec.org/a/eee/jfinec/v138y2020i1p95-117.html

Prop Firm Restricted Instruments: VIX, Bitcoin & Treasuries, https://blog.pickmytrade.io/prop-firm-restricted-instruments-vix-bitcoin-treasuries/

Futures Month Codes and Symbols: How to Read Them (2026), https://alpha-futures.com/posts/futures-month-codes-and-symbols-2026

Futuros, Acciones y ETFs - Darwinex, https://www.darwinex.com/es/ibkr/stocks-futures-etfs/futures

Hello Interactive Brokers! Futures, Stocks, ETFs and more available!, https://blog.darwinex.com/hello-interactive-brokers-futures-stocks-etfs-and-more-available-now

Order Flow Imbalance: The Cont-Kukanov-Stoikov Event, https://marketmaker.cc/blog/order-flow-imbalance-prediction/

Cross-Impact of Order Flow Imbalance in Equity Markets - arXiv, https://arxiv.org/html/2112.13213v4

How to Use Deep Order Flow Imbalance - QuantPedia, https://quantpedia.com/how-to-use-deep-order-flow-imbalance/

Hedging demand and market intraday momentum - Semantic Scholar, https://www.semanticscholar.org/paper/Hedging-demand-and-market-intraday-momentum-Baltussen-Da/1b57c8e9bfa0fe338b4507c7502eefb34956a502

Where does gamma hedge drive the intraday market move?, https://afajof.org/management/viewp.php?n=129472

Inelastic Hedging Demand and Intraday Momentum, https://portal.northernfinanceassociation.org/viewp.php?n=2240183764

TRADE AT SETTLEMENT - Squarespace, https://static1.squarespace.com/static/5df018ec4c9d61288094246c/t/5e861a257bff26175a54cec6/1585846824053/QB+_+Trade+At+Settlement.pdf

(PDF) Foreign Exchange Fixings and Returns around the Clock, https://www.researchgate.net/publication/376621580_Foreign_Exchange_Fixings_and_Returns_around_the_Clock

Foreign Exchange Fixings and Returns Around the Clock, https://www.oar-rao.bank-banque-canada.ca/record/4983

Supporting Information for "Foreign Exchange Fixings and Returns, https://www.oar-rao.bank-banque-canada.ca/record/711

Intraday Patterns in FX Returns and Order Flow - EconPapers, https://econpapers.repec.org/RePEc:wly:jmoncb:v:45:y:2013:i:5:p:953-965

Foreign Exchange Fixings and Returns Around the Clock - INSEAD, https://sites.insead.edu/facultyresearch/research/file.cfm?fid=66802&

Short‐Term Market Reactions to the London PM Gold Price Fixing, https://ideas.repec.org/a/wly/jfutmk/v34y2014i11p1003-1039.html

(PDF) Fixing the Fix for Silver and Gold - ResearchGate, https://www.researchgate.net/publication/346741325_Fixing_the_Fix_for_Silver_and_Gold

Delayed Marks, Funding Memory, and Forecasting Liquidation-Tail, https://www.mdpi.com/2571-9394/8/5/76

Fundamentals of Perpetual Futures - arXiv, https://arxiv.org/html/2212.06888v7

Following the Funding: The Shift Towards the Equity Basis Trade, https://www.talos.com/insights/following-the-funding-the-shift-towards-the-equity-basis-trade

HyroTrader Trading Rules for Crypto Prop Trading, https://www.hyrotrader.com/trading-rules/

Common Risk Factors in Cryptocurrency, https://economics.yale.edu/sites/default/files/2022-10/LiuTsyvinskiWu2019%20COMMON%20RISK%20FACTORS.pdf

Common Risk Factors in Cryptocurrency - IDEAS/RePEc, https://ideas.repec.org/a/bla/jfinan/v77y2022i2p1133-1177.html

Time-Series and Cross-Sectional Momentum in the Cryptocurrency, https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf

Order Flow and Cryptocurrency Returns, http://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2025-Greece/papers/OrderFlowpaper.pdf

(PDF) Anatomy of the Oct 10–11, 2025 Crypto Liquidation Cascade, https://www.researchgate.net/publication/396645981_Anatomy_of_the_Oct_10-11_2025_Crypto_Liquidation_Cascade_Macroeconomic_Triggers_Market_Microstructure_and_Systemic_Risk_Lessons

Order-Flow Imbalance, Leverage Cascades, and Reflexive, https://medium.com/@gwrx2005/order-flow-imbalance-leverage-cascades-and-reflexive-rebounds-a-market-microstructure-analysis-3dad430194a4

FXCM Group Launches New Index CFD Based on CBOE's Mini VIX, https://www.financemagnates.com/forex/brokers/fxcm-group-launches-new-index-cfd-based-on-cboes-mini-vix-future/

Measuring the engine of a liquidation cascade: subcritical branching, https://arxiv.org/pdf/2608.03616

Measuring the engine of a liquidation cascade:subcritical branching, https://arxiv.org/html/2608.03616v1

M2K Futures: Micro Russell 2000 Point and Tick Value | LPF, https://lpfutures.com/micro-emini-russel2000-futures/

(PDF) Revising the turn-of-the-month effect study: why does it fade, https://www.researchgate.net/publication/320247958_Revising_the_turn-of-the-month_effect_study_why_does_it_fade_and_reappear_Practical_policy_implications_and_thoughts_for_further_research

Excess Reconstitution-Day Volume* | Marco Sammon, https://marcosammon.com/images/excess-reconstitution-day-volume.pdf

Micro Copper futures Volume & Open Interest - CME Group, https://www.cmegroup.com/markets/metals/base/micro-copper.volume.html?utm_source=linkedin&utm_medium=paid_social&utm_campaign=micro_copper_launch&utm_content=post_2&utm_kxconfid=vnl4uf4pq&videoId=6390751758112

Micro Copper Futures Quotes - CME Group, https://www.cmegroup.com/markets/metals/base/micro-copper/quotes

Micro Copper Futures Volume & Open Interest - CME Group, https://www.cmegroup.com/markets/metals/base/micro-copper/volume

Relationships between Copper Futures Markets from the ... - MDPI, https://www.mdpi.com/2227-7390/9/18/2268

(PDF) Dynamic Pricing Power Shifts in Global Copper Markets, https://www.researchgate.net/publication/395076339_Dynamic_Pricing_Power_Shifts_in_Global_Copper_Markets_A_Multi-Time-Scale_Time-Varying_Information_Share_Model

Revisiting price linkages between London and Shanghai base metal, https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0346602&type=printable

Micro Nikkei (USD) Futures - CME Group, https://www.cmegroup.com/markets/equities/international-indices/micro-nikkei-usd

Micro Nikkei (USD) Futures Calendar - CME Group, https://www.cmegroup.com/markets/equities/international-indices/micro-nikkei-usd/calendar

Intraday and interday volatility in the Japanese stock market, https://public.econ.duke.edu/~boller/Published_Papers/jifmim_00.pdf

Price Volatility and Volume Spillovers between the Tokyo and New, https://www.nber.org/system/files/chapters/c6277/c6277.pdf

Analysis of Differences in Trading Behavior at Day and Night ... - JPX, https://www.jpx.co.jp/english/corporate/research-study/working-paper/b5b4pj000000i468-att/E_JPX_working_paper_No14.pdf

Nikkei 225 Spread Opportunities - CME Group, https://www.cmegroup.com/education/featured-reports/nikkei-225-spread-opportunities

Cryptocurrency / Bitcoin CFD trading with leverage | Dukascopy Bank, https://www.dukascopy.com/land/trading/bank/crypto/?lang=en

HyroTrader Review 2026: Fees, Rules and Payouts - FundedFast, https://fundedfast.com/firms/hyrotrader

Perps Prop Firms Compared: 6 Firms Side by Side - BestProps, https://bestprops.com/compare/perpetuals/

Where Is Kraken Licensed or Regulated?, https://support.kraken.com/articles/where-is-kraken-licensed-or-regulated

Nonlinear Time Series Momentum, https://afajof.org/management/viewp.php?n=235172

Futures basics - Darwinex Zero, https://www.darwinexzero.com/docs/futures-basics

(PDF) Commodity momentum decomposition - ResearchGate, https://www.researchgate.net/publication/364098562_Commodity_momentum_decomposition

Range of markets :: Dukascopy Europe, https://www.dukascopy.com/europe/english/cfd/range-of-markets/

Trading de futuros de cobre: contrato HG, micro MHG y riesgo real, https://fortraders.com/es/blog/trading-futuros-de-cobre

THE DEFLATED SHARPE RATIO: CORRECTING FOR SELECTION, https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf

Backtesting Pitfalls Reading List | quant.observer, https://quant.observer/research/backtesting-pitfalls-practitioner-guide/

The Deflated Sharpe Ratio: correcting for how many tries you took, https://quanterlab.com/articles/qlway-deflated-sharpe

Prop Trading Firm: Definición, Modelo y Cómo Elegir 2026 - Track360, https://track360.io/es/blog/prop-trading-firm-evaluacion-trader-2026

Crypto Prop Firms: What Nobody Tells You About Getting Funded in, https://www.tv-hub.org/guide/crypto-prop-firms

Cuentas de fondeo de futuros 2026: prop firms explicadas, https://phidiaspropfirm.com/es/cursos/prop-firms-de-futuros-explicadas

Apex Trader Funding vs TopStep: Which Prop Firm Wins in 2026?, https://thortradecopier.com/blog/apex-vs-topstep

Prop Firm Trade Copier Rules 2026: Allowed vs Prohibited, https://affordableindicators.com/articles/prop-firm-trade-copier-rules/

Portfolio Rebalancing: All at Once or Little by Little? | Dimensional, https://www.dimensional.com/us-en/insights/portfolio-rebalancing-all-at-once-or-little-by-little

Perpetual Futures in Decentralised Finance: Mechanics, Economic, https://www.mdpi.com/2227-7072/14/7/178

Perpetual futures contract - MarketsWiki, https://www.marketswiki.com/wiki/Perpetual_futures_contract

(PDF) The pre-FOMC announcement drift: short-lived or long-lasting, https://www.researchgate.net/publication/378619442_The_pre-FOMC_announcement_drift_short-lived_or_long-lasting_Evidence_from_financial_and_volatility_markets

Commodity Markets Outlook -- October 2025, https://openknowledge.worldbank.org/bitstreams/c579e19c-83a7-4d94-abda-77e4810b4ea4/download

FTMO Restricted Countries (70): Full List 2026 | TSB, https://traderssecondbrain.com/prop-firm/ftmo/restricted-countries

Países restringidos en prop firms: lista completa - El Trader Financiado, https://www.eltraderfinanciado.com/blog/paises-restringidos-prop-firms

Prop Firm Restricted Countries: Who Is Blocked and Why, https://thortradecopier.com/blog/prop-firm-restricted-countries

2026 Tradeify Restricted Countries List | Funded.Now, https://funded.now/restricted-countries/tradeify

Beneficios de usar un esquinero con repisas en la ducha, https://www.magla.cl/beneficios-de-usar-un-esquinero-con-repisas-en-la-ducha-un-toque-de-orden-y-comodidad-en-tu-bano/

Funded accounts 2026: what they are, how they work, prices, https://www.eltraderfinanciado.com/en/blog/funded-accounts

Range of markets - Dukascopy, https://www.dukascopy.com/swiss/english/cfd/range-of-markets/

### Tabla 1

| Firma y plan de referencia | Mercado y plataforma | Bots / EAs y VPS | Overnight / Finde / Noticias | Copy trading (propias) | Drawdown (tipo y base) y DLL | Objetivo, consistencia y días mín. | Retiros (cadencia, %, topes y riel ARG) | Costo eval / activ. / reset y escalado | Fecha fuente y aptitud |
|---|---|---|---|---|---|---|---|---|---|
| Lucid Trading — LucidFlex (50K) | CME Futuros (NT8, Tradovate, Rithmic, CQG) | Bots sí (sin HFT ni >50% profit en ≤5s). VPS no especificado | No overnight/finde (flat 16:45 ET). Noticias sí (no en LucidDaily) | Sí (hasta 5 fondeadas / 10 total por hogar, sin hedging) | EOD trailing $2.000 (bloquea en 1.200; ON más barato) | Target $3.000. Eval: 40% (50% add-on). Fondeada: 0%. Mín. 2–3 días eval | 90/10. Cada 5 días ≥$150. Tope: 50% profit hasta $2.000 (máx. 5 retiros). USDT/USDC | Pago único ~90–$115 promo), 90–$105. Escala 2→4 minis | Nov–Dic 202612. Intradía CME #1 |
| Tradeify — Select Flex (50K) | CME Futuros (NT8 vía Tradovate, Rithmic) | Bots sí (propios, 1 sola firma, sin HFT). VPS restringido si oculta IP | No overnight/finde. Noticias permitidas (verificar funded) | Sí (hasta 5 fondeadas, misma dirección, sin hedging) | EOD trailing $2.000 (bloquea en $50.100). Select Flex sin DLL (Growth/Daily con DLL) | Target $3.000. Eval: 40% (50% add-on). Fondeada Flex: 0%. >50% trades >10s | 90/10 sim (80% Elite Live obligatorio). 5 días ≥$150; 50% hasta $2.500. Rise (verificar ARG) | Pago único 174 (~30% promo), $0 activ., reset $109. Funded reset $450 | Nov–Dic 202613. Intradía CME #2 |
| FTMO Futures — Growth (50K / 100K) | CME Futuros (NT8, Tradovate, TradingView) | Bots en Futures: no verificado explícitamente (laguna) | No overnight/finde (flat 16:10 ET). Noticias permitidas en FAQ (cláusula discrecional de gap trading) | Hasta 3 Sim-Funded (verificar política de sync) | EOD trailing $2.000 (50K) / $3.000 (100K, bajado 5/11/2026); bloquea en inicio. DLL soft en Growth funded | Target 6k. Eval: 40% (Growth) / 50% (Pro). Fondeada: 0%. 0 días mín. | 90/10. Cada 4 días (≥300 post-5/11). 50% profit hasta 3k; ≥50% profit nuevo. Cripto/wire | Suscripción $119/m (50K), $169/m (100K); $0 activ.; reset 189. Hasta 3 cuentas | Nov–Dic 202635. Intradía (verificar ARG) |
| MyFundedFutures — Builder / Pro (50K) | CME Futuros (NT8, Tradovate, Quantower) | Bots sí (sin HFT). No compartir dispositivo | No overnight/finde. Noticias permitidas en eval (verificar plan) | Sí (5 sim-funded; 3 si ≥100K; sin hedging) | EOD en eval ($2.000). Ojo: Rapid funded usa intraday trailing; Pro/Builder EOD | Target $3.000. Eval: 50% estándar. Builder funded: 50% + buffer. Pro: cada 14 días | 80% (Pro/Builder) / 90% (Rapid). Mín. 1.000. Live deduce datos CME del balance | Pago único $209 (50K), $0 activ. (desde ago 2026; Flex discontinuado) | Ago–Nov 202614. Intradía secundaria |
| Topstep — Combine vs Challenges (50K) | CME Futuros (solo TopstepX / ProjectX) | Solo vía API paga ($29/m; $14,50 promo). Sin VPS/VPN. Sin bots en Live | No overnight/finde (flat 15:10 CT). Restricción noticias fuertes | Built-in TopstepX (no en Live) | Combine: EOD $2.000 (bloquea en $0 tras 1er retiro). Challenges: MLL estático (1k/$2k) | Combine: $3k, 55% eval (sep 2026). ARGENTINA BLOQUEADA para Combines nuevos desde 15/12/2026 | 90/10 (desde 12/01/2026). Wise caído nov 2026. Challenges: pago fijo único (3k) y cierra | Combine $49/m + $149 activ. Challenges vigentes: 599 ($99 el $1,5K, $199 el $3K; promos Labs 49) | Oct–Dic 20261. Descartada (bloqueo ARG) |
| Apex Trader Funding — Apex 4.0 (50K) | CME Futuros (NT8, Rithmic, Tradovate) | PROHIBIDOS («No Automation or Algorithm Usage allowed» en eval, PA y Live) | No overnight/finde (flat 16:59 ET). Noticias sí (sin straddles) | Solo replicación de órdenes manuales (hasta 20 PAs) | EOD o Intraday trailing (52.100 en 50K) | Target $3.000 en 30 días calendario. Eval 0%; PA 50% consistencia | 100% split aprobado. 5 días ≥$250 (EOD). Tope 3k. Máx. 6 retiros y cierra. Plane (exige banco ARG) | Pago único (variable con promos), sin extensión 30d. Escala por niveles en PA | Oct–Dic 20269. Descartada (prohíbe bots) |
| Phidias Prop Firm — Premium (50K) | CME Futuros (NT8, Rithmic, Tradovate) | Bots desatendidos prohibidos (solo semi-auto supervisado) | Overnight y finde SÍ (solo en Premium). Noticias sí | Sí (hasta 15 cuentas) | EOD trailing $2.500 (bloquea en $50.100). Sin DLL | Eval: 0% consistencia. Fondeada: 30% mejor día (≥4 días) | Progresivo 75%→100% (5to retiro). Cada 5 días ganadores. Tope $2.000 (50K). Rise | Pago único/suscripción; Cash Reset 599. Live (Dorman FCM) tras 5 retiros o $100k | Nov–Dic 202614. Solo swing semi-auto |
| The5ers Futures — Swing (50K) | CME Futuros (solo BlackArrow, sin NT8) | No verificado en BlackArrow (laguna) | Overnight y finde SÍ (tope 1 mini / 10 micros) | No verificado en Futures | 4% DD (fuentes divergen entre estático y recalculado tras retiro) | 1 fase. 5 días de 150. Consistencia 50% eval / 0% funded | 80% split. Cada 14d, mín. 4% balance, tope 1.750; máx. 5 retiros | 94 promo), reembolso al 3er retiro. Lanzada feb 2026 | Nov 202648. Inmadura / sin NT8 |
| FTMO CFD — 2-Step Standard vs Swing (100K) | FX, Índices, Metales, Cripto CFD (MT4/5, cTrader) | EAs sí (máx. 2.000 req/día). Sin arbitraje latencia ni grid abusivo | Standard: sin finde ni ±2m noticias en funded. Swing: todo libre (1:30 FX, 1:1 cripto) | Restricción fuerte por «Real Market» y anti-coordinación | 10% estático. DLL: 5% sobre balance 00:00 CE(S)T (¡ALERTA 17/12/2026: 3% DLL y 10%+6% en Swing para países selec.!) | 10% + 5% (6% Swing nuevo). Sin consistencia en 2-Step (1-Step: 50% total desde 12/10/2026). 4 días mín./fase | 80%→90%. Desde día 14, luego c/14d. Sin tope $. USDT/USDC/BTC ($50 mín.) | €540 (~$592), 100% reembolsable en 1er retiro. Escala +25% c/4m hasta $2M. Cláusula 7.6.6 riesgo/idea | Oct–Dic 20262. Intradía FX / Swing condicional |
| The5ers CFD — High Stakes (100K) | FX, Índices, Metales, Cripto CFD (MT5 Hedge) | EAs sí (propios; sin latencia/tick/rollover) | Overnight y finde SÍ (swaps altos en índices). Noticias ±2 min bloqueadas | Sí entre propias (excepto Bootcamp) | 8% estático en 50K/100K (10% en ≤25K). DLL 4% (5% ≤25K) sobre max(bal, eq) 00:00 MT5 (discrepancias internas en FAQs) | 10%+5% (New) u 8%+5% (Classic). Sin consistencia. 3 días ≥0,5% por fase | 80%→100% (+salario desde $350k). Cada 14d. Tope $4.000 (100K) y 3,5% comisión retiro | $405 (New) / $455 (Classic); 70% reembolso + 30% Hub Credits. Escala cada +10% hasta $500k | Nov–Dic 202652. Swing FX/CFD sólido |
| FundedNext — Stellar 2-Step (100K) | FX, Índices, Metales, Cripto CFD (MT4/5, cTrader) | EAs sí (sin HFT ni arbitraje) | Overnight y finde SÍ en fondeadas. Noticias permitidas en 2-Step (verificar funded) | Restringido por política «Real Market» | 10% estático. DLL 5% a las 00:00 (fuentes divergen entre balance puro y max(bal, eq)) | 8% + 5%. Sin consistencia. 5 días mín./fase | 80% base (90–95% add-on) + 15% profit eval tras 4 ciclos. Cada 14d (garantía 24h). USDT/USDC | ~$550 pago único. Escala +40% c/4m rentables hasta $4M | 202648. Swing FX/CFD #1 |
| Darwinex Zero (Futures / CFDs / Stocks) | CME/Eurex Futuros, FX/CFDs, Acciones/ETFs US CBOE (MT5) | Bots/EAs sí sin restricciones artificiales | Overnight, finde y noticias 100% libres | No aplica (creás DARWINs propios; exige ρ < 0,50 entre DARWINs propios para DarwinIA) | SIN límite de drawdown ni pérdida diaria (VaR objetivo DARWIN ~6,5%/mes) | Sin profit target, consistencia ni plazo. Calibración inicial para crear DARWIN | 15% performance fee trimestral (HWM) sobre asignaciones DarwinIA (€25k–€500k, hasta €3M) y Permanentes | $56/m Futuros o $50/m CFDs/Stocks (fuera UE/UK). Asignación Permanente €100k (target 10%): $595 | 20266. Swing estructural #1 |
| HyroTrader — 1-Step / 2-Step (25K–100K) | Cripto Perps USDT (700+ pares; Bybit demo API, BloFin, Hyro) | Bots/API sí (propios). Sin copy trading ni señales 3ros | 24/7 libre. Noticias sí. Tope 5% en low-caps (<$100M) | Prohibido (sin hedging entre cuentas) | Estático en todos los planes (desde 12/10/2026): 1-Step 8% max / 4% diario; 2-Step 10% / 5% | 1-Step: 10% (3 días mín.). 2-Step: 10%+5% (4+4 días). Eval: 40% máx./día. Fondeada: 25% margen y 2× nocional | 80% (hasta 90% discrecional). On-demand en USDT/USDC (<24h). Tope 5% por retiro y resetea balance | 2-Step 25K 329 (may 2026); depósito reembolsable 1er retiro. Bybit VIP0: 0,02%/0,055% | May–Dic 202628. Cripto API #1 |
| Breakout / Kraken Prop — Classic (100K) | Cripto Perps (50+ pares) + RWAs (Terminal propia) | Sin API documentada para bots (terminal propia) | 24/7 libre. Noticias sí | Prohibido copiar terceros | Estático (6% Classic, 5% Pro, 3% Turbo). Diario 3% sobre equity desde balance 00:30 UTC | 10% (Classic), 12% (Pro), 9% (Turbo). Sin consistencia ni días mín. | 80% (90% add-on). On-demand 24/7 en USDC ERC-20 ($50 mín., 12–24h). Sin escalado (tope $200k) | $800 Classic 100K (no reembolsable). Comis. 0,04%/lado + swap 0,033%/día c/4h ambos lados | Oct–Dic 202620. Descartada para bots/swing |
| Crypto Fund Trader — 2-Phase (100K) | Cripto (550–715 pares Bybit/MT5/Match-Trader) + FX/Índices | EAs sí (sin HFT, tick-scalp, arb, news-scalp) | 24/7 libre. Noticias permitidas (sin news-scalp auto) | Restringido/prohibido entre cuentas según fase | 10% estático en 2-Phase (5% diario). 1-Step: 6% trailing (bloquea en inicio) | 8% + 5%. 0 días mín. (contradicción con FAQ 5d). Tope $10.000/día o trade | 80% (90% add-on). Cada 15d operados / 30d cal. (semanal +20%). 5% comis. cripto reportada | 689 (100K 2-Phase). Comis. 0,0325%/lado. ¡ALERTA FINMA desde ago 2024! | Oct–Dic 202670. Alto riesgo contraparte |

### Tabla 2

| Mercado nuevo | Tickers CME / Dukascopy / Props | Liquidez y puerta 2× (dic 2026) | Mecanismo económico distintivo | Evidencia y veredicto escéptico |
|---|---|---|---|---|
| Russell 2000 Mini / Micro | CME RTY (5/pt, $0,50/tick); Dukascopy USSC2000.IDX; FTMO US2000.cash | Alta liquidez (RTY 3,19 bps, M2K 4,45 bps5) | Flujos Turn-of-Month distintos al S&P 500173, reconstitución anual de junio (Chinco y Sammon 2022: exceso de volumen 4,39×174) y mayor amplitud en deriva nocturna europea | Evidencia sólida como diversificador en flujos EOM/TOM y apertura europea (sin repetir rupturas de apertura RTH descartadas). Prioridad alta. |
| Cobre COMEX / Micro Cobre | CME HG (1,25/tick); Dukascopy COPPER.CMD | MHG promedia ~6.000–13.000 contratos/día (sep–dic 2026175). Puerta 2×: HG = 7,11 bps, MHG = 11,16 bps5 | Spillover nocturno SHFE (Shanghái) y spot chino hacia COMEX/LME (MDPI 2021178; estudio 2011–2025179; PLOS ONE 2026180); basis industrial | Evidencia débil para intradía (11,2 bps en MHG ahoga horizontes cortos); moderada en swing TSMOM/basis o spillover Asia→NY en HG. |
| Nikkei 225 USD / Micro Nikkei | CME NKD (2,50/tick, oct 2024181); Dukascopy JPN.IDX; FTMO JP225.cash | Liquidez crítica: MNK opera solo ~487–1.202 contratos/día en dic 2026181. Puerta 2×: NKD = 7,02 bps, MNK = 9,33 bps5 | Doble sesión de Tokio (pausa 11:00–12:30 JST), spillover NY→Tokio, sesión nocturna OSE (~30–50% volumen)183 y quanto spread USD/JPY186 | Evidencia débil en CME MNK (libro demasiado delgado para bots); más viable en CFD (JP225.cash en FundedNext/FTMO) para swing o TSMOM. |
| Cripto en CFD (FTMO / BrightFunded) | FTMO BTCUSD (30 pares), BrightFunded, Dukascopy (18 pares CFD187) | FTMO: 0,065%/lado + spread ~8 bps + swap -30%/año bilateral (~8,2 bps/día); apalanc. 1:3,33 (1:1 Swing). Puerta 2×: 54 bps intradía / 103 bps 3 días5. BrightFunded: 0,024%/lado77 | Subyacente cripto con estructura de costos y horarios OTC | Evidencia sólida de inviabilidad en FTMO: costos 4×–9× superiores a Bybit/Binance Maker. Descartar FTMO Crypto CFD; solo BrightFunded sobrevive en swing de baja rotación. |

### Tabla 3

| Familia | Nivel de evidencia | Vida útil / decaimiento | Frecuencia típica | Riesgo de cola | Datos actuales vs faltantes | Sharpe neto prudente [Opinión] | Mejor vehículo prop |
|---|---|---|---|---|---|---|---|
| 3.1 Rebalanceo EOM 60/40 | Sólida | Moderado (adelanto a T−5) | 6–12/año | Medio | Tenés (ES, ZN NT8) | 0,55–0,85 (solo ES) | Darwinex Zero / Overlay LucidFlex |
| 3.1 Pre-FOMC / Post-FOMC | Sólida (Pre decayó; Post bonos vivo) | Alto en Pre; bajo en Post bonos | 8/año | Alto en evento | Tenés (ES, ZN, 6E) + calendario FOMC | 0,20–0,40 (Pre) / 0,45–0,70 (Post) | Darwinex Zero / The5ers (>2m post) |
| 3.2 Carry + Valor FX/Futuros | Sólida histórica / débil FX reciente | Alto en FX puro post-pub | 1–4/mes | Extremo (crash carry) | Faltan curvas vencimientos / tasas FRED | 0,25–0,45 (FX) / 0,50–0,70 (multi) | Darwinex Zero Futures |
| 3.3 TSMOM diversificado | Sólida (debate vol-scaling) | Bajo (100+ años) | 2–6/mes | Bajo (sesgo positivo) | Tenés NT8/JForex (armar continuos) | 0,50–0,75 (≥12 activos) | Darwinex Zero / FundedNext / The5ers |
| 3.4 Apertura europea condicional | Sólida | Moderado (incondic. = neto neg.) | 8–12/mes | Medio-Alto | Tenés (ES, RTY M1 NT8) + VIX | 0,55–0,85 | LucidFlex / Tradeify Select Flex |
| 3.5 Relative Basis commodities | Sólida (calendario puro = débil) | Bajo en basis; alto en calendario | 1–2/mes | Alto (shocks oferta) | Faltan 2do/3er vencimiento CME | 0,55–0,85 (basis) / <0,25 (cal.) | Darwinex Zero Futures |
| 3.6 Volatilidad / VIX | Sólida en VIX; débil en VMP | Bajo en VRP; alto en VMP | Continua | Catastrófico (Volmageddon) | Faltan VX/VXM (usar VIX como filtro) | 0,50–0,80 (con cola letal) | Solo Darwinex IBKR live (o filtro índices) |
| 3.7 Gamma hedging 15:30–16:00 | Sólida | Bajo (crecimiento 0DTE) | 8–14/mes | Medio | Tenés (ES, NQ M1 NT8) + VIX/VIX1D | 0,75–1,15 | LucidFlex / Tradeify / FTMO Futures |
| 3.8 FX Fixings condicional | Sólida en mecanismo / débil incondic. | Alto si incondicional | 15–25/mes (cesta) | Bajo-Medio | Tenés (JForex M1 G6) | 0,50–0,80 (condic. EOM/alta vol) | FTMO Standard / FundedNext / The5ers |
| 3.9 Cripto flujo + post-cascada | Moderada (WP 2024–2026) | Rápido en basis (3–5% en 2026) | 15–35/mes | Muy alto (ADL/cascada) | Tenés Binance (agregar OI Bybit) | 0,60–1,05 (solo Maker) | HyroTrader (Bybit API) |
| 3.10 Mercados nuevos (RTY/HG/NKD) | Sólida en RTY; débil en HG/NKD intra | Variable | 10–25/mes | Medio-Alto | Descargar M2K, MHG, JP225 | 0,40–0,70 | LucidFlex (M2K/HG), FTMO (JP225) |

### Tabla 4

| Rank | Estrategia candidata | Evidencia | Puerta 2× (bps) | Frecuencia est. | Corr. máx. con patas actuales | Prop óptima (dic 2026) | Primer filtro (Test 0 antes de optimizar) |
|---|---|---|---|---|---|---|---|
| 1 | Gamma hedging 15:30–16:00 (ES/MES) | Sólida | 2,3–2,8 | 8–14/mes | ≤ 0,15 (A) | LucidFlex / Tradeify | Bruto 15:30–15:59 con ` |
| 2 | Apertura europea condic. (ES/M2K) | Sólida | 3,5–7,0 (ETH) | 8–12/mes | ≤ 0,25 (B) | LucidFlex / Tradeify | Spread real 01:30 ET + bruto ≥ 7 bps |
| 3 | Rebalanceo EOM 60/40 (ES/MES) | Sólida | 2,3 (swing) | 6–8/año | ≤ 0,10 | Darwinex Zero / FundedNext | Bruto T−4 a T−1 en ` |
| 4 | Cripto post-purga OI/cascada (Maker) | Moderada | 11,0–18,0 | 15–25/mes | ≤ 0,25 (C) | HyroTrader (Bybit API) | Fill rate Maker + bruto ≥ 25 bps sin 2da ola |
| 5 | Post-London Fix condic. FX G6 | Sólida/Condic. | 3,8–5,0 | 15–25/mes | ≤ 0,05 | FTMO Std / FundedNext | Spread 16:01 LDN + bruto días filtrados ≥ 7 bps |
| 6 | TSMOM multi-activo (pendiente + YZ) | Sólida | < 2,0 eq/sem | 2–6/mes | ≤ 0,25 (D) | Darwinex Zero Futures | Correlación vs pata D < 0,35 y costos de roll |
| 7 | Cripto CVD ortogonalizado (Maker) | Moderada (WP) | 18,0–22,0 | 20–30/mes | ≤ 0,35 (C) | HyroTrader (Bybit API) | Bruto L/S 24–48h ≥ 35 bps y corr. vs C < 0,40 |
| 8 | Post-FOMC drift (ZN + 6E/EURUSD) | Sólida | 3,4–9,0 | 8/año | ≤ 0,10 | Darwinex Zero / The5ers | Continuación 15:15 ET → T+10 en 2022–2026 |
| 9 | Relative Basis + Mom commodities | Sólida | 6,0–10,0 | 1–2/mes | ≤ 0,10 | Darwinex Zero Futures | Descarga F1/F2/F3 + neto 2016–2026 SR ≥ 0,45 |
| 10 | Spillover Asia→NY (HG, JP225) | Débil | 7,1–11,2 | 10–18/mes | ≤ 0,20 | LucidFlex (HG) / FTMO (JP225) | Bruto ventana 08:00–12:00 ≥ 12–15 bps |

### Tabla 5

| # | Candidata | Evidencia contraria y modo de falla más probable |
|---|---|---|
| 1 | Gamma hedging 15:30–16:00 (ES/MES) | El estudio del Cboe (ene 2025)111 demuestra que en promedio los market makers están long gamma en 0DTE (induciendo reversión). Sin un filtro que aísle efectivamente el paso a short gamma, la señal puede desaparecer o invertirse. |
| 2 | Apertura europea condicional (ES/M2K) | Boyarchenko et al. (2023)16 prueban que la estrategia incondicional rinde SR = -0,5 neto tras spread. Los ETFs dedicados (NightShares desde 202216) y el arbitraje algorítmico nocturno pueden haber erosionado la prima mientras los spreads ETH se ensanchan en sesiones volátiles. |
| 3 | Rebalanceo EOM 60/40 (ES) | Fondos de pensión ya anunciaron mover el rebalanceo a T−5 o escalonarlo hasta en 20 días (Dimensional 2025204; SCERS feb 202494). En regímenes inflacionarios donde acciones y bonos caen en paralelo (202299), el desbalance desaparece; con 6–8 eventos/año el ruido muestral domina. |
| 4 | Cripto post-purga OI/cascada (Maker) | Garcia Seuma (ago 2026)170 demuestra que ningún indicador escalar predice la severidad de una cascada; entrar antes de una segunda ola (oct 2025167, oct–nov 2026168) genera slippage violento en stops, riesgo de Auto-Deleveraging (ADL205) y selección adversa en órdenes límite Maker (se llenan cuando sigue cayendo y no se llenan en rebotes limpios). |
| 5 | Post-London Fix condicional FX G6 | Krohn, Mueller y Whelan (JF 2024)152 confirman retornos netos negativos tras costos sin filtro condicional (~2 bps medios). El filtro de estrés/fin de mes corre riesgo de sobreajuste y puede chocar con horarios de noticias US en cuentas restringidas. |
| 6 | TSMOM multi-activo (pendiente + YZ) | Huang et al. (JFE 2020)119 y Kim et al. (2016)121 cuestionan la predictibilidad direccional más allá del escalado por volatilidad; Zakamulin y Giner (2020)122 muestran >40% de probabilidad de quedar debajo del benchmark en 5–10 años, pudiendo pasar >12 meses bajo HWM sin cobrar en Darwinex Zero. |
| 7 | Cripto CVD ortogonalizado (Maker) | El estudio de EFMA 2025166 es un working paper sin simulación de ejecución Maker ni funding dinámico de 2025–2026; el ACFR165 advierte liquidaciones severas en patas cortas de altcoins por short squeezes. Alto riesgo de solapamiento con tu pata C. |
| 8 | Post-FOMC drift (ZN + 6E) | Frecuencia mínima (8 eventos/año) y posible absorción progresiva de la sorpresa por mayor transparencia de la Fed (dot plots, forward guidance y seguimiento en tiempo real de FedWatch207). |
| 9 | Relative Basis + Mom commodities | Exige múltiples vencimientos con mayor fricción de roll; shocks arancelarios y geopolíticos (cobre y energía en 2025–2026208) generan dislocaciones de curva que rompen la relación histórica inventarios–convenience yield. |
| 10 | Spillover Asia→NY (HG, JP225) | Sin evidencia revisada por pares de una regla neta ejecutable: los papers verifican transmisión de volatilidad y cointegración178, no alfa retail post-costos. Las puertas 2× de 11,2 bps (MHG) y 9,3 bps (MNK, <1.200 contratos/día5) probablemente absorben el efecto. |

### Tabla 6

| Prioridad | Fuente y costo | Series exactas a descargar | Estrategias que desbloquea |
|---|---|---|---|
| 1 (Inmediata) | NT8 (CME) — ya disponible | Velas M1 y ticks (2015–2026, sesión Globex 23h completa) de ES/MES, RTY/M2K, ZN, ZB, GC, HG/MHG, CL, HO, 6E, 6J con spread bid/ask medido a 01:30, 03:30, 08:00, 15:30 y 15:59 ET | Candidatas #1, #2, #3, #6, #8 y #10 |
| 2 (Inmediata) | JForex / Dukascopy — gratis | Velas M1 bid + ask (2015–2026) de FX G6 (EURUSD, GBPUSD, AUDUSD, USDCAD, USDCHF, USDJPY) alrededor de 15:00–18:00 Londres + USSC2000.IDX, JPN.IDX, COPPER.CMD y VOL.IDX/USD194 | Candidatas #5, #6 y #10 (y proxy VIX) |
| 3 (Inmediata) | Cboe + Fed + NYSE — CSV gratis | Series diarias de VIX, VIX3M y VIX1D; calendario oficial de comunicados/conferencias FOMC, cambios de DST US/UE y últimos días hábiles NYSE | Filtros de régimen para #1, #2, #3 y #8 |
| 4 (Media) | Binance Vision / Bybit API — gratis | Klines M15 y 1H 2020–2026 (6–7 años para superar la trampa de potencia de 39 meses) con taker_buy_base_asset_volume, open_interest_hist (Binance + Bybit), fundingRate y mark/indexPrice de top-30 perpetuos (incluyendo pares deslistados/caídos para evitar sesgo de supervivencia) | Candidatas #4 y #7 |
| 5 (Opcional / Paga) | Databento / Norgate / Barchart — pago | Curvas multi-vencimiento CME (F1, F2, F3) y series continuas ajustadas por roll (más tasas cortas FRED gratis); opcionalmente liquidaciones agregadas en CoinGlass/Tardis solo si #4 pasa el Test 0 con proxy de caída de OI | Candidatas #6 (limpia de roll) y #9 |
