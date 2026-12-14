package jforex;

import com.dukascopy.api.*;
import java.io.*;
import java.text.SimpleDateFormat;
import java.util.*;

/**
 * EdgeLabHoldoutDownloader (2026-11-15)
 * -------------------------------------
 * Descarga en una sola corrida los ticks faltantes del holdout de Dukascopy
 * para todos los simbolos de la canasta spot de EdgeLab:
 *   USATECHIDXUSD, USA500IDXUSD, USA30IDXUSD, XAUUSD, EURUSD, GBPUSD, USDJPY
 *
 * Formato de salida compatible 1:1 con `tools/dukascopy_descarga.py::leer_jforex_bin`
 * y `edgelab/research/fuentes_ticks.py::bloques_spot_sellado`:
 *   - Binario big-endian de 32 bytes por tick en:
 *       <outDir>\<SIMBOLO>\ticks\YYYY-MM-DD.bin
 *     (long time_ms, double bid, double ask, float bid_vol, float ask_vol)
 *   - Opcionalmente CSV por dia en:
 *       <outDir>\<SIMBOLO>\csv\YYYY-MM-DD.csv
 *     (time_utc_ns,bid,ask,bid_vol,ask_vol)
 *
 * Escribe cada dia como `.part` y lo renombra al terminar: si un `.bin` ya existe y
 * tiene > 0 bytes, lo salta automaticamente (reanudacion segura).
 * Salta sabados UTC (mercado cerrado en Dukascopy).
 */
public class EdgeLabHoldoutDownloader implements IStrategy {

    @Configurable("Simbolos separados por coma; opcional SIMBOLO:desde:hasta por simbolo (vacio = usa Desde/Hasta)")
    public String symbolsCsv = "FRAIDXEUR,GBRIDXGBP,JPNIDXJPY,HKGIDXHKD,AUSIDXAUD";

    @Configurable("Desde UTC inclusive (yyyy-MM-dd)")
    public String fromDay = "2016-01-01";

    @Configurable("Hasta UTC inclusive (yyyy-MM-dd; vacio = ayer UTC)")
    public String toDay = "2026-09-30";

    @Configurable("Carpeta de DESARROLLO (dias < 2026-10-01)")
    public String outDir = "E:\\dukascopy_desarrollo";

    @Configurable("Carpeta SELLADA del holdout (dias >= 2026-10-01; debe contener HOLDOUT_SELLADO)")
    public String holdoutDir = "E:\\dukascopy_HOLDOUT_SELLADO";

    @Configurable("Solo barras M1 BID+ASK en CSV (rapido, para IBS; desmarcar para ticks .bin)")
    public boolean onlyM1 = true;

    @Configurable("Escribir .bin de 32B (formato nativo EdgeLab, si onlyM1=false)")
    public boolean writeBin = true;

    @Configurable("Escribir .csv de ticks (time_utc_ns,bid,ask,bid_vol,ask_vol, si onlyM1=false)")
    public boolean writeCsv = false;

    private static final long HOLDOUT_MS = 1790812800000L;   // 2026-10-01T00:00Z: dias UTC >= esto van a la carpeta sellada

    private IContext context;
    private IHistory history;
    private IConsole console;

    private void logStatus(String msg) {
        try {
            File dir = new File(outDir);
            dir.mkdirs();
            try (FileWriter w = new FileWriter(new File(dir, "downloader_status.log"), true)) {
                w.write(new Date().toInstant() + " [" + getClass().getSimpleName() + "] " + msg + System.lineSeparator());
            }
        } catch (Throwable ignore) {}
    }

