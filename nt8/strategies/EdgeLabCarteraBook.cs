// EdgeLabCarteraBook (2026-11-25): ejecucion por estrategia sobre una cuenta neta. Cada estrategia (sleeve) del coordinador
// tiene SUS ordenes reales: entrada (mercado o stop), stop de proteccion y objetivo (OCO) y salida a mercado. La cuenta queda
// con la suma de las posiciones de las estrategias. Ventajas frente al ajuste de posicion neta al cierre de vela del
// adaptador historico: las entradas salen al cierre de la vela de la senal (no una vela despues), los stops estan en el
// broker (protegen aunque se corte la conexion) y el registro usa los precios reales de ejecucion.
// C# puro (sin tipos de NinjaTrader): el host NT8 (EdgeLabCartera.cs) implementa ICarteraGateway con ordenes unmanaged;
// el arnes tools/nt8_cartera_harness lo implementa con un broker simulado para verificar la logica fuera de NT8.
using System;
using System.Collections.Generic;

namespace NinjaTrader.NinjaScript.Strategies.EdgeLabFundedSync
{
    public enum CarteraOrderType { Market = 0, Stop = 1, Limit = 2 }
    public enum CarteraRole { Entry = 0, Stop = 1, Target = 2, Exit = 3 }
    public enum CarteraOrderStatus { Live = 0, Filled = 1, Dead = 2, Unknown = 3 }

    public interface ICarteraGateway
    {
        /// <summary>Envia la orden `tag` (nombre unico, ya registrado por el libro). side +1 compra, -1 venta.</summary>
        void Submit(CarteraBook book, string tag, CarteraRole role, string sleeveId, int side, int qty, CarteraOrderType type, double price, string oco);
        void Change(CarteraBook book, string tag, int qty, double price);
        void Cancel(CarteraBook book, string tag);
        void Log(string msg);
        /// <summary>Estado real de la orden `tag` en el broker (para no esperar avisos que NT8 puede no mandar).</summary>
        CarteraOrderStatus Status(string tag);
        /// <summary>Precio promedio y cantidad de una orden que el broker da por llenada (false si no lo sabe). Sirve para
        /// cerrar la cuenta de una orden llenada cuyo aviso de fill nunca llego al libro (2026-12-11).</summary>
        bool FillInfo(string tag, out double avgPx, out int qty);
    }

    internal sealed class SleeveExec
    {
        public string EntryTag, StopTag, TargetTag, ExitTag;
        public int EntrySide, EntryQty;
        public double EntryPrice = double.NaN, StopPx = double.NaN, TargetPx = double.NaN;
        public CarteraOrderType EntryType;
        public bool ExitRequested;
        public string ExitReason;
        public int Seq;
        public string Oco;                 // grupo OCO vivo (stop + objetivo de la posicion abierta); uno nuevo por posicion
        public bool SinObjetivo;           // el broker rechazo el objetivo: la posicion sigue con el stop y la salida de la estrategia
        public bool OcoMuerto;             // el broker cerro el grupo OCO sin pedirlo: se rearma recien en la vela siguiente
        public int VelasSalida, VelasEntrada;   // vigilante: velas que lleva una salida o una entrada a mercado sin resolverse
        public int VelasOrdenSalida;            // vigilante: velas que lleva la orden de salida a mercado enviada sin llenarse
    }

    public sealed class CarteraBook
    {
        public readonly int Index;
        public readonly string Root;
        public readonly PortfolioCoordinator Coord;
        public readonly double TickSize;
        public double LastClose = double.NaN;
        public DateTime LastNy;
        private readonly ICarteraGateway _gw;
        private readonly Dictionary<string, SleeveExec> _ex = new Dictionary<string, SleeveExec>();
        private readonly Dictionary<string, KeyValuePair<string, CarteraRole>> _tags = new Dictionary<string, KeyValuePair<string, CarteraRole>>();

        public CarteraBook(int index, string root, PortfolioCoordinator coord, double tickSize, ICarteraGateway gw, bool brokerDriven)
        {
            Index = index; Root = root; Coord = coord; TickSize = tickSize; _gw = gw;
            Coord.BrokerDriven = brokerDriven;
            foreach (string id in Coord.SleeveIds) _ex[id] = new SleeveExec();
        }

