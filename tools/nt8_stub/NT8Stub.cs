// Stub mínimo de la API de NinjaTrader 8 para COMPILAR (no ejecutar) estrategias del repo con mono mcs fuera de NT8.
// Sólo firmas: atrapa errores de nombres, tipos, dependencias entre archivos y C# inválido. No reemplaza compilar en NT8
// (cubre la superficie que usan EdgeLabCartera y EdgeLabCanasta; un miembro que falte acá se agrega con la firma de la
// documentación de NT8). Uso: python tools/nt8_compilar.py
using System;
using System.Collections.Generic;

namespace System.ComponentModel.DataAnnotations
{
    public class DisplayAttribute : Attribute { public string Name { get; set; } public int Order { get; set; } public string GroupName { get; set; } public string Description { get; set; } public string ResourceType { get; set; } }
    public class RangeAttribute : Attribute { public RangeAttribute(int a, int b) { } public RangeAttribute(double a, double b) { } public RangeAttribute(Type t, string a, string b) { } }
}
namespace NinjaTrader.Core
{
    public class GeneralOptions { public TimeZoneInfo TimeZoneInfo { get; set; } public static GeneralOptions Instance = new GeneralOptions(); }
    public static class Globals { public static string UserDataDir = ""; public static GeneralOptions GeneralOptions = new GeneralOptions(); public static DateTime Now { get { return DateTime.Now; } } }
    public static class FloatingPoint { }
}
namespace NinjaTrader.Cbi
{
    public enum OrderState { Accepted, ChangePending, ChangeSubmitted, CancelPending, Cancelled, CancelSubmitted, Filled, Initialized, PartFilled, Rejected, Submitted, TriggerPending, Unknown, Working }
    public enum OrderAction { Buy, BuyToCover, Sell, SellShort }
    public enum OrderType { Limit, Market, MIT, StopMarket, StopLimit }
    public enum TimeInForce { Day, Gtc }
    public enum MarketPosition { Flat, Long, Short }
    public enum ErrorCode { NoError }
    public enum Currency { UsDollar }
    public enum AccountItem { CashValue, RealizedProfitLoss, UnrealizedProfitLoss, NetLiquidation, GrossRealizedProfitLoss, BuyingPower, TotalCashBalance }
    public class MasterInstrument { public string Name = ""; public double TickSize; public double PointValue; public double RoundToTickSize(double p) { return p; } }
    public class Instrument { public string FullName = ""; public DateTime Expiry; public MasterInstrument MasterInstrument = new MasterInstrument(); }
    public class Order
    {
        public string Name = ""; public string Oco = ""; public OrderState OrderState; public OrderType OrderType; public OrderAction OrderAction;
        public int Quantity; public int Filled; public double AverageFillPrice; public double LimitPrice; public double StopPrice;
        public Instrument Instrument; public DateTime Time; public string OrderId = "";
        public static bool IsTerminalState(OrderState s) { return s == OrderState.Cancelled || s == OrderState.Filled || s == OrderState.Rejected; }
    }
    public class Execution { public Order Order; public double Price; public int Quantity; public DateTime Time; public MarketPosition MarketPosition; public string ExecutionId = ""; public Instrument Instrument; }
    public class Position { public MarketPosition MarketPosition; public int Quantity; public double AveragePrice; public Instrument Instrument; public double GetUnrealizedProfitLoss(NinjaTrader.Cbi.PerformanceUnit u, double price = 0) { return 0; } }
    public enum PerformanceUnit { Currency, Percent, Pips, Points, Ticks }
    public class Account
    {
        public string Name = ""; public List<Position> Positions = new List<Position>(); public List<Order> Orders = new List<Order>();
        public double Get(AccountItem item, Currency c) { return 0; }
        public void Flatten(ICollection<Instrument> instruments) { }
        public void Cancel(IEnumerable<Order> orders) { }
        public static List<Account> All = new List<Account>();
    }
}
namespace NinjaTrader.Data
{
    public enum BarsPeriodType { Tick, Volume, Range, Second, Minute, Day, Week, Month, Year }
    public class BarsPeriod { public BarsPeriodType BarsPeriodType; public int Value; }
    public class Bars
    {
        public NinjaTrader.Cbi.Instrument Instrument = new NinjaTrader.Cbi.Instrument(); public BarsPeriod BarsPeriod = new BarsPeriod();
        public bool IsLastBarOfSession; public bool IsFirstBarOfSession; public int Count;
        public DateTime GetTime(int i) { return DateTime.MinValue; } public double GetClose(int i) { return 0; }
    }
    public class SessionIterator { public SessionIterator(Bars b) { } public DateTime ActualSessionBegin; public DateTime ActualSessionEnd; public DateTime ActualTradingDayExchange; public bool GetNextSession(DateTime t, bool b) { return true; } public DateTime GetTradingDay(DateTime t) { return t; } }
}
namespace NinjaTrader.Gui.Tools { }
namespace NinjaTrader.NinjaScript
{
    using NinjaTrader.Cbi; using NinjaTrader.Data;
    public enum State { SetDefaults, Configure, Active, DataLoaded, Historical, Transition, Realtime, Terminated, Finalized }
    public enum Calculate { OnBarClose, OnEachTick, OnPriceChange }
    public enum StartBehavior { AdoptAccountPosition, ImmediatelySubmit, ImmediatelySubmitSynchronizeAccount, WaitUntilFlat, WaitUntilFlatSynchronizeAccount }
    public enum RealtimeErrorHandling { IgnoreAllErrors, StopCancelClose, StopCancelCloseIgnoreRejects }
    public enum MaximumBarsLookBack { Infinite, TwoHundredFiftySix }
    public enum EntryHandling { AllEntries, UniqueEntries }
    public enum StopTargetHandling { ByStrategyPosition, PerEntryExecution }
    public enum OrderFillResolution { Standard, High }
    public enum TextPosition { BottomLeft, BottomRight, Center, TopLeft, TopRight }
    public class NinjaScriptPropertyAttribute : Attribute { }
    public class PropertyEditorAttribute : Attribute { public PropertyEditorAttribute(string s) { } }
    public class Series<T> { public T this[int i] { get { return default(T); } set { } } }
    public class SeriesArray<T> { public Series<T> this[int i] { get { return new Series<T>(); } } }
    public class NinjaScriptBase
    {
        public State State; public string Name = ""; public string Description = "";
        public void Print(object o) { }
        protected virtual void OnStateChange() { }
        protected virtual void OnBarUpdate() { }
    }
    public class PositionCollection : List<Position> { }
    public class SystemPerformance { }
}
namespace NinjaTrader.NinjaScript.DrawingTools
{
    public class TextFixed { }
    public static class Draw { public static TextFixed TextFixed(NinjaTrader.NinjaScript.NinjaScriptBase owner, string tag, string text, NinjaTrader.NinjaScript.TextPosition pos) { return null; } }
}
namespace NinjaTrader.NinjaScript.Strategies
{
    using NinjaTrader.Cbi; using NinjaTrader.Data; using NinjaTrader.NinjaScript;
    public class Strategy : NinjaScriptBase
    {
        public Calculate Calculate; public bool IsUnmanaged; public bool IsExitOnSessionCloseStrategy; public int ExitOnSessionCloseSeconds;
        public StartBehavior StartBehavior; public RealtimeErrorHandling RealtimeErrorHandling; public TimeInForce TimeInForce; public int BarsRequiredToTrade;
        public MaximumBarsLookBack MaximumBarsLookBack; public int Slippage; public EntryHandling EntryHandling; public int EntriesPerDirection;
        public bool TraceOrders; public bool IsInstantiatedOnEachOptimizationIteration; public bool IsFillLimitOnTouch; public OrderFillResolution OrderFillResolution;
        public StopTargetHandling StopTargetHandling; public int DefaultQuantity; public bool IncludeCommission; public bool IsOverlay; public bool IncludeTradeHistoryInBacktest;
        public Instrument Instrument; public Account Account; public Bars Bars; public Bars[] BarsArray = new Bars[0]; public int BarsInProgress; public int CurrentBar; public int[] CurrentBars = new int[0];
        public SeriesArray<DateTime> Times = new SeriesArray<DateTime>(); public SeriesArray<double> Opens = new SeriesArray<double>(), Highs = new SeriesArray<double>(), Lows = new SeriesArray<double>(), Closes = new SeriesArray<double>(), Volumes = new SeriesArray<double>();
        public Series<DateTime> Time = new Series<DateTime>(); public Series<double> Open = new Series<double>(), High = new Series<double>(), Low = new Series<double>(), Close = new Series<double>(), Volume = new Series<double>();
        public Position Position = new Position(); public Position[] Positions = new Position[0]; public SystemPerformance SystemPerformance;
        public double TickSize; public bool IgnoreOverfill; public Instrument[] Instruments = new Instrument[0];
        public Order EnterLong(int bip, int qty, string signal) { return null; } public Order EnterShort(int bip, int qty, string signal) { return null; }
        public Order EnterLong(int qty, string signal) { return null; } public Order EnterShort(int qty, string signal) { return null; }
        public Order ExitLong(int bip, int qty, string signal, string fromEntry) { return null; } public Order ExitShort(int bip, int qty, string signal, string fromEntry) { return null; }
        public Order ExitLongStopMarket(int bip, bool live, int qty, double stop, string signal, string fromEntry) { return null; }
        public Order ExitShortStopMarket(int bip, bool live, int qty, double stop, string signal, string fromEntry) { return null; }
        public Order ExitLongLimit(int bip, bool live, int qty, double limit, string signal, string fromEntry) { return null; }
        public Order ExitShortLimit(int bip, bool live, int qty, double limit, string signal, string fromEntry) { return null; }
        public void AddDataSeries(string instrumentName, BarsPeriodType t, int v) { }
        public void AddDataSeries(BarsPeriodType t, int v) { }
        public Order SubmitOrderUnmanaged(int bip, OrderAction a, OrderType t, int qty, double limit, double stop, string oco, string name) { return new Order(); }
        public void ChangeOrder(Order o, int qty, double limit, double stop) { }
        public void CancelOrder(Order o) { }
        public void CloseStrategy(string s) { }
        protected virtual void OnOrderUpdate(Order order, double limitPrice, double stopPrice, int quantity, int filled, double averageFillPrice, OrderState orderState, DateTime time, ErrorCode error, string comment) { }
        protected virtual void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity, MarketPosition marketPosition, string orderId, DateTime time) { }
        protected virtual void OnPositionUpdate(Position position, double averagePrice, int quantity, MarketPosition marketPosition) { }
    }
}
