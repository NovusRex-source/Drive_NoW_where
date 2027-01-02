// Fahrten auf microSD: eine CSV pro Zündungszyklus, dazu eine JSON-Zusammenfassung.
// Hartes Abschalten: CSV alle 5 s gesichert, JSON alle 30 s, beim nächsten Start aus der CSV fertig berechnet.

#include "app.h"
#include "storage.h"
#ifndef SIM_SD
#include <ff.h>
#endif
#include <SPI.h>
#include <ArduinoJson.h>
#include <vector>

static const char* CSV_HEADER = "ts,lat,lon,alt,speed_kmh,heading,sats,pdop,vbat,ibat,lean,rpm,temp";

struct Row {
  uint32_t t = 0;
  bool pos = false;
  double lat = 0, lon = 0;
  float kmh = 0, vbat = 0, lean = 0;
  bool hasLean = false;
};

// Wird live beim Schreiben und beim Abschliessen aus der CSV gleich berechnet
struct TripStats {
  uint32_t start = 0, end = 0, moving = 0, pT = 0;
  double dist = 0, sLat = 0, sLon = 0, eLat = 0, eLon = 0, pLat = 0, pLon = 0;
  float maxKmh = 0, vmin = 99, vmax = 0, leanMax = 0, pKmh = 0;
  bool hasPos = false, prevPos = false;

  // gibt die zusätzliche Strecke in m zurück
  double add(const Row& r) {
    double d = 0;
    if (!start) start = r.t;
    uint32_t dt = (pT && r.t > pT && r.t - pT <= 5) ? r.t - pT : 0;
    end = r.t;
    if (r.vbat > 5) {
      vmin = min(vmin, r.vbat);
      vmax = max(vmax, r.vbat);
    }
    if (r.pos) {
      if (!hasPos) { sLat = r.lat; sLon = r.lon; hasPos = true; }
      eLat = r.lat; eLon = r.lon;
      if (prevPos && (r.kmh > MOVING_KMH || pKmh > MOVING_KMH) && r.t > pT && r.t - pT <= 10) {
        double h = haversine(pLat, pLon, r.lat, r.lon);
        if (h / (r.t - pT) < 70) d = h;   // Sprünge über 250 km/h verwerfen
      }
      if (r.kmh > maxKmh) maxKmh = r.kmh;
      if (r.kmh > MOVING_KMH) moving += dt;
      pLat = r.lat; pLon = r.lon; pKmh = r.kmh;
    } else {
      pKmh = 0;
    }
    prevPos = r.pos;
    if (r.hasLean) leanMax = max(leanMax, fabsf(r.lean));
    pT = r.t;
    dist += d;
    return d;
  }
};

static File csv;
static String tripName;
static TripStats stats;
static uint32_t lastFlush = 0, lastJson = 0;

static String csvPath(const String& n) { return "/trips/" + n + ".csv"; }
static String jsonPath(const String& n) { return "/trips/" + n + ".json"; }

#ifndef SIM_SD
// Lesen allein genügt nicht: kleine Datei schreiben, zurücklesen, löschen
static bool sdWriteTest() {
  const char* path = "/schreib.tst";
  const char* text = "Drive NoW where";
  File f = STORE.open(path, FILE_WRITE);
  if (!f) { Serial.println("SD: Datei lässt sich nicht anlegen"); return false; }
  size_t n = f.print(text);
  f.close();
  f = STORE.open(path);
  String back = f ? f.readString() : String();
  if (f) f.close();
  STORE.remove(path);
  if (n == strlen(text) && back == text) return true;
  Serial.printf("SD: Schreibtest falsch, %u geschrieben, %u gelesen\n", (unsigned)n, back.length());
  return false;
}
#endif

// Löscht die ganze Karte und legt ein neues Dateisystem an. Danach startet der ESP neu.
String sdFormat() {
#ifdef SIM_SD
  return "ERR nur mit echter SD-Karte";
#else
  Guard g(sdLock);
  if (STORE.cardType() == CARD_NONE) return "ERR keine SD-Karte";
  const size_t size = 4096;
  void* work = malloc(size);
  if (!work) return "ERR zu wenig Speicher";
  if (csv) csv.close();
  MKFS_PARM opt = {FM_FAT | FM_FAT32, 0, 0, 0, 0};
  FRESULT res = f_mkfs("0:", &opt, work, size);   // einziges FAT-Laufwerk
  free(work);
  if (res != FR_OK) return "ERR Formatieren fehlgeschlagen, Code " + String((int)res);
  reqReboot = true;
  return "OK Karte formatiert, Neustart";
#endif
}

