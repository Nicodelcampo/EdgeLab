#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using System.IO;
using System.Linq;
using NinjaTrader.Cbi;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Strategies;
#endregion

// EdgeLabTRZV2_AntiCopy — implementación propia y limpia de NinjaScript 8 para la canasta TRZV V2
// (Ronda 2 Anti-Copy-Trading: T_V2 + R_V2 + Z_V2 [1 pata] + V_V2).
//
// NO copia código fuente de terceros ni modifica EdgeLabTRZ.cs.
// Uso en 3 etapas:
//   1. Strategy Analyzer (<= 2026-09-30, pre-holdout, VixCsvPath = C:\EdgeLab\vix_daily_preholdout.csv)
//   2. Sim101 / Demo en vivo (20 ruedas, auditoría Python <-> NT8 vía AuditCsvPath)
//   3. Cuenta real / prop firm (solo tras pasar etapa 2 y actualizar VixCsvPath diariamente)
//
// Reloj: Calculate = Calculate.OnBarClose sobre gráfico 1m. Time[0] se convierte a America/New_York;
// la decisión ocurre exactamente al cierre de la vela.
namespace NinjaTrader.NinjaScript.Strategies
{
    public class EdgeLabTRZV2_AntiCopy : Strategy
    {
        private sealed class BarAgg
        {
            public readonly int PeriodMin;
            public readonly int PhaseMin;
            private int _bucket = int.MinValue;
            public double Open, High, Low, Close, Vol;
            public bool HasBar;

            public BarAgg(int periodMin, int phaseMin)
            {
                PeriodMin = Math.Max(1, periodMin);
                PhaseMin = phaseMin;
            }

            public bool Push(int minuteKey, double o, double h, double l, double c, double v,
                out double co, out double ch, out double cl, out double cc, out double cv)
            {
                int b = (int)Math.Floor((minuteKey - PhaseMin) / (double)PeriodMin);
                bool closed = false;
                co = ch = cl = cc = cv = 0;
                if (HasBar && b != _bucket)
                {
                    co = Open; ch = High; cl = Low; cc = Close; cv = Vol;
                    closed = true;
                    HasBar = false;
                }
                if (!HasBar)
                {
                    _bucket = b;
                    Open = o; High = h; Low = l; Close = c; Vol = v;
                    HasBar = true;
                }
                else
                {
                    if (h > High) High = h;
                    if (l < Low) Low = l;
                    Close = c;
                    Vol += v;
                }
                return closed;
            }

            public void Reset() { HasBar = false; _bucket = int.MinValue; }
        }

        private sealed class ModPos
        {
            public string Module;
            public int Side; // +1 long, -1 short, 0 flat
            public int Qty;
            public double EntryPx;
            public double InitRiskPts;
            public double StopPx;
            public double TargetPx;
            public DateTime SignalEt;
            public DateTime EntryEt;
            public int CtxK;
            public string Tag;
            public bool Flat { get { return Side == 0; } }
        }

        // Zona horaria y estado diario causal
        private TimeZoneInfo _et;
        private DateTime _curTradeDate = DateTime.MinValue;
        private DateTime _prevTradeDate = DateTime.MinValue;
        private readonly Queue<double> _dailyRanges = new Queue<double>();
        private readonly Queue<double> _ayerTouchHist = new Queue<double>();
        private readonly Queue<double> _vixChgHist = new Queue<double>();
        private readonly Dictionary<DateTime, double> _vixMap = new Dictionary<DateTime, double>();
        private readonly List<double> _rthOpens = new List<double>();
        private readonly Queue<double[]> _histRthBars = new Queue<double[]>(); // para banda V_V2 (126 sesiones máx)

        private double _atr20 = double.NaN;
        private double _rthHigh = double.MinValue, _rthLow = double.MaxValue;
        private double _rthOpen = double.NaN, _rthClose = double.NaN;
        private double _prevRthOpen = double.NaN, _prevRthClose = double.NaN;
        private double _prevRthHigh = double.NaN, _prevRthLow = double.NaN;
        private double _ethOpen1800 = double.NaN;
        private bool _hasPrevRth;

        // VWAP RTH causal (+ acumulados previos para VWAP2D de Z_V2)
        private double _vwapPv, _vwapVol, _rthVwap;
        private double _prevRthPv, _prevRthVol;
        private int _vwapBelowStreak, _vwapAboveStreak;

        // Agregadores internos causales
        private BarAgg _agg3p2, _agg5, _agg7, _agg11, _agg15;

        // Contexto causal del día (ayer RTH EMA20 touches + VIX chg + noche)
        private double _ema15 = double.NaN;
        private int _todayTouches15;
        private double _prevAyerPct = double.NaN, _prevVixPct = double.NaN;
        private bool _ctxComputed;
        private bool _ctxL2, _ctxS2, _ctxL3, _ctxS3;
        private int _ctxKL, _ctxKS;

