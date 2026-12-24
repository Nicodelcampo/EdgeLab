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

// EdgeLabOrbContexto (version=1.0, 2026-12-23) - ORB de 15 y 60 min de NQ con 2 de 3 contextos y salida por VWAP. Regla congelada en
// docs/research/orb_contexto_nq_rep_20261223/regla.py. REP positivo pero SIN CONFIRMAR: solo Sim/Playback/Backtest. No tiene perillas a proposito.
// Grafico: NQ o MNQ, 1 minuto, plantilla ETH, 400 dias de historia. Usa EdgeLab\datos\cboe_vol_diario.csv (tools/exportar_vix_nt8.py --bajar).
namespace NinjaTrader.NinjaScript.Strategies
{
    //<motor>
    /// <summary>Calculo de la senal, sin nada de NinjaTrader: se compila y se compara aparte contra Python.</summary>
    public class OrbContextoMotor
    {
        private const int AP = 930, NB = 78, HASTA = 66;                    // minutos y velas contados desde las 18:00 y desde las 9:30
        private readonly List<DateTime> vixDia; private readonly List<double> vix;
        private readonly List<double> rangos = new List<double>(), toques = new List<double>(), vixs = new List<double>();
        private readonly double[,] m = new double[1380, 5];
        private int n;                                                      // minutos con vela en la sesion
        private double hh, ll, ema, pv, vol, bh, bl, ultimo, primero, alto15, bajo15, alto60, bajo60;
        private double noche, atrHoy, th, tl;
        private int toca, fuera15, fuera60; private bool hayEma, ayer, calma, listo;
        public DateTime Sesion = DateTime.MinValue;
        public double Atr { get { return atrHoy; } }
        public int LadoVwap { get; private set; }                           // 1/-1: los dos ultimos cierres de 5 min del mismo lado del VWAP
        public int Contextos(int s) { return (ayer ? 1 : 0) + (calma ? 1 : 0) + (s * noche > .1 ? 1 : 0); }
        public string Detalle { get { return string.Format(CultureInfo.InvariantCulture, "ayer={0};vix={1};noche={2:F3};atr={3:F2}", ayer ? 1 : 0, calma ? 1 : 0, noche, atrHoy); } }
        public DateTime UltimoVix { get; private set; }
        private int ladoPrevio;

        public OrbContextoMotor(List<DateTime> dias, List<double> cierres) { vixDia = dias; vix = cierres; Nueva(); }

        private void Nueva()
        {
            n = 0; hh = double.MinValue; ll = double.MaxValue; hayEma = false; pv = vol = 0; bh = double.MinValue; bl = double.MaxValue; ultimo = primero = noche = atrHoy = double.NaN;
            th = double.MinValue; tl = double.MaxValue; toca = 0; fuera15 = fuera60 = 0; ayer = calma = listo = false; LadoVwap = ladoPrevio = 0; volVela = 0; bloque5 = bloque15 = -1; abierta = 0;
            alto15 = alto60 = double.MinValue; bajo15 = bajo60 = double.MaxValue;
        }
        private double volVela; private int bloque5, bloque15, abierta;

        /// <summary>Percentil del ultimo valor entre los ultimos 250 (empates a la mitad), como el rango movil de pandas. NaN con menos de 60.</summary>
        private static double Pct(List<double> x)
        {
            int k = 0; double menos = 0, igual = 0, u = x.Count > 0 ? x[x.Count - 1] : double.NaN; if (double.IsNaN(u)) return double.NaN;
            for (int i = Math.Max(0, x.Count - 250); i < x.Count; i++) { if (double.IsNaN(x[i])) continue; k++; if (x[i] < u) menos++; else if (x[i] == u) igual++; }
            return k < 60 ? double.NaN : (menos + (igual + 1) / 2) / k;
        }

        private double SaltoVix(DateTime d)
        {
            int j = vixDia.BinarySearch(d); if (j < 0) j = ~j; j--;         // ultima fila con fecha anterior a la sesion
            UltimoVix = j >= 0 ? vixDia[j] : DateTime.MinValue; return j < 1 ? double.NaN : vix[j] / vix[j - 1] - 1;
        }

        private void Quince() { if (double.IsNaN(ultimo)) return; ema = hayEma ? ema + 2.0 / 21 * (ultimo - ema) : ultimo; hayEma = true; if (bloque15 >= 62 && bloque15 < 88 && th >= ema && tl <= ema) toca++; th = double.MinValue; tl = double.MaxValue; }

        private void Terminar()
        {
            if (n >= 400) { while (bloque15 < 91) { Quince(); bloque15++; } Quince(); rangos.Add(hh - ll); toques.Add(toca); vixs.Add(SaltoVix(Sesion)); }
            foreach (List<double> x in new[] { rangos, toques, vixs }) if (x.Count > 300) x.RemoveAt(0);
        }