bool sdBegin() {
#ifdef SIM_SD
  // true: beim ersten Start formatieren
  if (!STORE.begin(true)) {
    Serial.println("SD (simuliert): LittleFS lässt sich nicht einbinden");
    return false;
  }
  STORE.mkdir("/trips");
  STORE.mkdir("/uploaded");
  Serial.printf("SD (simuliert, Flash): ok, %u von %u KB frei\n",
                (unsigned)((STORE.totalBytes() - STORE.usedBytes()) / 1024), (unsigned)(STORE.totalBytes() / 1024));
#else
  SPI.begin(PIN_SD_SCK, PIN_SD_MISO, PIN_SD_MOSI, PIN_SD_CS);
  bool mounted = false, writable = false;
  for (uint32_t hz : {(uint32_t)SD_HZ, (uint32_t)4000000, (uint32_t)1000000}) {   // bei schlechter Leitung langsamer
    STORE.end();
    if (!STORE.begin(PIN_SD_CS, SPI, hz)) continue;
    mounted = true;
    writable = sdWriteTest();
    Serial.printf("SD: %lu MHz, Schreibtest %s\n", (unsigned long)(hz / 1000000), writable ? "ok" : "FEHLER");
    if (writable) break;
  }
  if (!mounted) {
    Serial.println("SD: keine Karte (FAT32 formatiert?)");
    return false;
  }
  if (!writable) {
    if (STORE.totalBytes() - STORE.usedBytes() < 65536) Serial.println("SD: Karte ist voll");
    Serial.printf("SD: lesbar, aber nicht beschreibbar (Typ %d, %llu MB, belegt %llu von %llu MB)\n", (int)STORE.cardType(),
                  STORE.cardSize() >> 20, STORE.usedBytes() >> 20, STORE.totalBytes() >> 20);
    return false;
  }
  STORE.mkdir("/trips");
  STORE.mkdir("/uploaded");
  Serial.printf("SD: ok, %llu MB\n", STORE.cardSize() / (1024 * 1024));
#endif
  return true;
}

static float r1(double x) { return roundf(x * 10) / 10.0f; }
static float r2(double x) { return roundf(x * 100) / 100.0f; }

static void writeSummary(const String& name, const TripStats& s, float crank, bool final) {
  JsonDocument d;
  d["start"] = isoTime(s.start);
  d["end"] = isoTime(s.end);
  d["distance_km"] = r2(s.dist / 1000.0);
  d["duration_s"] = s.end - s.start;
  d["moving_s"] = s.moving;
  d["avg_kmh"] = s.moving ? r1(s.dist / s.moving * 3.6) : 0;
  d["max_kmh"] = r1(s.maxKmh);
  if (s.vmax > 0) {
    d["vbat_min"] = r2(s.vmin);
    d["vbat_max"] = r2(s.vmax);
  }
  if (crank > 0) d["vbat_crank_min"] = r2(crank);
  if (s.leanMax > 0) d["lean_max"] = r1(s.leanMax);
  if (s.hasPos) {
    JsonArray a = d["start_pos"].to<JsonArray>();
    a.add(serialized(String(s.sLat, 5)));
    a.add(serialized(String(s.sLon, 5)));
    JsonArray b = d["end_pos"].to<JsonArray>();
    b.add(serialized(String(s.eLat, 5)));
    b.add(serialized(String(s.eLon, 5)));
  }
  d["trip"] = name;
  d["final"] = final;
  Guard g(sdLock);
  File f = STORE.open(jsonPath(name), FILE_WRITE);
  if (!f) return;
  serializeJson(d, f);
  f.close();
}

// Zeile aus der CSV lesen (Spalten über den Kopf gefunden)
struct Cols { int ts = -1, lat = -1, lon = -1, kmh = -1, vbat = -1, lean = -1; };

static Cols mapHeader(const String& header) {
  String c[20];
  int n = splitCsv(header, c, 20);
  Cols m;
  for (int i = 0; i < n; i++) {
    if (c[i] == "ts") m.ts = i;
    else if (c[i] == "lat") m.lat = i;
    else if (c[i] == "lon") m.lon = i;
    else if (c[i] == "speed_kmh") m.kmh = i;
    else if (c[i] == "vbat") m.vbat = i;
    else if (c[i] == "lean") m.lean = i;
  }
  return m;
}