        // T_V2: PreOpen 09:00-09:15 + ORB20 09:30-09:50 (7m)
        private double _preHi = double.MinValue, _preLo = double.MaxValue;
        private double _orbHi = double.MinValue, _orbLo = double.MaxValue;
        private bool _tPreDone, _tOrbDone;
        private ModPos _posTPre = new ModPos { Module = "T_V2_PRE" };
        private ModPos _posTOrb = new ModPos { Module = "T_V2_ORB20" };

        // R_V2: 11m coprimo Keltner (C - EMA21) / (2.5 * SMA_TR14), ventana 09:35-11:30 ET
        private double _rEma = double.NaN, _rPrevC = double.NaN, _rOsc = double.NaN, _rPrevOsc = double.NaN;
        private readonly Queue<double> _rTrQ = new Queue<double>();
        private bool _rDoneToday;
        private ModPos _posR = new ModPos { Module = "R_V2" };

        // Z_V2: Trend-day exhaustion (RET>=0.65 ATR o EFF>=35% + range>=1.0 ATR), entrada 09:35 ET
        private bool _zDoneToday, _zQualify;
        private int _zFadeSide;
        private double _zTargetRef = double.NaN;
        private ModPos _posZ = new ModPos { Module = "Z_V2" };

        // V_V2: 3m+2m banda de ruido Q65m30 (lb=126) bidireccional + CONTEXTO_RUPTURA + k3=1.5x
        private readonly Dictionary<int, List<double>> _vMoveByMin = new Dictionary<int, List<double>>();
        private readonly Dictionary<int, double> _vCurMove = new Dictionary<int, double>();
        private bool _vDoneToday;
        private ModPos _posV = new ModPos { Module = "V_V2" };

        // Control de pérdida diaria máxima (realizado + flotante entre todos los módulos)
        private double _sessionRealizedUsd;
        private double _sessionRealizedPts;
        private bool _dailyLossLocked;
        private ModPos[] _allMods;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "EdgeLabTRZV2_AntiCopy";
                Description = "Implementación propia TRZV V2 Anti-Copy (T_V2 + R_V2 + Z_V2 + V_V2). Demo/Paper/Auditoría de paridad.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 5;
                EntryHandling = EntryHandling.UniqueEntries;
                IsExitOnSessionCloseStrategy = false;
                BarsRequiredToTrade = 30;
                TraceOrders = false;

