//+------------------------------------------------------------------+
//| EdgeLab T+R+Z sobre US100 (grafico M1). Solo papel hasta validar. |
//| Parametros medidos en docs/research/ftmo_us100_trz_20261223.      |
//+------------------------------------------------------------------+
#property copyright "EdgeLab"
#property version   "1.00"
#property strict

#include <EdgeLabFundedSync/FS_CoordinatorAndAdapter.mqh>

input group "01. Riesgo"
input ENUM_FS_ACCOUNT_MODE InpAccountMode       = FS_MODE_EVALUATION;
input double          InpRiesgoPct         = 1.00;   // % del saldo inicial por operacion (1R)
input double          InpCorteDiaPct       = 2.50;   // corte propio del dia, % (0 = sin corte)
input double          InpMaxLotes          = 50.0;
input bool            InpSoloDemo          = true;   // no arranca en cuenta real
input group "02. Horario y ejecucion"
input ENUM_FS_TZ_MODE InpTzMode            = FS_TZ_NY_PLUS_7_ALL_YEAR;
input double          InpFriccionPts       = 1.75;
input int             InpBarrasHistoria    = 350000; // T necesita cerca de un anio para entrenar
input bool            InpNoticias          = false;  // Standard fondeada: true
input ulong           InpMagicNumber       = 910120;
input string          InpCsv               = "EdgeLab_TRZ_US100.csv";

CFundedSyncMt5Adapter g_adapter;

int OnInit()
{
   if(InpSoloDemo && AccountInfoInteger(ACCOUNT_TRADE_MODE) == ACCOUNT_TRADE_MODE_REAL)
   {
      Print("EdgeLab TRZ: cuenta real bloqueada (InpSoloDemo = true).");
      return INIT_FAILED;
   }
   bool   enables[7] = {true, true, true, false, false, false, false};   // R, Z, T
   double weights[7] = {1.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0};
   return g_adapter.InitFromPreset(
      "EL_TRZ", InpMagicNumber, FS_PRESET_CUSTOM_WEIGHTS, FS_PROP_PERSONAL_CUSTOM, InpAccountMode, FS_SIZE_PCT_INITIAL,
      InpRiesgoPct, InpRiesgoPct, 0.0, 0.0, 3.0,
      InpMaxLotes, InpMaxLotes, FS_COL_NETTING, 1640,
      false, 0.0, InpCorteDiaPct,
      false, 4.5, 0.50,
      InpNoticias, 2, "0830,1000,1400",
      InpTzMode, 2.0, 0.0, InpFriccionPts, 0.25,
      true, true, InpBarrasHistoria, false,
      false, true, InpCsv,
      enables, weights, true,
      3.0, 660, 0.50,          // R: stop 0,5 ATR20 de sesion
      15, 20, 45.0, 0.50,      // Z: eficiencia 45, stop 0,5 ATR20
      1.25, 0.0);              // T: stop 1,25 x rango, sin breakeven agregado
}

void OnTick()     { g_adapter.OnTick(); }
double OnTester() { return g_adapter.OnTesterScore(); }