        private SleeveExec Ex(string id)
        {
            SleeveExec e;
            if (!_ex.TryGetValue(id, out e)) { e = new SleeveExec(); _ex[id] = e; }
            return e;
        }

        private double Rt(double px) { return Math.Round(px / TickSize, MidpointRounding.AwayFromZero) * TickSize; }

        /// <summary>Senales de la vela que acaba de cerrar y ordenes que corresponden.</summary>
        public void OnBar(BarTimeContext bar)
        {
            LastClose = bar.Close; LastNy = bar.CloseNy;
            Coord.FeedBar(bar);
            Sync();
            if (Coord.BrokerDriven) Vigilar();
        }

        /// <summary>Vigilante (2026-11-26, ampliado 2026-12-11). Cada vela, en modo broker:
        /// 1) una orden que el broker da por LLENADA pero cuyo aviso de fill no llego se cierra con su precio real (antes la
        ///    salida esperaba para siempre a ese stop/objetivo, o el destrabe mandaba una salida a mercado de mas);
        /// 2) una salida pedida que en 2 velas no pudo mandar su orden a mercado (stop/objetivo sin confirmar cancelacion):
        ///    se sueltan las que el broker ya no tiene, se vuelve a cancelar las vivas y se avisa con sus estados; a las 5 velas
        ///    se fuerza (comportamiento del 2026-11-26);
        /// 3) una orden de salida a mercado que no se llena en 3 velas se avisa (si el broker la rechazo o cancelo sin aviso,
        ///    la sincronizacion la suelta y la reenvia);
        /// 4) una entrada a mercado que no se resuelve en 2 velas se suelta (salvo que el broker la de por llenada: punto 1).</summary>
        public int Destrabes, FillsRecuperados, Esperas;
        private const int MaxAvisosEspera = 40;
        private void Vigilar()
        {
            foreach (string id in Coord.SleeveIds)
            {
                var sl = Coord.Sleeves[id]; var e = Ex(id);
                RecuperarFill(id, e.EntryTag); RecuperarFill(id, e.StopTag); RecuperarFill(id, e.TargetTag); RecuperarFill(id, e.ExitTag);
                if (sl.IsOpen && (e.ExitRequested || sl.PendingExitReason != null) && e.ExitTag == null)
                {
                    ++e.VelasSalida;
                    if (e.VelasSalida > 2)
                    {
                        string estados = " stop=" + Estado(e.StopTag) + " objetivo=" + Estado(e.TargetTag);
                        if (!e.ExitRequested) { e.ExitRequested = true; e.ExitReason = sl.PendingExitReason; }
                        if (e.VelasSalida <= 5)
                        {
                            if (++Esperas <= MaxAvisosEspera)
                                _gw.Log("ESPERA salida " + Root + " " + id + " " + LastNy.ToString("yyyy-MM-dd HH:mm") + " velas=" + e.VelasSalida + estados);
                            PurgarTerminada(ref e.StopTag); PurgarTerminada(ref e.TargetTag);
                            if (e.StopTag != null) _gw.Cancel(this, e.StopTag);
                            if (e.TargetTag != null) _gw.Cancel(this, e.TargetTag);
                            SyncSleeve(id);
                        }
                        else
                        {
                            Destrabes++;
                            _gw.Log("DESTRABE salida " + Root + " " + id + " " + LastNy.ToString("yyyy-MM-dd HH:mm") + estados);
                            DropTag(ref e.StopTag); DropTag(ref e.TargetTag);
                            SyncSleeve(id);
                            e.VelasSalida = 0;
                        }
                    }
                }
                else e.VelasSalida = 0;
                // una salida a mercado viva no se reenvia (si se llenara despues, sobrellenaria): solo se avisa. Una que el broker
                // ya no tiene se suelta en la sincronizacion (PurgarTerminada) y se reenvia ahi.
                if (sl.IsOpen && e.ExitTag != null)
                {
                    if (++e.VelasOrdenSalida > 3 && ++Esperas <= MaxAvisosEspera)
                        _gw.Log("ESPERA orden de salida " + Root + " " + id + " " + LastNy.ToString("yyyy-MM-dd HH:mm") + " velas=" + e.VelasOrdenSalida + " estado=" + Estado(e.ExitTag));
                }
                else e.VelasOrdenSalida = 0;
                if (!sl.IsOpen && e.EntryTag != null && e.EntryType == CarteraOrderType.Market)
                {
                    if (++e.VelasEntrada > 2)
                    {
                        Destrabes++;
                        _gw.Log("DESTRABE entrada " + Root + " " + id + " " + LastNy.ToString("yyyy-MM-dd HH:mm") + " orden " + e.EntryTag + " estado=" + Estado(e.EntryTag));
                        DropTag(ref e.EntryTag);
                        sl.HasPendingEntry = false; sl.PendingEntryIsStopOrder = false;
                        e.VelasEntrada = 0;
                    }
                }
                else e.VelasEntrada = 0;
            }
        }

