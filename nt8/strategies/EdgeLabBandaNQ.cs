#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using System.IO;
using System.Linq;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Strategies;
#endregion

// EdgeLabBandaNQ (version=1.0, 2026-12-22) - ruptura de la banda de ruido con salida por arrastre. Regla A2 de
// docs/research/banda_ruido_nq_20261222/EXPLORACION.md. PISTA de exploracion, NO confirmada: solo Sim/Playback/Backtest.
// Grafico: NQ o MNQ, 1 minuto, plantilla ETH (la media, el ATR y el extremo usan tambien las velas de la noche).
namespace NinjaTrader.NinjaScript.Strategies
{
    //<motor>
    /// <summary>Calculo de la senal, sin nada de NinjaTrader: se compila y se compara aparte contra Python.</summary>
    public class BandaNQMotor
    {
        public int Dias = 14, MinDias = 10, NAtr = 14, NMedia = 16, NExtremo = 8, Desde = 580, Hasta = 895;
        private readonly List<double[]> velas = new List<double[]>();      // o h l c de 5 minutos, toda la sesion
        private readonly List<double> trs = new List<double>(), medias = new List<double>();
        private readonly Queue<Dictionary<int, double>> dias = new Queue<Dictionary<int, double>>();
        private Dictionary<int, double> hoy;
        private DateTime bloque = DateTime.MinValue, fecha = DateTime.MinValue;
        private double o, h, l, c, apertura, ultimo = double.NaN, previo = double.NaN;
        private bool adentro;
        public double Atr { get; private set; }

        /// <summary>Recibe una vela de 1 minuto (hora NY de su cierre). Devuelve 1, -1 o 0 cuando se completa la de 5.</summary>
        public int Vela(DateTime cierreNy, double vo, double vh, double vl, double vc)
        {
            DateTime ini = cierreNy.AddMinutes(-1), b = ini.Date.AddMinutes((ini.Hour * 60 + ini.Minute) / 5 * 5);
            int s = 0;
            if (b != bloque)
            {
                if (bloque != DateTime.MinValue) s = Cerrar();             // falto el ultimo minuto del bloque anterior
                bloque = b; o = vo; h = vh; l = vl; c = vc;
            }
            else { h = Math.Max(h, vh); l = Math.Min(l, vl); c = vc; }
            if (cierreNy.Minute % 5 == 0) { s = Cerrar(); bloque = DateTime.MinValue; }
            return s;
        }

        public void Entro() { adentro = false; }                           // hasta volver a cerrar dentro de la banda

        private int Cerrar()
        {
            double pc = velas.Count > 0 ? velas[velas.Count - 1][3] : double.NaN;
            trs.Add(double.IsNaN(pc) ? double.NaN : Math.Max(h, pc) - Math.Min(l, pc));
            velas.Add(new[] { o, h, l, c });
            medias.Add(velas.Count >= NMedia ? velas.Skip(velas.Count - NMedia).Average(x => x[3]) : double.NaN);
            if (velas.Count > 60) { velas.RemoveAt(0); trs.RemoveAt(0); medias.RemoveAt(0); }
            int n = velas.Count, mi = bloque.Hour * 60 + bloque.Minute;
            Atr = n > NAtr ? trs.Skip(n - NAtr).Average() : double.NaN;
            if (mi < 570 || mi >= 960 || bloque.DayOfWeek == DayOfWeek.Saturday || bloque.DayOfWeek == DayOfWeek.Sunday) return 0;
            if (bloque.Date != fecha)
            {
                if (hoy != null) { dias.Enqueue(hoy); while (dias.Count > Dias) dias.Dequeue(); previo = ultimo; }
                fecha = bloque.Date; hoy = new Dictionary<int, double>(); apertura = o; adentro = true;
            }
            hoy[mi] = Math.Abs(c / apertura - 1); ultimo = c;
            double suma = 0; int k = 0; double v;
            foreach (Dictionary<int, double> d in dias) if (d.TryGetValue(mi, out v)) { suma += v; k++; }
            if (k < MinDias || double.IsNaN(previo)) return 0;
            double sig = suma / k, arriba = Math.Max(apertura, previo) * (1 + sig), abajo = Math.Min(apertura, previo) * (1 - sig);
            if (c <= arriba && c >= abajo) adentro = true;
            if (mi + 5 < Desde || mi + 5 > Hasta || !adentro || double.IsNaN(Atr) || n < NMedia + 4) return 0;
            double m = medias[n - 1], m3 = medias[n - 4], hh = double.MinValue, ll = double.MaxValue;
            for (int i = n - 1 - NExtremo; i < n - 1; i++) { hh = Math.Max(hh, velas[i][1]); ll = Math.Min(ll, velas[i][2]); }
            if (c > arriba && c > m && m > m3 && c > hh) return 1;
            if (c < abajo && c < m && m < m3 && c < ll) return -1;
            return 0;
        }
    }
    //</motor>