static bool parseRow(const String& line, const Cols& m, Row& r) {
  String c[20];
  int n = splitCsv(line, c, 20);
  if (m.ts < 0 || m.ts >= n) return false;
  r = Row();
  r.t = parseIso(c[m.ts].c_str());
  if (!r.t) return false;
  if (m.lat >= 0 && m.lat < n && m.lon < n && c[m.lat].length()) {
    r.pos = true;
    r.lat = c[m.lat].toDouble();
    r.lon = c[m.lon].toDouble();
  }
  if (m.kmh >= 0 && m.kmh < n) r.kmh = c[m.kmh].toFloat();
  if (m.vbat >= 0 && m.vbat < n) r.vbat = c[m.vbat].toFloat();
  if (m.lean >= 0 && m.lean < n && c[m.lean].length()) {
    r.hasLean = true;
    r.lean = c[m.lean].toFloat();
  }
  return true;
}

// Fahrt aus der CSV fertig berechnen. Leere Fahrten werden gelöscht.
static void finalizeTrip(const String& name) {
  float crank = 0;
  {
    Guard g(sdLock);
    File j = STORE.open(jsonPath(name));
    if (j) {
      JsonDocument d;
      if (!deserializeJson(d, j)) {
        if (d["final"] | false) { j.close(); return; }
        crank = d["vbat_crank_min"] | 0.0f;
      }
      j.close();
    }
  }
  TripStats s;
  int rows = 0;
  {
    Guard g(sdLock);
    File f = STORE.open(csvPath(name));
    if (!f) return;
    Cols m = mapHeader(f.readStringUntil('\n'));
    Row r;
    while (f.available()) {
      String line = f.readStringUntil('\n');
      if (parseRow(line, m, r)) { s.add(r); rows++; }
    }
    f.close();
    if (rows == 0) {
      STORE.remove(csvPath(name));
      STORE.remove(jsonPath(name));
      Serial.printf("Fahrt %s leer, gelöscht\n", name.c_str());
      return;
    }
  }
  writeSummary(name, s, crank, true);
  if (s.end > (uint32_t)cfgRaw("last_end", "0").toInt()) cfgPut("last_end", String(s.end));
  Serial.printf("Fahrt %s abgeschlossen: %.1f km\n", name.c_str(), s.dist / 1000.0);
}

static std::vector<String> listTrips() {
  std::vector<String> v;
  Guard g(sdLock);
  File dir = STORE.open("/trips");
  if (!dir) return v;
  File e;
  while ((e = dir.openNextFile())) {
    String n = e.name();
    int slash = n.lastIndexOf('/');
    if (slash >= 0) n = n.substring(slash + 1);
    if (n.endsWith(".csv")) v.push_back(n.substring(0, n.length() - 4));
    e.close();
  }
  dir.close();
  return v;
}

void finalizeOldTrips() {
  for (const String& n : listTrips()) finalizeTrip(n);
}

int countPending() {
  String cur;
  {
    Guard g(mLock);
    cur = M.trip;
  }
  int n = 0;
  for (const String& t : listTrips())
    if (t != cur) n++;
  return n;
}

static void openTrip() {
  tripName = tripStamp(nowUnix());
  // Gleicher Minutenstempel (z. B. RESET_TRIP): Suffix anhängen
  {
    Guard g(sdLock);
    String base = tripName;
    for (int i = 2; STORE.exists(csvPath(tripName)); i++) tripName = base + "_" + i;
    csv = STORE.open(csvPath(tripName), FILE_WRITE);
    if (csv) {
      csv.println(CSV_HEADER);
      csv.flush();
    } else {
      Serial.println("SD: Fahrt-Datei lässt sich nicht anlegen, es wird nichts aufgezeichnet");
    }
  }
  stats = TripStats();
  lastFlush = lastJson = nowUnix();
  Guard g(mLock);
  strlcpy(M.trip, tripName.c_str(), sizeof M.trip);
  M.tripM = 0;
  M.tripS = M.movingS = 0;
  Serial.printf("Neue Fahrt: %s\n", tripName.c_str());
}

static void closeTrip() {
  {
    Guard g(sdLock);
    if (csv) csv.close();
  }
  float crank;
  {
    Guard g(mLock);
    crank = M.crankMin;
  }
  if (stats.start) {
    writeSummary(tripName, stats, crank, true);
    cfgPut("last_end", String(stats.end));
  } else {
    Guard g(sdLock);
    STORE.remove(csvPath(tripName));
  }
}

static void appendField(String& L, bool have, float v, int dec) {
  L += ',';
  if (have) L += String(v, dec);
}