    @Override
    public void onStart(IContext ctx) throws JFException {
        this.context = ctx;
        this.history = ctx.getHistory();
        this.console = ctx.getConsole();
        logStatus("onStart symbolsCsv=" + symbolsCsv + " onlyM1=" + onlyM1);

        Map<String, String[]> rangos = new HashMap<String, String[]>();
        StringBuilder limpio = new StringBuilder();
        for (String tok : symbolsCsv.split(",")) {
            String[] p = tok.trim().split(":", -1);
            if (p[0].isEmpty()) continue;
            if (limpio.length() > 0) limpio.append(",");
            limpio.append(p[0]);
            if (p.length == 3) rangos.put(p[0].trim().toUpperCase(Locale.ROOT).replace("/", "").replace(".", ""), new String[]{p[1].trim(), p[2].trim()});
        }
        List<Instrument> instruments = resolveInstruments(limpio.toString());
        if (instruments.isEmpty()) {
            StringBuilder idxList = new StringBuilder();
            for (Instrument x : Instrument.values()) {
                if (x.name().contains("IDX") || x.name().contains("FRA") || x.name().contains("GBR")) {
                    if (idxList.length() > 0) idxList.append(",");
                    idxList.append(x.name());
                }
            }
            String err = "EdgeLabHoldoutDownloader: ningun instrumento valido en '" + symbolsCsv + "'. Disponibles IDX: " + idxList;
            console.getErr().println(err);
            logStatus("ERROR: " + err);
            ctx.stop();
            return;
        }

        Set<Instrument> subSet = new LinkedHashSet<Instrument>(instruments);
        console.getOut().println("EdgeLabHoldoutDownloader: suscribiendo (no bloqueante) " + subSet.size() + " instrumentos: " + subSet);
        logStatus("suscribiendo " + subSet);
        try {
            ctx.setSubscribedInstruments(subSet, false);
        } catch (Throwable t) {
            console.getErr().println("Aviso setSubscribedInstruments: " + t);
            logStatus("WARN setSubscribedInstruments: " + t);
        }

        SimpleDateFormat f = new SimpleDateFormat("yyyy-MM-dd");
        f.setTimeZone(TimeZone.getTimeZone("UTC"));

        long d0;
        long d1;
        try {
            d0 = f.parse(fromDay.trim()).getTime();
            d1 = (toDay == null || toDay.trim().isEmpty())
                    ? f.parse(f.format(new Date(System.currentTimeMillis() - 86400000L))).getTime()
                    : f.parse(toDay.trim()).getTime();
            if (holdoutDir.toUpperCase(Locale.ROOT).indexOf("HOLDOUT_SELLADO") < 0) throw new Exception("holdoutDir debe contener HOLDOUT_SELLADO");
        } catch (Exception e) {
            console.getErr().println("EdgeLabHoldoutDownloader: fechas invalidas (" + fromDay + " -> " + toDay + "): " + e);
            ctx.stop();
            return;
        }

        long tGlobal = System.currentTimeMillis();
        console.getOut().println("EdgeLabHoldoutDownloader: iniciando descarga UTC [" + fromDay + " .. " + toDay + "] desarrollo=" + outDir + " holdout=" + holdoutDir);

        for (Instrument inst : instruments) {
            if (context.isStopped()) break;
            String instName = inst.name().replace("/", "");
            long dA = d0, dZ = d1;
            String[] rg = rangos.get(instName.toUpperCase(Locale.ROOT).replace(".", ""));
            if (rg != null) {
                try {
                    if (!rg[0].isEmpty()) dA = f.parse(rg[0]).getTime();
                    if (!rg[1].isEmpty()) dZ = f.parse(rg[1]).getTime();
                } catch (Exception e) { console.getErr().println("Rango invalido para " + instName); continue; }
            }
            console.getOut().println(instName + ": " + f.format(new Date(dA)) + " .. " + f.format(new Date(dZ)));
            File baseDev = new File(outDir, instName);
            File baseHo = new File(holdoutDir, instName);
            boolean selloEscrito = false;

            long tInst = System.currentTimeMillis();
            int diasOk = 0;
            long totalTicksInst = 0;

            for (long day = dA; day <= dZ; day += 86400_000L) {
                if (context.isStopped()) {
                    console.getOut().println("DETENIDA por usuario en " + instName + " " + f.format(new Date(day)));
                    break;
                }
                Calendar cal = Calendar.getInstance(TimeZone.getTimeZone("UTC"));
                cal.setTimeInMillis(day);
                if (cal.get(Calendar.DAY_OF_WEEK) == Calendar.SATURDAY) {
                    continue; // Sabado UTC: mercado cerrado
                }
                String ds = f.format(new Date(day));
                boolean esHoldout = day >= HOLDOUT_MS;
                File base = esHoldout ? baseHo : baseDev;
                if (onlyM1) {
                    new File(base, "m1").mkdirs();
                } else {
                    if (writeBin) new File(base, "ticks").mkdirs();
                    if (writeCsv) new File(base, "csv").mkdirs();
                }
                if (esHoldout && !selloEscrito) {
                    new File(holdoutDir).mkdirs();
                    try (FileWriter w = new FileWriter(new File(holdoutDir, "SELLADO.txt"), true)) {
                        w.write(new Date().toInstant() + " EdgeLabHoldoutDownloader " + instName + " desde " + ds + " - datos de HOLDOUT: no mirar; solo la apertura registrada"+System.lineSeparator());
                    } catch (IOException ignore) {}
                    selloEscrito = true;
                }
                long nTicks = onlyM1 ? bajarDiaM1(inst, instName, base, ds, day) : bajarDia(inst, instName, base, ds, day);
                if (nTicks >= 0) {
                    diasOk++;
                    totalTicksInst += nTicks;
                }
            }
            long elapsedSec = (System.currentTimeMillis() - tInst) / 1000L;
            String finMsg = "== FIN " + instName + ": " + diasOk + " dias procesados, " + totalTicksInst + " velas/ticks nuevos en " + elapsedSec + " s ==";
            console.getOut().println(finMsg);
            logStatus(finMsg);
        }

        long totalSec = (System.currentTimeMillis() - tGlobal) / 1000L;
        console.getOut().println("EdgeLabHoldoutDownloader COMPLETADO en " + totalSec + " s. Carpeta: " + outDir);
        logStatus("COMPLETADO en " + totalSec + " s");
        ctx.stop();
    }