    public class EdgeLabBandaNQ : Strategy
    {
        private BandaNQMotor motor;
        private TimeZoneInfo zonaGrafico, ny;
        private int lado, cant, perdidas;
        private double atr, entrada, mejor, stop, riesgo;
        private DateTime fecha = DateTime.MinValue, horaEntrada;
        private bool bloqueada;
        private string csv;
        private const string SL = "BandaL", SC = "BandaC";

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "EdgeLabBandaNQ";
                Description = "Banda de ruido con arrastre (pista de exploracion, solo simulacion).";
                Calculate = Calculate.OnBarClose; EntriesPerDirection = 1; EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true; ExitOnSessionCloseSeconds = 1200; BarsRequiredToTrade = 1;
                StopAtr = 2.0; ArrastreAtr = 3.5; MaxPerdidasDia = 1; Cantidad = 1; RiesgoUSD = 0; MaxContratos = 10; FriccionPuntos = 0; GuardarCsv = true;
            }
            else if (State == State.DataLoaded)
            {
                motor = new BandaNQMotor();
                zonaGrafico = Core.Globals.GeneralOptions.TimeZoneInfo ?? TimeZoneInfo.Local; ny = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time");
                string m = Instrument.MasterInstrument.Name;
                if (m != "NQ" && m != "MNQ" || BarsPeriod.BarsPeriodType != BarsPeriodType.Minute || BarsPeriod.Value != 1)
                { bloqueada = true; Print("EdgeLabBandaNQ BLOQUEADA: usar NQ o MNQ en 1 minuto."); return; }
                string dir = Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "EdgeLab", "candidatas"); Directory.CreateDirectory(dir);
                csv = Path.Combine(dir, "BANDANQ_" + m + ".csv");
                if (GuardarCsv) File.WriteAllText(csv, "fecha,lado,entrada_ny,salida_ny,entrada,stop_inicial_pts,salida,pnl_pts,contratos,motivo" + Environment.NewLine);
            }
            else if (State == State.Realtime && Account != null && !Account.Name.StartsWith("Sim") && !Account.Name.StartsWith("Playback"))
            { bloqueada = true; Print("EdgeLabBandaNQ BLOQUEADA: regla sin confirmar, solo cuenta de simulacion."); }
        }

        private DateTime ANy(DateTime t) { return TimeZoneInfo.ConvertTime(DateTime.SpecifyKind(t, DateTimeKind.Unspecified), zonaGrafico, ny); }

        protected override void OnBarUpdate()
        {
            if (bloqueada || BarsInProgress != 0) return;
            DateTime t = ANy(Time[0]);
            if (t.Date != fecha) { fecha = t.Date; perdidas = 0; }
            int s = motor.Vela(t, Open[0], High[0], Low[0], Close[0]), min = t.Hour * 60 + t.Minute;
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                if (min >= 955 && min < 1080) { if (lado > 0) ExitLong("Cierre1555", SL); else ExitShort("Cierre1555", SC); return; }
                mejor = lado > 0 ? Math.Max(mejor, High[0]) : Math.Min(mejor, Low[0]);
                double n = mejor - lado * ArrastreAtr * atr;
                if ((n - stop) * lado > 0) { stop = n; PonerStop(); }
                return;
            }
            if (s == 0 || MaxPerdidasDia > 0 && perdidas >= MaxPerdidasDia) return;
            cant = RiesgoUSD > 0 ? Math.Min(MaxContratos, (int)Math.Floor(RiesgoUSD / (StopAtr * motor.Atr * Instrument.MasterInstrument.PointValue))) : Cantidad;
            if (cant < 1) { Print("BANDANQ;OMITIDA;menos de 1 contrato;" + t); return; }
            lado = s; atr = motor.Atr; motor.Entro();
            if (s > 0) EnterLong(cant, SL); else EnterShort(cant, SC);
        }

        private void PonerStop()
        {
            double p = Instrument.MasterInstrument.RoundToTickSize(stop);
            if (lado > 0) ExitLongStopMarket(0, true, cant, p, "Stop", SL); else ExitShortStopMarket(0, true, cant, p, "Stop", SC);
        }

        protected override void OnExecutionUpdate(Execution e, string id, double precio, int cantidad, MarketPosition mp, string orden, DateTime hora)
        {
            if (bloqueada || e.Order == null || e.Order.OrderState != OrderState.Filled) return;
            if (e.Order.Name == SL || e.Order.Name == SC)
            {
                entrada = mejor = e.Order.AverageFillPrice; riesgo = StopAtr * atr; stop = entrada - lado * riesgo; horaEntrada = ANy(hora); PonerStop();
            }
            else if (Position.MarketPosition == MarketPosition.Flat)
            {
                double sal = e.Order.AverageFillPrice, pnl = lado * (sal - entrada);
                if (pnl - FriccionPuntos < 0) perdidas++;
                if (GuardarCsv) File.AppendAllText(csv, string.Format(CultureInfo.InvariantCulture, "{0:yyyyMMdd},{1},{0:yyyy-MM-dd HH:mm:ss},{2:yyyy-MM-dd HH:mm:ss},{3},{4:F4},{5},{6:F4},{7},{8}",
                    horaEntrada, lado, ANy(hora), entrada, riesgo, sal, pnl, cant, e.Order.Name) + Environment.NewLine);
            }
        }

        #region Properties
        [NinjaScriptProperty, Range(0.1, 20), Display(Name = "Stop (ATR de 5 min)", Order = 1, GroupName = "Regla")] public double StopAtr { get; set; }
        [NinjaScriptProperty, Range(0.1, 20), Display(Name = "Arrastre (ATR de 5 min)", Order = 2, GroupName = "Regla")] public double ArrastreAtr { get; set; }
        [NinjaScriptProperty, Range(0, 20), Display(Name = "Perdidas por dia para frenar (0 = sin tope)", Order = 3, GroupName = "Regla")] public int MaxPerdidasDia { get; set; }
        [NinjaScriptProperty, Range(1, 100), Display(Name = "Cantidad fija", Order = 4, GroupName = "Tamano")] public int Cantidad { get; set; }
        [NinjaScriptProperty, Range(0, 100000), Display(Name = "Riesgo USD por operacion (0 = cantidad fija)", Order = 5, GroupName = "Tamano")] public double RiesgoUSD { get; set; }
        [NinjaScriptProperty, Range(1, 100), Display(Name = "Maximo de contratos", Order = 6, GroupName = "Tamano")] public int MaxContratos { get; set; }
        [NinjaScriptProperty, Range(0, 100), Display(Name = "Friccion en puntos (para contar perdidas)", Order = 7, GroupName = "Tamano")] public double FriccionPuntos { get; set; }
        [NinjaScriptProperty, Display(Name = "Guardar CSV en candidatas", Order = 8, GroupName = "Salida")] public bool GuardarCsv { get; set; }
        #endregion
    }
}