        private void Abrir()
        {
            listo = true; int k = rangos.Count; if (n < 400 || k < 20) return;
            atrHoy = rangos.Skip(k - 20).Average(); ayer = Pct(toques) > .5; vixs.Add(SaltoVix(Sesion)); calma = Pct(vixs) < .6; vixs.RemoveAt(vixs.Count - 1);
            noche = (ultimo - primero) / atrHoy;
        }

        /// <summary>Recibe una vela de 1 minuto (hora NY de su cierre). Devuelve el lado a tomar en la apertura del minuto siguiente, o 0.</summary>
        public int Vela(DateTime cierreNy, double o, double h, double l, double c, double v)
        {
            DateTime q = cierreNy.AddMinutes(-1).AddHours(6); int mi = q.Hour * 60 + q.Minute, s = 0; if (mi >= 1380) return 0;
            if (q.Date != Sesion) { if (Sesion != DateTime.MinValue) Terminar(); Nueva(); Sesion = q.Date; }
            if (!listo && mi >= AP) Abrir();
            if (bloque15 >= 0) while (bloque15 < mi / 15) { Quince(); bloque15++; }
            bloque15 = mi / 15;
            if (listo && abierta < NB && mi >= AP) while (abierta < Math.Min(NB, (mi - AP) / 5)) Cinco();      // velas de 5 min cuyo ultimo minuto falto
            if (double.IsNaN(primero) && mi < 60) primero = o;
            n++; hh = Math.Max(hh, h); ll = Math.Min(ll, l); th = Math.Max(th, h); tl = Math.Min(tl, l); ultimo = c;
            if (mi < AP || mi >= AP + 5 * NB) return 0;
            bh = Math.Max(bh, h); bl = Math.Min(bl, l); volVela += v; if ((mi + 1) % 5 == 0) s = Cinco(); return s;
        }

        private int Cinco()
        {
            double c = ultimo, h = Math.Max(bh, c), l = Math.Min(bl, c); int k = abierta++, s = 0; if (double.IsNaN(c)) return 0; pv += (h + l + c) / 3 * volVela; vol += volVela; bh = double.MinValue; bl = double.MaxValue; volVela = 0;
            int y = Math.Sign(c - pv / Math.Max(vol, 1)); LadoVwap = y == ladoPrevio ? y : 0; ladoPrevio = y;
            if (k >= 3 && fuera15 == 0 && (c > alto15 || c < bajo15)) { fuera15 = 1; s = c > alto15 ? 1 : -1; }
            if (k >= 12 && fuera60 == 0 && (c > alto60 || c < bajo60)) { fuera60 = 1; int z = c > alto60 ? 1 : -1; if (s == 0) s = z; }
            if (k < 3) { alto15 = Math.Max(alto15, h); bajo15 = Math.Min(bajo15, l); }
            if (k < 12) { alto60 = Math.Max(alto60, h); bajo60 = Math.Min(bajo60, l); }
            return s != 0 && k < HASTA && !double.IsNaN(atrHoy) && Contextos(s) >= 2 ? s : 0;
        }
    }
    //</motor>

    public class EdgeLabOrbContexto : Strategy
    {
        private OrbContextoMotor motor;
        private TimeZoneInfo zonaGrafico, ny;
        private SessionIterator sesiones;
        private int lado, cant;
        private double atr, entrada, stop, riesgo;
        private DateTime horaEntrada, avisada = DateTime.MinValue;
        private bool bloqueada, corta;
        private string csv, papel, detalle = "";
        private const string SL = "OrbL", SC = "OrbC";
        private static readonly string Cabecera = "fecha,lado,entrada_ny,salida_ny,entrada,riesgo_pts,salida,pnl_pts,contratos,motivo,contexto,modo" + Environment.NewLine;
        private static readonly DateTime Sellado = new DateTime(2026, 10, 1);

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "EdgeLabOrbContexto";
                Description = "ORB de NQ con contexto (sin confirmar, solo simulacion).";
                Calculate = Calculate.OnBarClose; EntriesPerDirection = 1; EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true; ExitOnSessionCloseSeconds = 1200; BarsRequiredToTrade = 1;
                Cantidad = 1; RiesgoUSD = 0; MaxContratos = 10; GuardarCsv = true;
            }
            else if (State == State.DataLoaded)
            {
                zonaGrafico = Core.Globals.GeneralOptions.TimeZoneInfo ?? TimeZoneInfo.Local; ny = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time"); sesiones = new SessionIterator(Bars);
                string m = Instrument.MasterInstrument.Name, raiz = Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "EdgeLab"), vp = Path.Combine(raiz, "datos", "cboe_vol_diario.csv");
                if (m != "NQ" && m != "MNQ" || BarsPeriod.BarsPeriodType != BarsPeriodType.Minute || BarsPeriod.Value != 1) { Bloquear("usar NQ o MNQ en 1 minuto."); return; }
                List<DateTime> d = new List<DateTime>(); List<double> v = new List<double>();
                if (File.Exists(vp)) foreach (string x in File.ReadAllLines(vp).Skip(1))
                {
                    string[] c = x.Split(','); DateTime f; double y;
                    if (c.Length > 1 && DateTime.TryParseExact(c[0].Trim(), "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out f) && double.TryParse(c[1], NumberStyles.Float, CultureInfo.InvariantCulture, out y)) { d.Add(f); v.Add(y); }
                }
                if (d.Count < 100) { Bloquear("falta el VIX en " + vp); return; }
                motor = new OrbContextoMotor(d, v); string dir = Path.Combine(raiz, "candidatas"); Directory.CreateDirectory(dir); csv = Path.Combine(dir, "ORBCONTEXTO_" + m + ".csv"); papel = Path.Combine(dir, "ORBCONTEXTO_PAPEL_" + m + ".csv");
                if (GuardarCsv) { File.WriteAllText(csv, Cabecera); if (!File.Exists(papel)) File.WriteAllText(papel, Cabecera); }      // el de papel nunca se borra
            }
            else if (State == State.Realtime && Account != null && !Account.Name.StartsWith("Sim") && !Account.Name.StartsWith("Playback")) Bloquear("regla sin confirmar, solo cuenta de simulacion.");
        }