    private List<Instrument> resolveInstruments(String csv) {
        List<Instrument> list = new ArrayList<Instrument>();
        String raw = (csv == null || csv.trim().isEmpty())
                ? "USATECHIDXUSD,USA500IDXUSD,USA30IDXUSD,XAUUSD,EURUSD,GBPUSD,USDJPY"
                : csv;
        for (String tok : raw.split(",")) {
            String s = tok.trim().toUpperCase(Locale.ROOT).replace("/", "").replace(".", "");
            if (s.isEmpty()) continue;
            if ("USATECH".equals(s) || "NQ".equals(s)) s = "USATECHIDXUSD";
            else if ("USA500".equals(s) || "ES".equals(s)) s = "USA500IDXUSD";
            else if ("USA30".equals(s) || "YM".equals(s)) s = "USA30IDXUSD";
            else if ("XAU".equals(s) || "GOLD".equals(s)) s = "XAUUSD";
            else if ("RTY".equals(s) || "RUSSELL".equals(s) || "US2000".equals(s) || "USA2000".equals(s)) s = "USSC2000IDXUSD";
            Instrument inst = null;
            try {
                inst = Instrument.valueOf(s);
            } catch (IllegalArgumentException ignore) {}
            if (inst == null) inst = Instrument.fromString(tok.trim());
            int idxPos = s.indexOf("IDX");
            if (inst == null && idxPos > 0 && idxPos + 3 < s.length() && !s.startsWith("USSC2000")) {
                inst = Instrument.fromString(s.substring(0, idxPos) + ".IDX/" + s.substring(idxPos + 3));
            }
            if (inst == null && (s.startsWith("FRA") || s.startsWith("FRC") || s.contains("CAC"))) {
                for (String alt : new String[]{"FRA.IDX/EUR", "FRC.IDX/EUR", "CAC.IDX/EUR", "FRAIDXEUR"}) {
                    inst = Instrument.fromString(alt);
                    if (inst != null) break;
                }
                if (inst == null) for (Instrument x : Instrument.values())
                    if ((x.name().contains("FRA") || x.name().contains("FRC") || x.name().contains("CAC")) && x.name().endsWith("EUR")) { inst = x; break; }
            }
            if (inst == null && (s.startsWith("GBR") || s.startsWith("UK") || s.contains("FTSE"))) {
                for (String alt : new String[]{"GBR.IDX/GBP", "UK100.IDX/GBP", "FTSE.IDX/GBP", "GBRIDXGBP"}) {
                    inst = Instrument.fromString(alt);
                    if (inst != null) break;
                }
                if (inst == null) for (Instrument x : Instrument.values())
                    if ((x.name().contains("GBR") || x.name().contains("UK") || x.name().contains("FTSE")) && x.name().endsWith("GBP")) { inst = x; break; }
            }
            if (inst == null && s.startsWith("USSC2000")) {   // Russell: el nombre exacto varia segun version de la API
                for (String alt : new String[]{"USSC2000.IDX/USD", "US2000.IDX/USD", "USA2000.IDX/USD"}) {
                    inst = Instrument.fromString(alt);
                    if (inst != null) break;
                }
                if (inst == null) for (Instrument x : Instrument.values())
                    if (x.name().contains("2000") && x.name().endsWith("USD")) { inst = x; break; }
            }
            if (inst != null && !list.contains(inst)) {
                list.add(inst);
                console.getOut().println("Instrumento resuelto: " + tok + " -> " + inst);
                logStatus("resuelto " + tok + " -> " + inst);
            } else if (inst == null) {
                console.getErr().println("Simbolo desconocido ignorado: " + tok);
                logStatus("ERROR simbolo desconocido: " + tok);
            }
        }
        return list;
    }