void loggerTask(void*) {
  while (!timeValid()) vTaskDelay(pdMS_TO_TICKS(1000));   // Dateiname braucht die Uhrzeit
  openTrip();
  {
    int p = countPending();
    Guard g(mLock);
    M.pending = p;
  }
  double odoSaved;
  {
    Guard g(mLock);
    odoSaved = M.odoM;
  }
  uint32_t lastT = 0;
  for (;;) {
    vTaskDelay(pdMS_TO_TICKS(50));
    uint32_t t = nowUnix();
    if (t == lastT) continue;
    lastT = t;

    if (otaActive) {   // Update läuft: Datei sauber schliessen, danach Neustart
      Guard g(sdLock);
      if (csv) { csv.flush(); csv.close(); }
      continue;
    }
    if (reqResetTrip) {
      reqResetTrip = false;
      closeTrip();
      openTrip();
      int p = countPending();
      Guard g(mLock);
      M.pending = p;
    }

    Live s = snapshot();
    Row r;
    r.t = t;
    r.pos = s.fix;
    r.lat = s.lat / 1e7;
    r.lon = s.lon / 1e7;
    r.kmh = s.fix ? s.kmh : 0;
    r.vbat = s.vbat;
    r.hasLean = s.imuOk;
    r.lean = s.leanDeg;

    String L = isoTime(t);
    L += ',';
    if (s.fix) L += String(r.lat, 7) + ',' + String(r.lon, 7);
    else L += ',';
    appendField(L, s.fix, s.alt, 1);
    appendField(L, s.fix, s.kmh, 1);
    appendField(L, s.fix, s.heading, 1);
    appendField(L, s.gpsOk, s.sats, 0);
    appendField(L, s.fix, s.pdop, 2);
    appendField(L, s.inaOk && !s.usb, s.vbat, 2);
    appendField(L, s.inaOk, s.ma, 0);
    appendField(L, s.imuOk, s.leanDeg, 1);
    appendField(L, s.rpmOn, s.rpm, 0);
    appendField(L, s.tempOk, s.tempC, 1);
    {
      Guard g(sdLock);
      bool room = true;
#ifdef SIM_SD
      // 64 KB Flash reichen für etwa 10 min, danach pausiert die Aufzeichnung
      static bool simFull = false;
      room = STORE.totalBytes() - STORE.usedBytes() >= 8192;
      if (!room && !simFull) Serial.println("SD (simuliert): Flash voll, Aufzeichnung pausiert");
      simFull = !room;
#endif
      if (csv && room) {
        csv.println(L);
        if (t - lastFlush >= FLUSH_S) { csv.flush(); lastFlush = t; }
      }
    }

    double d = stats.add(r);
    double tankL = cfgNum("tank_l"), cons = cfgNum("cons");
    double odo;
    {
      Guard g(mLock);
      M.tripM = stats.dist;
      M.tripS = stats.end - stats.start;
      M.movingS = stats.moving;
      M.odoM += d;
      M.fuelM += d;
      odo = M.odoM;
      if (tankL > 0 && cons > 0) {
        M.rangeKm = max(0.0, (tankL - M.fuelM / 1000.0 * cons / 100.0) / cons * 100.0);
        if (M.rangeKm < FUEL_RESERVE_KM) M.warn |= WARN_FUEL;
        else M.warn &= ~WARN_FUEL;
      } else {
        M.rangeKm = -1;
        M.warn &= ~WARN_FUEL;
      }
    }
    // Kilometerstand jeden km sichern (höchstens 1 km geht beim Abschalten verloren)
    if (odo - odoSaved >= 1000) {
      Live k = snapshot();
      cfgPut("odo_km", String(k.odoM / 1000.0, 3));
      cfgPut("fuel_km", String(k.fuelM / 1000.0, 3));
      odoSaved = odo;
    }
    if (t - lastJson >= SUMMARY_S) {
      writeSummary(tripName, stats, s.crankMin, false);
      lastJson = t;
    }
  }
}

// Ereignisse: Zeile in /events.log und Übergabe an den Upload
static String eventJson;

void logEvent(const char* type) {
  Live s = snapshot();
  JsonDocument d;
  d["type"] = type;
  d["time"] = timeValid() ? isoTime(nowUnix()) : String("");
  if (s.fix) {
    d["lat"] = serialized(String(s.lat / 1e7, 6));
    d["lon"] = serialized(String(s.lon / 1e7, 6));
  }
  d["trip"] = s.trip;
  String j;
  serializeJson(d, j);
  if (s.sdOk) {
    Guard g(sdLock);
    File f = STORE.open("/events.log", FILE_APPEND);
    if (f) { f.println(j); f.close(); }
  }
  Serial.println("Ereignis: " + j);
  Guard g(mLock);
  eventJson = j;
}

bool takeEvent(String& json) {
  Guard g(mLock);
  if (!eventJson.length()) return false;
  json = eventJson;
  eventJson = "";
  return true;
}