        private void Bloquear(string porque) { bloqueada = true; Print("EdgeLabOrbContexto BLOQUEADA: " + porque); }
        private DateTime ANy(DateTime t) { return TimeZoneInfo.ConvertTime(DateTime.SpecifyKind(t, DateTimeKind.Unspecified), zonaGrafico, ny); }

        protected override void OnBarUpdate()
        {
            if (bloqueada || BarsInProgress != 0) return;
            if (Bars.IsFirstBarOfSession) { sesiones.GetNextSession(Time[0], true); corta = ANy(sesiones.ActualSessionEnd).TimeOfDay < new TimeSpan(16, 0, 0); }
            DateTime t = ANy(Time[0]); int s = motor.Vela(t, Open[0], High[0], Low[0], Close[0], Volume[0]), min = t.Hour * 60 + t.Minute;
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                bool vwap = min % 5 == 0 && motor.LadoVwap == -lado;
                if (min >= 955 && min < 1080 || vwap) { string por = vwap ? "Vwap" : "Cierre1555"; if (lado > 0) ExitLong(por, SL); else ExitShort(por, SC); }
                if (!vwap) return;
            }
            if (s == 0 || corta || State == State.Historical && motor.Sesion >= Sellado) return;    // lo sellado no se simula: desde ahi, solo en vivo
            if ((motor.Sesion - motor.UltimoVix).TotalDays > 5)
            { if (avisada != motor.Sesion) { avisada = motor.Sesion; Print("ORBCONTEXTO;SIN OPERAR;VIX viejo (" + motor.UltimoVix.ToString("yyyy-MM-dd") + ");" + t); } return; }
            cant = RiesgoUSD > 0 ? Math.Min(MaxContratos, (int)Math.Floor(RiesgoUSD / (0.4 * motor.Atr * Instrument.MasterInstrument.PointValue))) : Cantidad;
            if (cant < 1) { Print("ORBCONTEXTO;OMITIDA;menos de 1 contrato;" + t); return; }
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
                lado = e.Order.Name == SL ? 1 : -1; atr = motor.Atr; detalle = motor.Detalle; entrada = e.Order.AverageFillPrice; riesgo = 0.4 * atr; stop = entrada - lado * riesgo; horaEntrada = ANy(hora); PonerStop();
            }
            else
            {
                double sal = e.Order.AverageFillPrice;
                if (GuardarCsv) File.AppendAllText(State == State.Realtime ? papel : csv, string.Format(CultureInfo.InvariantCulture, "{0:yyyyMMdd},{1},{0:yyyy-MM-dd HH:mm:ss},{2:yyyy-MM-dd HH:mm:ss},{3},{4:F4},{5},{6:F4},{7},{8},{9},{10}",
                    horaEntrada, lado, ANy(hora), entrada, riesgo, sal, lado * (sal - entrada), cant, e.Order.Name, detalle, State) + Environment.NewLine);
            }
        }

        #region Properties
        [NinjaScriptProperty, Range(1, 100), Display(Name = "Cantidad fija", Order = 1, GroupName = "Tamano")] public int Cantidad { get; set; }
        [NinjaScriptProperty, Range(0, 100000), Display(Name = "Riesgo USD por operacion (0 = cantidad fija)", Order = 2, GroupName = "Tamano")] public double RiesgoUSD { get; set; }
        [NinjaScriptProperty, Range(1, 100), Display(Name = "Maximo de contratos", Order = 3, GroupName = "Tamano")] public int MaxContratos { get; set; }
        [NinjaScriptProperty, Display(Name = "Guardar CSV en candidatas", Order = 4, GroupName = "Salida")] public bool GuardarCsv { get; set; }
        #endregion
    }
}