    private long bajarDiaM1(Instrument inst, String instName, File base, String ds, long dayStartMs) {
        File finM1 = new File(new File(base, "m1"), ds + ".csv");
        if (finM1.exists() && finM1.length() > 0) {
            return 0L;
        }
        File partM1 = new File(new File(base, "m1"), ds + ".csv.part");
        long t0 = System.currentTimeMillis();
        long count = 0L;
        boolean ok = true;
        long dayEndMs = dayStartMs + 86400_000L - 60_000L;

        BufferedWriter out = null;
        try {
            List<IBar> bids = history.getBars(inst, Period.ONE_MIN, OfferSide.BID, Filter.NO_FILTER, dayStartMs, dayEndMs);
            List<IBar> asks = history.getBars(inst, Period.ONE_MIN, OfferSide.ASK, Filter.NO_FILTER, dayStartMs, dayEndMs);
            if (bids != null && asks != null && !bids.isEmpty() && !asks.isEmpty()) {
                Map<Long, IBar> askMap = new HashMap<Long, IBar>(asks.size() * 2);
                for (IBar a : asks) askMap.put(a.getTime(), a);
                out = new BufferedWriter(new OutputStreamWriter(new FileOutputStream(partM1), "UTF-8"), 1 << 16);
                out.write("t,bo,bh,bl,bc,ao,ah,al,ac,v\n");
                for (IBar b : bids) {
                    if (b.getVolume() <= 0.0) continue;
                    IBar a = askMap.get(b.getTime());
                    if (a == null) continue;
                    out.write(Long.toString(b.getTime() / 1000L));
                    out.write(','); out.write(Double.toString(b.getOpen()));
                    out.write(','); out.write(Double.toString(b.getHigh()));
                    out.write(','); out.write(Double.toString(b.getLow()));
                    out.write(','); out.write(Double.toString(b.getClose()));
                    out.write(','); out.write(Double.toString(a.getOpen()));
                    out.write(','); out.write(Double.toString(a.getHigh()));
                    out.write(','); out.write(Double.toString(a.getLow()));
                    out.write(','); out.write(Double.toString(a.getClose()));
                    out.write(','); out.write(Double.toString(b.getVolume()));
                    out.write('\n');
                    count++;
                }
            }
        } catch (Exception e) {
            ok = false;
            console.getErr().println("Error M1 en " + instName + " " + ds + ": " + e);
        } finally {
            try { if (out != null) out.close(); } catch (IOException ignore) {}
        }

        long elapsedMs = System.currentTimeMillis() - t0;
        try (FileWriter w = new FileWriter(new File(base, "timings.csv"), true)) {
            w.write(ds + ",m1," + count + "," + elapsedMs + "," + (ok ? "ok" : "error") + "\n");
        } catch (IOException ignore) {}

        if (ok && count > 0) {
            if (finM1.exists()) finM1.delete();
            if (!partM1.renameTo(finM1)) console.getErr().println("No se pudo renombrar " + partM1);
            console.getOut().println("[OK M1] " + instName + " " + ds + " -> " + count + " velas (" + (elapsedMs / 1000.0) + " s)");
            return count;
        } else {
            if (partM1.exists()) partM1.delete();
            if (ok && count == 0) console.getOut().println("[VACIO M1] " + instName + " " + ds);
            return ok ? 0L : -1L;
        }
    }