        private string Estado(string tag) { return tag == null ? "-" : _gw.Status(tag).ToString(); }

        /// <summary>El broker da la orden por llenada y el libro todavia la sigue: el aviso de fill no llego. Se procesa el fill
        /// con el precio real que informa el broker, como si el aviso hubiera llegado.</summary>
        private void RecuperarFill(string id, string tag)
        {
            if (tag == null || !_tags.ContainsKey(tag) || _gw.Status(tag) != CarteraOrderStatus.Filled) return;
            double px; int qty;
            if (!_gw.FillInfo(tag, out px, out qty) || qty <= 0 || double.IsNaN(px)) return;
            FillsRecuperados++;
            _gw.Log("FILL SIN AVISO " + Root + " " + id + " " + LastNy.ToString("yyyy-MM-dd HH:mm") + " orden " + tag + " precio " + px);
            OnFilled(tag, px, qty, LastNy);
        }

        /// <summary>Contratos netos que deberia tener la cuenta en este instrumento segun las estrategias abiertas.</summary>
        public int ExpectedNet
        {
            get { int n = 0; foreach (string id in Coord.SleeveIds) { var s = Coord.Sleeves[id]; if (s.IsOpen) n += s.Side * s.Contracts; } return n; }
        }

        /// <summary>Hay una entrada o salida a mercado enviada y sin confirmar (la posicion real todavia no la refleja).</summary>
        public bool AnyMarketInFlight
        {
            get
            {
                foreach (string id in Coord.SleeveIds)
                {
                    var e = Ex(id);
                    if (e.ExitTag != null || (e.EntryTag != null && e.EntryType == CarteraOrderType.Market)) return true;
                }
                return false;
            }
        }

        public bool AnyWorkingOrOpen
        {
            get
            {
                foreach (string id in Coord.SleeveIds)
                {
                    var s = Coord.Sleeves[id]; var e = Ex(id);
                    if (s.IsOpen || e.EntryTag != null || e.StopTag != null || e.TargetTag != null || e.ExitTag != null) return true;
                }
                return false;
            }
        }

        public void Sync()
        {
            if (!Coord.BrokerDriven) return;                // simulacion virtual (historico de una corrida en vivo): sin ordenes
            foreach (string id in Coord.SleeveIds) SyncSleeve(id);
        }

        /// <summary>Si el broker ya cancelo o rechazo la orden `tag` (o no la conoce), se suelta sin esperar su aviso. Una orden
        /// llenada NO se suelta: su aviso de fill cierra la posicion (evita sobrellenar con una salida a mercado).</summary>
        private void PurgarTerminada(ref string tag)
        {
            if (tag == null) return;
            CarteraOrderStatus st = _gw.Status(tag);
            if (st == CarteraOrderStatus.Dead || st == CarteraOrderStatus.Unknown) { _tags.Remove(tag); tag = null; }
        }

        // la otra pata del OCO: el broker la cancela solo; se deja de seguir para que una reentrada no la confunda
        private void DropTag(ref string tag)
        {
            if (tag == null) return;
            string t = tag; tag = null; _tags.Remove(t);       // primero se suelta: el aviso de cancelacion ya no es de este libro
            _gw.Cancel(this, t);
        }