                EnableT = true; EnableR = true; EnableZ = true; EnableV = true;
                QtyT = 1; QtyR = 1; QtyZ = 1; QtyV = 1;
                HardExitTimeET = 154700;
                VEarliestEntryTimeET = 95500;
                VFlattenTimeET = 154600;
                GapResetDays = 5;
                TStopAtrFrac = 0.15;
                RStopAtrFrac = 0.50;
                RKeltnerMult = 2.5;
                ZStopAtrFrac = 0.30;
                VNoiseMult = 0.30;
                VLookbackDays = 126;
                AllowOppositeReversal = false;
                DailyMaxLossUsd = 0.0;
                DailyMaxLossPoints = 0.0;
                VixCsvPath = string.Empty;
                AuditCsvPath = string.Empty;
            }
            else if (State == State.DataLoaded)
            {
                _et = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time");
                _agg3p2 = new BarAgg(3, 2);
                _agg5 = new BarAgg(5, 0);
                _agg7 = new BarAgg(7, 0);
                _agg11 = new BarAgg(11, 0);
                _agg15 = new BarAgg(15, 0);
                _allMods = new[] { _posTPre, _posTOrb, _posR, _posZ, _posV };
                LoadVixCsv();
            }
        }

        private void LoadVixCsv()
        {
            _vixMap.Clear();
            if (string.IsNullOrWhiteSpace(VixCsvPath) || !File.Exists(VixCsvPath))
                return;
            try
            {
                foreach (string line in File.ReadLines(VixCsvPath))
                {
                    if (string.IsNullOrWhiteSpace(line) || line.StartsWith("date", StringComparison.OrdinalIgnoreCase))
                        continue;
                    string[] parts = line.Split(',');
                    if (parts.Length < 2) continue;
                    DateTime d;
                    double v;
                    if (DateTime.TryParse(parts[0].Trim(), CultureInfo.InvariantCulture, DateTimeStyles.None, out d)
                        && double.TryParse(parts[1].Trim(), NumberStyles.Any, CultureInfo.InvariantCulture, out v))
                    {
                        _vixMap[d.Date] = v;
                    }
                }
            }
            catch { /* archivo VIX opcional */ }
        }

        private DateTime ToEt(DateTime t)
        {
            return TimeZoneInfo.ConvertTime(t, Core.Globals.GeneralOptions.TimeZoneInfo, _et);
        }

        private DateTime TradeDateEt(DateTime et)
        {
            return et.Hour >= 18 ? et.Date.AddDays(1) : et.Date;
        }

        private static double PctRank(Queue<double> q, double val)
        {
            if (q.Count < 20 || double.IsNaN(val)) return double.NaN;
            int le = 0;
            foreach (double x in q) if (x <= val) le++;
            return le / (double)q.Count;
        }

        private void PushQueueCap(Queue<double> q, double val, int cap)
        {
            if (double.IsNaN(val) || double.IsInfinity(val)) return;
            q.Enqueue(val);
            while (q.Count > cap) q.Dequeue();
        }

        private void RollSession(DateTime newTd)
        {
            if (_curTradeDate != DateTime.MinValue)
            {
                // Regla RANGO_MEDIO_CRUZA_HUECOS_DESC: si el salto calendario > GapResetDays, limpiar ATR20
                double gapDays = (newTd - _curTradeDate).TotalDays;
                if (gapDays > GapResetDays)
                {
                    _dailyRanges.Clear();
                    _atr20 = double.NaN;
                }
                else if (_rthHigh > _rthLow && _rthLow < double.MaxValue)
                {
                    double rng = _rthHigh - _rthLow;
                    PushQueueCap(_dailyRanges, rng, 20);
                    _atr20 = _dailyRanges.Count >= 10 ? _dailyRanges.Average() : double.NaN;
                }

                // Guardar stats RTH previos (causales)
                if (!double.IsNaN(_rthOpen) && !double.IsNaN(_rthClose) && _rthHigh > _rthLow)
                {
                    _prevRthOpen = _rthOpen;
                    _prevRthClose = _rthClose;
                    _prevRthHigh = _rthHigh;
                    _prevRthLow = _rthLow;
                    _prevRthPv = _vwapPv;
                    _prevRthVol = _vwapVol;
                    _hasPrevRth = true;
                    PushQueueCap(_ayerTouchHist, _todayTouches15, 250);
                    _prevAyerPct = PctRank(_ayerTouchHist, _todayTouches15);
                }

                // VIX previo (t-1 estricto)
                double vToday, vPrev;
                if (_vixMap.TryGetValue(_curTradeDate, out vToday) && _vixMap.TryGetValue(_prevTradeDate, out vPrev) && vPrev > 0)
                {
                    double chg = (vToday - vPrev) / vPrev;
                    PushQueueCap(_vixChgHist, chg, 250);
                    _prevVixPct = PctRank(_vixChgHist, chg);
                }

                // Guardar movimientos relativos intradía para banda V_V2
                foreach (var kv in _vCurMove)
                {
                    List<double> hist;
                    if (!_vMoveByMin.TryGetValue(kv.Key, out hist))
                    {
                        hist = new List<double>();
                        _vMoveByMin[kv.Key] = hist;
                    }
                    hist.Add(kv.Value);
                    if (hist.Count > VLookbackDays) hist.RemoveAt(0);
                }
                _vCurMove.Clear();
            }

            _prevTradeDate = _curTradeDate;
            _curTradeDate = newTd;
            _rthHigh = double.MinValue; _rthLow = double.MaxValue;
            _rthOpen = double.NaN; _rthClose = double.NaN; _ethOpen1800 = double.NaN;
            _vwapPv = 0; _vwapVol = 0; _rthVwap = double.NaN;
            _vwapAboveStreak = 0; _vwapBelowStreak = 0;
            _todayTouches15 = 0;
            _ctxComputed = false; _ctxL2 = _ctxS2 = _ctxL3 = _ctxS3 = false;
            _preHi = double.MinValue; _preLo = double.MaxValue;
            _orbHi = double.MinValue; _orbLo = double.MaxValue;
            _tPreDone = _tOrbDone = false;
            _rDoneToday = false;
            _zDoneToday = false; _zQualify = false; _zFadeSide = 0;
            _vDoneToday = false;
            _sessionRealizedUsd = 0.0;
            _sessionRealizedPts = 0.0;
            _dailyLossLocked = false;
            _agg3p2.Reset(); _agg5.Reset(); _agg7.Reset(); _agg11.Reset(); _agg15.Reset();
        }

        private void ComputeContextAt0930(double px0930)
        {
            if (_ctxComputed || double.IsNaN(_atr20) || _atr20 <= 0 || double.IsNaN(_ethOpen1800))
                return;
            double rNoche = (px0930 - _ethOpen1800) / _atr20;
            int kBase = (!double.IsNaN(_prevAyerPct) && _prevAyerPct > 0.5 ? 1 : 0)
                      + (!double.IsNaN(_prevVixPct) && _prevVixPct < 0.6 ? 1 : 0);
            _ctxKL = kBase + (rNoche > 0.10 ? 1 : 0);
            _ctxKS = kBase + (rNoche < -0.10 ? 1 : 0);
            _ctxL2 = _ctxKL >= 2; _ctxS2 = _ctxKS >= 2;
            _ctxL3 = _ctxKL >= 3; _ctxS3 = _ctxKS >= 3;
            _ctxComputed = true;

            // Evaluar calificador Z_V2 (día previo de tendencia)
            if (_hasPrevRth)
            {
                double pRng = _prevRthHigh - _prevRthLow;
                double pRet = _prevRthClose - _prevRthOpen;
                double eff = pRng > 0 ? Math.Abs(pRet) / pRng : 0.0;
                bool condRet = Math.Abs(pRet) >= 0.65 * _atr20;
                bool condEff = eff >= 0.35 && pRng >= 1.0 * _atr20;
                if (condRet || condEff)
                {
                    _zQualify = true;
                    _zFadeSide = pRet > 0 ? -1 : 1;
                    _zTargetRef = _prevRthVol > 0 ? (_prevRthPv / _prevRthVol) : 0.5 * (_prevRthHigh + _prevRthLow);
                }
            }
        }

        private void EnterMod(ModPos pos, int side, int qty, double riskPts, double entryRefPx, DateTime etNow, int ctxK)
        {
            if (!pos.Flat || side == 0 || qty <= 0 || double.IsNaN(riskPts) || riskPts <= TickSize)
                return;
            // Evitar reversiones forzadas ("Close position") de NT8 cuando otro módulo mantiene el lado opuesto
            if (!AllowOppositeReversal)
            {
                if ((side > 0 && Position.MarketPosition == MarketPosition.Short)
                    || (side < 0 && Position.MarketPosition == MarketPosition.Long))
                    return;
                if (_allMods != null)
                {
                    foreach (ModPos other in _allMods)
                    {
                        if (!other.Flat && other != pos && other.Side != side)
                            return;
                    }
                }
            }
            double stopPx = Instrument.MasterInstrument.RoundToTickSize(entryRefPx - side * riskPts);
            pos.Side = side; pos.Qty = qty; pos.EntryPx = entryRefPx;
            pos.InitRiskPts = riskPts; pos.StopPx = stopPx; pos.TargetPx = double.NaN;
            pos.SignalEt = etNow; pos.EntryEt = etNow; pos.CtxK = ctxK;
            pos.Tag = pos.Module + (side > 0 ? "_L" : "_S");
            if (side > 0)
            {
                EnterLong(qty, pos.Tag);
                ExitLongStopMarket(0, true, qty, stopPx, pos.Tag + "_SL", pos.Tag);
            }
            else
            {
                EnterShort(qty, pos.Tag);
                ExitShortStopMarket(0, true, qty, stopPx, pos.Tag + "_SL", pos.Tag);
            }
        }

        private void ExitMod(ModPos pos, double exitPx, DateTime etNow, string reason)
        {
            if (pos.Flat) return;
            double ptVal = Instrument.MasterInstrument.PointValue;
            double pts = pos.Side * (exitPx - pos.EntryPx) * pos.Qty;
            _sessionRealizedPts += pts;
            _sessionRealizedUsd += pts * ptVal;
            if (pos.Side > 0) ExitLong(pos.Qty, pos.Tag + "_" + reason, pos.Tag);
            else ExitShort(pos.Qty, pos.Tag + "_" + reason, pos.Tag);
            WriteAudit(pos, exitPx, etNow, reason);
            pos.Side = 0; pos.Qty = 0;
        }

        private void CheckStopFill(ModPos pos, double h, double l, DateTime etNow)
        {
            if (pos.Flat) return;
            double ptVal = Instrument.MasterInstrument.PointValue;
            if (pos.Side > 0 && l <= pos.StopPx)
            {
                double pts = (pos.StopPx - pos.EntryPx) * pos.Qty;
                _sessionRealizedPts += pts;
                _sessionRealizedUsd += pts * ptVal;
                WriteAudit(pos, pos.StopPx, etNow, "STOP");
                pos.Side = 0; pos.Qty = 0;
            }
            else if (pos.Side < 0 && h >= pos.StopPx)
            {
                double pts = (pos.EntryPx - pos.StopPx) * pos.Qty;
                _sessionRealizedPts += pts;
                _sessionRealizedUsd += pts * ptVal;
                WriteAudit(pos, pos.StopPx, etNow, "STOP");
                pos.Side = 0; pos.Qty = 0;
            }
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (execution == null || execution.Order == null || _allMods == null) return;
            string oName = execution.Order.Name ?? string.Empty;
            string fSig = execution.Order.FromEntrySignal ?? string.Empty;
            DateTime etFill = ToEt(time);
            double ptVal = Instrument.MasterInstrument.PointValue;

            foreach (ModPos pos in _allMods)
            {
                if (string.IsNullOrEmpty(pos.Tag)) continue;
                // Entrada real/Sim: actualizar EntryPx y EntryEt al fill efectivo
                if (!pos.Flat && oName == pos.Tag)
                {
                    pos.EntryPx = price;
                    pos.EntryEt = etFill;
                    pos.StopPx = Instrument.MasterInstrument.RoundToTickSize(price - pos.Side * pos.InitRiskPts);
                    return;
                }
                // Salida por stop del broker/Sim: contabilizar y auditar una sola vez
                if (!pos.Flat && (oName == pos.Tag + "_SL" || (fSig == pos.Tag && oName.EndsWith("_SL", StringComparison.Ordinal))))
                {
                    double pts = pos.Side * (price - pos.EntryPx) * pos.Qty;
                    _sessionRealizedPts += pts;
                    _sessionRealizedUsd += pts * ptVal;
                    WriteAudit(pos, price, etFill, "STOP_EXEC");
                    pos.Side = 0; pos.Qty = 0;
                    return;
                }
            }
        }

        private bool CheckDailyMaxLoss(double closePx, DateTime etNow)
        {
            if ((DailyMaxLossUsd <= 0 && DailyMaxLossPoints <= 0) || _dailyLossLocked)
                return _dailyLossLocked;
            double ptVal = Instrument.MasterInstrument.PointValue;
            double unrealPts = 0.0;
            foreach (ModPos pos in _allMods)
                if (!pos.Flat)
                    unrealPts += pos.Side * (closePx - pos.EntryPx) * pos.Qty;
            double totPts = _sessionRealizedPts + unrealPts;
            double totUsd = _sessionRealizedUsd + unrealPts * ptVal;
            bool hitPts = DailyMaxLossPoints > 0 && totPts <= -Math.Abs(DailyMaxLossPoints);
            bool hitUsd = DailyMaxLossUsd > 0 && totUsd <= -Math.Abs(DailyMaxLossUsd);
            if (hitPts || hitUsd)
            {
                foreach (ModPos pos in _allMods)
                    if (!pos.Flat)
                        ExitMod(pos, closePx, etNow, "DAILY_STOP");
                _dailyLossLocked = true;
            }
            return _dailyLossLocked;
        }

        private static double Quantile(List<double> values, double q)
        {
            if (values == null || values.Count == 0) return double.NaN;
            List<double> sorted = new List<double>(values);
            sorted.Sort();
            double pos = (sorted.Count - 1) * q;
            int idx = (int)Math.Floor(pos);
            double frac = pos - idx;
            if (idx + 1 < sorted.Count)
                return sorted[idx] + frac * (sorted[idx + 1] - sorted[idx]);
            return sorted[idx];
        }

        private void WriteAudit(ModPos pos, double exitPx, DateTime exitEt, string reason)
        {
            if (string.IsNullOrWhiteSpace(AuditCsvPath)) return;
            try
            {
                bool hdr = !File.Exists(AuditCsvPath);
                double rVal = pos.InitRiskPts > 0 ? pos.Side * (exitPx - pos.EntryPx) / pos.InitRiskPts : 0.0;
                using (var sw = new StreamWriter(AuditCsvPath, true))
                {
                    if (hdr)
                        sw.WriteLine("account,module,side,qty,signal_et,entry_et,entry_px,exit_et,exit_px,init_risk_pts,r_realized,ctx_k,reason");
                    sw.WriteLine(string.Format(CultureInfo.InvariantCulture,
                        "{0},{1},{2},{3},{4:yyyy-MM-dd HH:mm},{5:yyyy-MM-dd HH:mm},{6:F2},{7:yyyy-MM-dd HH:mm},{8:F2},{9:F2},{10:F4},{11},{12}",
                        Account != null ? Account.Name : "SIM", pos.Module, pos.Side, pos.Qty,
                        pos.SignalEt, pos.EntryEt, pos.EntryPx, exitEt, exitPx,
                        pos.InitRiskPts, rVal, pos.CtxK, reason));
                }
            }
            catch { }
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBar < BarsRequiredToTrade) return;
            DateTime etNow = ToEt(Time[0]);
            int hhmmss = etNow.Hour * 10000 + etNow.Minute * 100 + etNow.Second;
            int minOfDay = etNow.Hour * 60 + etNow.Minute;
            int minuteKey = (int)(etNow.Date - new DateTime(2000, 1, 1)).TotalDays * 1440 + minOfDay;

            DateTime td = TradeDateEt(etNow);
            if (td != _curTradeDate) RollSession(td);

            double o = Open[0], h = High[0], l = Low[0], c = Close[0], v = Volume[0];
            if (double.IsNaN(_ethOpen1800) && hhmmss >= 180000) _ethOpen1800 = o;

            // Reconciliar estado interno si NT8 quedó flat (evita drift tras "Close position" / sesión)
            if (Position.MarketPosition == MarketPosition.Flat && _allMods != null)
            {
                foreach (ModPos mp in _allMods)
                {
                    if (!mp.Flat && mp.EntryEt != etNow)
                    {
                        mp.Side = 0;
                        mp.Qty = 0;
                    }
                }
            }

            // Chequeo conservador de stop para auditoría interna
            CheckStopFill(_posTPre, h, l, etNow);
            CheckStopFill(_posTOrb, h, l, etNow);
            CheckStopFill(_posR, h, l, etNow);
            CheckStopFill(_posZ, h, l, etNow);
            CheckStopFill(_posV, h, l, etNow);

            // Rango pre-apertura 09:00-09:15 ET (T_V2_PRE)
            if (hhmmss >= 90000 && hhmmss < 91500)
            {
                if (h > _preHi) _preHi = h;
                if (l < _preLo) _preLo = l;
            }

            // Sesión RTH 09:30-16:00 ET
            bool inRth = hhmmss >= 93000 && hhmmss < 160000;
            if (inRth)
            {
                if (double.IsNaN(_rthOpen)) _rthOpen = o;
                _rthClose = c;
                if (h > _rthHigh) _rthHigh = h;
                if (l < _rthLow) _rthLow = l;
                if (v > 0)
                {
                    _vwapPv += ((h + l + c) / 3.0) * v;
                    _vwapVol += v;
                    _rthVwap = _vwapPv / _vwapVol;
                }
                if (!_ctxComputed && hhmmss >= 93000) ComputeContextAt0930(c);
                if (hhmmss < 95000)
                {
                    if (h > _orbHi) _orbHi = h;
                    if (l < _orbLo) _orbLo = l;
                }
                if (!double.IsNaN(_rthOpen) && _rthOpen > 0 && !_vCurMove.ContainsKey(minOfDay))
                    _vCurMove[minOfDay] = Math.Abs(c / _rthOpen - 1.0);
            }

            // Salidas duras configurables
            if (hhmmss >= VFlattenTimeET && !_posV.Flat) ExitMod(_posV, c, etNow, "VEOD");
            if (hhmmss >= HardExitTimeET)
            {
                if (!_posTPre.Flat) ExitMod(_posTPre, c, etNow, "EOD");
                if (!_posTOrb.Flat) ExitMod(_posTOrb, c, etNow, "EOD");
                if (!_posR.Flat) ExitMod(_posR, c, etNow, "EOD");
                if (!_posZ.Flat) ExitMod(_posZ, c, etNow, "EOD");
                if (!_posV.Flat) ExitMod(_posV, c, etNow, "EOD");
                return;
            }

            // Freno diario máximo de cuenta (realizado + flotante)
            if (CheckDailyMaxLoss(c, etNow)) return;

            // Agregador 15m -> conteo causal de toques EMA20 (contexto ayer)
            double co, ch, cl, cc, cv;
            if (_agg15.Push(minuteKey, o, h, l, c, v, out co, out ch, out cl, out cc, out cv) && inRth)
            {
                double a15 = 2.0 / 21.0;
                _ema15 = double.IsNaN(_ema15) ? cc : a15 * cc + (1.0 - a15) * _ema15;
                if (ch >= _ema15 && cl <= _ema15) _todayTouches15++;
            }

            // Agregador 5m -> T_V2_PRE + salidas 2-cierres VWAP RTH
            if (_agg5.Push(minuteKey, o, h, l, c, v, out co, out ch, out cl, out cc, out cv) && inRth && !double.IsNaN(_rthVwap))
            {
                if (cc > _rthVwap) { _vwapAboveStreak++; _vwapBelowStreak = 0; }
                else if (cc < _rthVwap) { _vwapBelowStreak++; _vwapAboveStreak = 0; }

                if (!_posTPre.Flat && ((_posTPre.Side > 0 && _vwapBelowStreak >= 2) || (_posTPre.Side < 0 && _vwapAboveStreak >= 2)))
                    ExitMod(_posTPre, c, etNow, "VWAP2");

                // Salida 2-cierres VWAP RTH también para V_V2
                if (!_posV.Flat && ((_posV.Side > 0 && _vwapBelowStreak >= 2) || (_posV.Side < 0 && _vwapAboveStreak >= 2)))
                    ExitMod(_posV, c, etNow, "VWAP2");

                // Z_V2 REV5: entrar en el primer cierre 5m a favor del fade (09:35-11:00 ET)
                if (EnableZ && !_zDoneToday && _zQualify && hhmmss >= 93500 && hhmmss < 110000 && !double.IsNaN(_atr20) && _atr20 > 0)
                {
                    bool revOk = (_zFadeSide > 0 && cc > co) || (_zFadeSide < 0 && cc < co);
                    if (revOk)
                    {
                        EnterMod(_posZ, _zFadeSide, QtyZ, ZStopAtrFrac * _atr20, c, etNow, 0);
                        _zDoneToday = true;
                    }
                }

                if (EnableT && !_tPreDone && hhmmss >= 93500 && hhmmss < 143000 && _preHi > _preLo && !double.IsNaN(_atr20) && _atr20 > 0)
                {
                    if (cc > _preHi && _ctxL2)
                    {
                        EnterMod(_posTPre, 1, QtyT, TStopAtrFrac * _atr20, c, etNow, _ctxKL);
                        _tPreDone = true;
                    }
                    else if (cc < _preLo && _ctxS2)
                    {
                        EnterMod(_posTPre, -1, QtyT, TStopAtrFrac * _atr20, c, etNow, _ctxKS);
                        _tPreDone = true;
                    }
                }
            }

            // Agregador 7m -> T_V2_ORB20 (09:30-09:50 ET) + salida VWAP2
            if (_agg7.Push(minuteKey, o, h, l, c, v, out co, out ch, out cl, out cc, out cv) && inRth && !double.IsNaN(_rthVwap))
            {
                if (!_posTOrb.Flat && ((_posTOrb.Side > 0 && cc < _rthVwap && _vwapBelowStreak >= 2) || (_posTOrb.Side < 0 && cc > _rthVwap && _vwapAboveStreak >= 2)))
                    ExitMod(_posTOrb, c, etNow, "VWAP2");

                if (EnableT && !_tOrbDone && hhmmss >= 95000 && hhmmss < 143000 && _orbHi > _orbLo && !double.IsNaN(_atr20) && _atr20 > 0)
                {
                    if (cc > _orbHi && _ctxL2)
                    {
                        EnterMod(_posTOrb, 1, QtyT, TStopAtrFrac * _atr20, c, etNow, _ctxKL);
                        _tOrbDone = true;
                    }
                    else if (cc < _orbLo && _ctxS2)
                    {
                        EnterMod(_posTOrb, -1, QtyT, TStopAtrFrac * _atr20, c, etNow, _ctxKS);
                        _tOrbDone = true;
                    }
                }
            }

            // Agregador 11m coprimo -> R_V2 (Keltner (C-EMA21)/(k*SMA_TR14), 09:35-11:30 ET)
            if (_agg11.Push(minuteKey, o, h, l, c, v, out co, out ch, out cl, out cc, out cv))
            {
                double a21 = 2.0 / 22.0;
                _rEma = double.IsNaN(_rEma) ? cc : a21 * cc + (1.0 - a21) * _rEma;
                double tr = double.IsNaN(_rPrevC) ? (ch - cl) : Math.Max(ch - cl, Math.Max(Math.Abs(ch - _rPrevC), Math.Abs(cl - _rPrevC)));
                _rPrevC = cc;
                PushQueueCap(_rTrQ, tr, 14);
                if (_rTrQ.Count == 14)
                {
                    double smaTr = _rTrQ.Average();
                    if (smaTr > 0)
                    {
                        _rPrevOsc = _rOsc;
                        double raw = 100.0 * (cc - _rEma) / (RKeltnerMult * smaTr);
                        _rOsc = double.IsNaN(_rOsc) ? raw : 0.5 * raw + 0.5 * _rOsc;

                        if (EnableR && !_rDoneToday && inRth && hhmmss >= 93500 && hhmmss < 113000
                            && !double.IsNaN(_rPrevOsc) && !double.IsNaN(_rthVwap) && !double.IsNaN(_atr20) && _atr20 > 0)
                        {
                            bool nearVwap = Math.Abs(cc - _rthVwap) < 2.5 * smaTr;
                            if (nearVwap && _rPrevOsc <= 100.0 && _rOsc > 100.0)
                            {
                                EnterMod(_posR, 1, QtyR, RStopAtrFrac * _atr20, c, etNow, _ctxKL);
                                _rDoneToday = true;
                            }
                            else if (nearVwap && _rPrevOsc >= -100.0 && _rOsc < -100.0)
                            {
                                EnterMod(_posR, -1, QtyR, RStopAtrFrac * _atr20, c, etNow, _ctxKS);
                                _rDoneToday = true;
                            }
                        }
                    }
                }
            }

            // Z_V2: target dinámico VWAP2D anclado a RTH previo + hoy (actualizado cada 7m)
            if (!_posZ.Flat && inRth && ((minOfDay - 570) % 7 == 6))
            {
                double totVol2d = _prevRthVol + _vwapVol;
                if (totVol2d > 0)
                    _zTargetRef = (_prevRthPv + _vwapPv) / totVol2d;
            }
            if (!_posZ.Flat && !double.IsNaN(_zTargetRef))
            {
                if ((_posZ.Side > 0 && h >= _zTargetRef) || (_posZ.Side < 0 && l <= _zTargetRef))
                    ExitMod(_posZ, _zTargetRef, etNow, "TGT_VWAP2D");
            }

            // V_V2: 3m+2m banda de ruido Q65 bidireccional (desde 09:55 ET hasta 15:46 ET) + CONTEXTO_RUPTURA + k3=1.5x
            if (_agg3p2.Push(minuteKey, o, h, l, c, v, out co, out ch, out cl, out cc, out cv)
                && inRth && !_vDoneToday && EnableV && !double.IsNaN(_rthOpen) && _rthOpen > 0
                && !double.IsNaN(_rthVwap) && !double.IsNaN(_atr20) && _atr20 > 0
                && hhmmss >= VEarliestEntryTimeET && hhmmss < VFlattenTimeET)
            {
                List<double> hist;
                if (_vMoveByMin.TryGetValue(minOfDay, out hist) && hist.Count >= 20)
                {
                    double band = Quantile(hist, 0.65) * VNoiseMult;
                    double upper = Math.Max(_rthOpen, _prevRthClose) * (1.0 + band);
                    double lower = Math.Min(_rthOpen, _prevRthClose) * (1.0 - band);
                    if (cc > upper && cc > _rthVwap && _ctxL2)
                    {
                        int q = _ctxL3 ? Math.Max(QtyV, (int)Math.Round(QtyV * 1.5)) : QtyV;
                        EnterMod(_posV, 1, q, 0.30 * _atr20, c, etNow, _ctxKL);
                        _vDoneToday = true;
                    }
                    else if (cc < lower && cc < _rthVwap && _ctxS2)
                    {
                        int q = _ctxS3 ? Math.Max(QtyV, (int)Math.Round(QtyV * 1.5)) : QtyV;
                        EnterMod(_posV, -1, q, 0.30 * _atr20, c, etNow, _ctxKS);
                        _vDoneToday = true;
                    }
                }
            }
        }

        #region Properties
        [NinjaScriptProperty][Display(Name = "Enable T_V2", GroupName = "1_Modules", Order = 1)] public bool EnableT { get; set; }
        [NinjaScriptProperty][Display(Name = "Enable R_V2", GroupName = "1_Modules", Order = 2)] public bool EnableR { get; set; }
        [NinjaScriptProperty][Display(Name = "Enable Z_V2", GroupName = "1_Modules", Order = 3)] public bool EnableZ { get; set; }
        [NinjaScriptProperty][Display(Name = "Enable V_V2", GroupName = "1_Modules", Order = 4)] public bool EnableV { get; set; }
        [NinjaScriptProperty][Range(1, 20)][Display(Name = "Qty T_V2", GroupName = "2_Sizing", Order = 1)] public int QtyT { get; set; }
        [NinjaScriptProperty][Range(1, 20)][Display(Name = "Qty R_V2", GroupName = "2_Sizing", Order = 2)] public int QtyR { get; set; }
        [NinjaScriptProperty][Range(1, 20)][Display(Name = "Qty Z_V2", GroupName = "2_Sizing", Order = 3)] public int QtyZ { get; set; }
        [NinjaScriptProperty][Range(1, 20)][Display(Name = "Qty V_V2", GroupName = "2_Sizing", Order = 4)] public int QtyV { get; set; }
        [NinjaScriptProperty][Display(Name = "Hard Exit ET (HHMMSS)", GroupName = "3_Risk", Order = 1)] public int HardExitTimeET { get; set; }
        [NinjaScriptProperty][Display(Name = "V Earliest Entry ET (HHMMSS)", GroupName = "3_Risk", Order = 2)] public int VEarliestEntryTimeET { get; set; }
        [NinjaScriptProperty][Display(Name = "V Flatten ET (HHMMSS)", GroupName = "3_Risk", Order = 3)] public int VFlattenTimeET { get; set; }
        [NinjaScriptProperty][Range(2, 10)][Display(Name = "Gap Reset Days", GroupName = "3_Risk", Order = 4)] public int GapResetDays { get; set; }
        [NinjaScriptProperty][Display(Name = "T Stop ATR Frac", GroupName = "3_Risk", Order = 5)] public double TStopAtrFrac { get; set; }
        [NinjaScriptProperty][Display(Name = "R Stop ATR Frac", GroupName = "3_Risk", Order = 6)] public double RStopAtrFrac { get; set; }
        [NinjaScriptProperty][Display(Name = "R Keltner Mult", GroupName = "3_Risk", Order = 7)] public double RKeltnerMult { get; set; }
        [NinjaScriptProperty][Display(Name = "Z Stop ATR Frac", GroupName = "3_Risk", Order = 8)] public double ZStopAtrFrac { get; set; }
        [NinjaScriptProperty][Display(Name = "V Noise Mult", GroupName = "3_Risk", Order = 9)] public double VNoiseMult { get; set; }
        [NinjaScriptProperty][Range(30, 252)][Display(Name = "V Lookback Days", GroupName = "3_Risk", Order = 10)] public int VLookbackDays { get; set; }
        [NinjaScriptProperty][Display(Name = "Allow Opposite Reversal", GroupName = "3_Risk", Order = 11)] public bool AllowOppositeReversal { get; set; }
        [NinjaScriptProperty][Range(0, 10000)][Display(Name = "Daily Max Loss USD (0=off)", GroupName = "3_Risk", Order = 12)] public double DailyMaxLossUsd { get; set; }
        [NinjaScriptProperty][Range(0, 5000)][Display(Name = "Daily Max Loss Points (0=off)", GroupName = "3_Risk", Order = 13)] public double DailyMaxLossPoints { get; set; }
        [NinjaScriptProperty][Display(Name = "VIX CSV Path (date,close)", GroupName = "4_Telemetry", Order = 1)] public string VixCsvPath { get; set; }
        [NinjaScriptProperty][Display(Name = "Audit CSV Path", GroupName = "4_Telemetry", Order = 2)] public string AuditCsvPath { get; set; }
        #endregion
    }
}