    private long bajarDia(Instrument inst, String instName, File base, String ds, long dayStartMs) {
        File finBin = new File(new File(base, "ticks"), ds + ".bin");
        File finCsv = new File(new File(base, "csv"), ds + ".csv");

        boolean needBin = writeBin && (!finBin.exists() || finBin.length() == 0);
        boolean needCsv = writeCsv && (!finCsv.exists() || finCsv.length() == 0);
        if (!needBin && !needCsv) {
            console.getOut().println("[SKIP] " + instName + " " + ds + " ya existe.");
            return 0L;
        }

        File partBin = new File(new File(base, "ticks"), ds + ".bin.part");
        File partCsv = new File(new File(base, "csv"), ds + ".csv.part");

        long t0 = System.currentTimeMillis();
        long count = 0L;
        boolean ok = true;

        DataOutputStream outBin = null;
        BufferedWriter outCsv = null;
        try {
            if (needBin) {
                outBin = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(partBin), 1 << 20));
            }
            if (needCsv) {
                outCsv = new BufferedWriter(new OutputStreamWriter(new FileOutputStream(partCsv), "UTF-8"), 1 << 20);
                outCsv.write("time_utc_ns,bid,ask,bid_vol,ask_vol\n");
            }

            for (int h = 0; h < 24; h++) {
                if (context.isStopped()) {
                    ok = false;
                    break;
                }
                long a = dayStartMs + h * 3600_000L;
                long b = a + 3600_000L - 1L;
                List<ITick> ticks = history.getTicks(inst, a, b);
                if (ticks == null || ticks.isEmpty()) continue;

                for (ITick k : ticks) {
                    long ms = k.getTime();
                    double bid = k.getBid();
                    double ask = k.getAsk();
                    float bv = (float) k.getBidVolume();
                    float av = (float) k.getAskVolume();
                    if (outBin != null) {
                        outBin.writeLong(ms);
                        outBin.writeDouble(bid);
                        outBin.writeDouble(ask);
                        outBin.writeFloat(bv);
                        outBin.writeFloat(av);
                    }
                    if (outCsv != null) {
                        long ns = ms * 1_000_000L;
                        outCsv.write(Long.toString(ns));
                        outCsv.write(',');
                        outCsv.write(Double.toString(bid));
                        outCsv.write(',');
                        outCsv.write(Double.toString(ask));
                        outCsv.write(',');
                        outCsv.write(Float.toString(bv));
                        outCsv.write(',');
                        outCsv.write(Float.toString(av));
                        outCsv.write('\n');
                    }
                    count++;
                }
            }
        } catch (Exception e) {
            ok = false;
            console.getErr().println("Error en " + instName + " " + ds + ": " + e);
        } finally {
            try { if (outBin != null) outBin.close(); } catch (IOException ignore) {}
            try { if (outCsv != null) outCsv.close(); } catch (IOException ignore) {}
        }

        long elapsedMs = System.currentTimeMillis() - t0;
        try (FileWriter w = new FileWriter(new File(base, "timings.csv"), true)) {
            w.write(ds + ",ticks," + count + "," + elapsedMs + "," + (ok ? "ok" : "error") + "\n");
        } catch (IOException ignore) {}

        if (ok && count > 0) {
            if (needBin) {
                if (finBin.exists()) finBin.delete();
                if (!partBin.renameTo(finBin)) console.getErr().println("No se pudo renombrar " + partBin);
            }
            if (needCsv) {
                if (finCsv.exists()) finCsv.delete();
                if (!partCsv.renameTo(finCsv)) console.getErr().println("No se pudo renombrar " + partCsv);
            }
            console.getOut().println("[OK] " + instName + " " + ds + " -> " + count + " ticks (" + (elapsedMs / 1000.0) + " s)");
            return count;
        } else {
            if (partBin.exists()) partBin.delete();
            if (partCsv.exists()) partCsv.delete();
            if (ok && count == 0) {
                console.getOut().println("[VACIO] " + instName + " " + ds + " (0 ticks)");
                return 0L;
            }
            return -1L;
        }
    }

    @Override public void onTick(Instrument instrument, ITick tick) throws JFException {}
    @Override public void onBar(Instrument instrument, Period period, IBar askBar, IBar bidBar) throws JFException {}
    @Override public void onMessage(IMessage message) throws JFException {}
    @Override public void onAccount(IAccount account) throws JFException {}
    @Override public void onStop() throws JFException {}
}