        /// <summary>Paso de historico (virtual) a tiempo real: arranca plano, sin posiciones ni ordenes heredadas.</summary>
        public void ResetToFlatBrokerMode()
        {
            foreach (string id in Coord.SleeveIds)
            {
                var s = Coord.Sleeves[id];
                s.IsOpen = false; s.Contracts = 0; s.HasPendingEntry = false; s.PendingEntryIsStopOrder = false;
                s.PendingExitReason = null; s.PendingAbsStop = double.NaN; s.PendingAbsTarget = double.NaN;
                s.StopPrice = double.NaN; s.TargetPrice = double.NaN; s.AppliedW = 0;
                _ex[id] = new SleeveExec();
            }
            _tags.Clear();
            Coord.BrokerDriven = true;
        }

        private int _seq, _ocoSeq, _depth;
        private void Submit(ref string campo, string id, CarteraRole role, int side, int qty, CarteraOrderType type, double price, string oco)
        {
            // el nombre se registra y se asigna al campo ANTES de enviar: NT8 puede rechazar o llenar dentro de la misma llamada
            // (2026-11-25: asignarlo despues dejaba referencias viejas y la estrategia no volvia a operar)
            string tag = Root + "|" + id + "|" + role + "|" + (++_seq).ToString(System.Globalization.CultureInfo.InvariantCulture);
            _tags[tag] = new KeyValuePair<string, CarteraRole>(id, role);
            campo = tag;
            _gw.Submit(this, tag, role, id, side, qty, type, price, oco);
        }

        private void SyncSleeve(string id)
        {
            // un rechazo o fill sincrono vuelve a entrar aca; el limite corta cualquier ida y vuelta (2026-11-25: bucle de OCO reusado)
            if (_depth > 4) { _gw.Log("AVISO sincronizacion anidada cortada en " + Root + " " + id); return; }
            _depth++;
            try { SyncSleeveCore(id); }
            finally { _depth--; }
        }

        private void SyncSleeveCore(string id)
        {
            var sl = Coord.Sleeves[id];
            var e = Ex(id);
            if (sl.IsOpen)
            {
                if (sl.PendingExitReason != null || e.ExitRequested)
                {
                    if (!e.ExitRequested) { e.ExitRequested = true; e.ExitReason = sl.PendingExitReason; }
                    if (e.StopTag != null) _gw.Cancel(this, e.StopTag);
                    if (e.TargetTag != null) _gw.Cancel(this, e.TargetTag);
                    // 2026-11-26: al cancelar una pata de un OCO, NT8 cancela la otra y puede no avisarlo al libro; se consulta el
                    // estado real en vez de esperar un aviso que no llega (la salida quedaba trabada: RQ5 0 operaciones, T 3, Z 7)
                    PurgarTerminada(ref e.StopTag); PurgarTerminada(ref e.TargetTag);
                    PurgarTerminada(ref e.ExitTag);      // 2026-12-11: una salida rechazada/cancelada sin aviso no traba la estrategia
                    // la salida a mercado sale recien cuando el broker confirmo que no queda ninguna orden de proteccion viva:
                    // si el stop se llena mientras tanto, la estrategia ya quedo cerrada y no se manda nada (sin sobrellenado)
                    if (e.StopTag == null && e.TargetTag == null && e.ExitTag == null)
                        Submit(ref e.ExitTag, id, CarteraRole.Exit, -sl.Side, sl.Contracts, CarteraOrderType.Market, double.NaN, null);
                    return;
                }
                if (e.OcoMuerto)
                {
                    PurgarTerminada(ref e.StopTag); PurgarTerminada(ref e.TargetTag);
                    if (e.StopTag != null) { _gw.Cancel(this, e.StopTag); PurgarTerminada(ref e.StopTag); if (e.StopTag != null) return; }
                    if (e.TargetTag != null) { _gw.Cancel(this, e.TargetTag); PurgarTerminada(ref e.TargetTag); if (e.TargetTag != null) return; }
                    e.OcoMuerto = false;
                }
                // un grupo OCO nuevo por posicion: NT8 rechaza un OCO que ya termino (reusarlo era el bucle del 2026-11-25)
                if (e.StopTag == null && e.TargetTag == null) e.Oco = Root + "_" + id + "_" + (++_ocoSeq).ToString(System.Globalization.CultureInfo.InvariantCulture);
                if (!double.IsNaN(sl.StopPrice))
                {
                    double sp = Rt(sl.StopPrice);
                    if (e.StopTag == null) { e.StopPx = sp; Submit(ref e.StopTag, id, CarteraRole.Stop, -sl.Side, sl.Contracts, CarteraOrderType.Stop, sp, e.Oco); }
                    else if (Math.Abs(sp - e.StopPx) > 0.5 * TickSize) { e.StopPx = sp; _gw.Change(this, e.StopTag, sl.Contracts, sp); }
                }
                if (!double.IsNaN(sl.TargetPrice) && !e.SinObjetivo && sl.IsOpen && !e.ExitRequested)
                {
                    double tp = Rt(sl.TargetPrice);
                    if (e.TargetTag == null) { e.TargetPx = tp; Submit(ref e.TargetTag, id, CarteraRole.Target, -sl.Side, sl.Contracts, CarteraOrderType.Limit, tp, e.Oco); }
                    else if (Math.Abs(tp - e.TargetPx) > 0.5 * TickSize) { e.TargetPx = tp; _gw.Change(this, e.TargetTag, sl.Contracts, tp); }
                }
                return;
            }

            if (sl.HasPendingEntry)
            {
                bool isStop = sl.PendingEntryIsStopOrder;
                int side = sl.PendingEntrySide;
                PurgarTerminada(ref e.EntryTag);         // 2026-12-11: entrada cancelada/rechazada sin aviso -> se vuelve a enviar
                if (e.EntryTag == null)
                {
                    double refPx = isStop ? sl.PendingEntryStopPrice : LastClose;
                    int qty = Coord.PlanEntryQty(sl, refPx);
                    if (qty <= 0) { sl.HasPendingEntry = false; sl.PendingEntryIsStopOrder = false; return; }
                    CarteraOrderType type = CarteraOrderType.Market;
                    double px = double.NaN;
                    if (isStop)
                    {
                        px = Rt(sl.PendingEntryStopPrice);
                        // stop ya atravesado por el cierre: en la simulacion virtual se llena en la apertura siguiente -> mercado
                        if (side * (LastClose - px) >= 0) { type = CarteraOrderType.Market; px = double.NaN; }
                        else type = CarteraOrderType.Stop;
                    }
                    e.EntrySide = side; e.EntryQty = qty; e.EntryType = type; e.EntryPrice = px;
                    Submit(ref e.EntryTag, id, CarteraRole.Entry, side, qty, type, px, null);
                }
                else if (isStop && e.EntryType == CarteraOrderType.Stop)
                {
                    double px = Rt(sl.PendingEntryStopPrice);
                    if (Math.Abs(px - e.EntryPrice) > 0.5 * TickSize) { e.EntryPrice = px; _gw.Change(this, e.EntryTag, e.EntryQty, px); }
                }
            }
            else if (e.EntryTag != null && e.EntryType != CarteraOrderType.Market)
            {
                _gw.Cancel(this, e.EntryTag);          // la estrategia retiro la entrada pendiente (o la cancelo una guarda)
                // 2026-12-11: sin esperar el aviso de cancelacion (si no llegaba, la estrategia no volvia a poner entradas)
                PurgarTerminada(ref e.EntryTag);
            }
        }

        public bool Owns(string tag) { return tag != null && _tags.ContainsKey(tag); }

        /// <summary>El broker lleno (por completo) la orden `tag` a avgPx.</summary>
        public void OnFilled(string tag, double avgPx, int qty, DateTime ny)
        {
            KeyValuePair<string, CarteraRole> m;
            if (!_tags.TryGetValue(tag, out m)) return;
            _tags.Remove(tag);
            string id = m.Key; var sl = Coord.Sleeves[id]; var e = Ex(id);
            switch (m.Value)
            {
                case CarteraRole.Entry:
                    e.EntryTag = null;
                    if (sl.IsOpen) { _gw.Log("AVISO entrada llenada con la estrategia ya abierta: " + id); break; }
                    sl.PendingEntrySide = e.EntrySide;
                    Coord.ConfirmEntry(sl, avgPx, qty, ny);
                    e.ExitRequested = false; e.ExitReason = null; e.SinObjetivo = false; e.OcoMuerto = false;
                    break;
                case CarteraRole.Stop:
                    e.StopTag = null;
                    DropTag(ref e.TargetTag);
                    if (sl.IsOpen) Coord.ConfirmExit(sl, avgPx, ny, sl.OverlayBeActivated ? "BE_STOP" : "STOP");
                    e.ExitRequested = false; e.OcoMuerto = false; e.Seq++;
                    break;
                case CarteraRole.Target:
                    e.TargetTag = null;
                    DropTag(ref e.StopTag);
                    if (sl.IsOpen) Coord.ConfirmExit(sl, avgPx, ny, "TARGET");
                    e.ExitRequested = false; e.OcoMuerto = false; e.Seq++;
                    break;
                case CarteraRole.Exit:
                    e.ExitTag = null;
                    if (sl.IsOpen) Coord.ConfirmExit(sl, avgPx, ny, e.ExitReason ?? "EXIT");
                    e.ExitRequested = false; e.ExitReason = null; e.Seq++;
                    break;
            }
            SyncSleeve(id);
        }

        /// <summary>La orden `tag` termino sin llenarse (cancelada o rechazada).</summary>
        public void OnTerminal(string tag, bool rejected)
        {
            KeyValuePair<string, CarteraRole> m;
            if (!_tags.TryGetValue(tag, out m)) return;
            _tags.Remove(tag);
            string id = m.Key; var sl = Coord.Sleeves[id]; var e = Ex(id);
            switch (m.Value)
            {
                case CarteraRole.Entry:
                    e.EntryTag = null;
                    if (rejected) _gw.Log("ENTRADA RECHAZADA " + Root + " " + id);
                    sl.HasPendingEntry = false; sl.PendingEntryIsStopOrder = false;
                    break;
                case CarteraRole.Stop:
                    e.StopTag = null;
                    if (rejected && sl.IsOpen && !e.ExitRequested)
                    {
                        _gw.Log("STOP RECHAZADO " + Root + " " + id + ": salida a mercado");
                        e.ExitRequested = true; e.ExitReason = "STOP_RECHAZADO";
                    }
                    else if (!rejected && !e.ExitRequested)
                    {
                        // cancelacion no pedida = el broker cerro el grupo OCO (normalmente porque la otra pata se lleno y el aviso
                        // del fill todavia no llego). No se toca nada ahora: si llega el fill, cierra la posicion; si no, la vela
                        // siguiente cancela lo que quede y arma un grupo nuevo.
                        e.OcoMuerto = true;
                        return;
                    }
                    break;
                case CarteraRole.Target:
                    e.TargetTag = null;
                    if (rejected)
                    {
                        // no se reenvia en la misma llamada (bucle): la posicion sigue con su stop y la salida de la estrategia
                        _gw.Log("OBJETIVO RECHAZADO " + Root + " " + id + ": sigue con el stop");
                        e.SinObjetivo = true;
                    }
                    else if (!e.ExitRequested)
                    {
                        e.OcoMuerto = true;
                        return;
                    }
                    break;
                case CarteraRole.Exit:
                    e.ExitTag = null;
                    if (rejected) _gw.Log("SALIDA RECHAZADA " + Root + " " + id + ": se reintenta en la proxima vela");
                    break;
            }
            if (!(m.Value == CarteraRole.Exit && rejected)) SyncSleeve(id);
        }

        /// <summary>Cierra todo el libro (guardas del host).</summary>
        public void FlattenAll(string reason)
        {
            Coord.ForceFlattenAll(LastClose, LastNy, reason);
            Sync();
        }
    }
}
