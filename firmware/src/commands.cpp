// Befehle über USB-Seriell (pio device monitor) und BLE (Befehls-Characteristic).

#include "app.h"
#include "storage.h"
#include <WiFi.h>
#include <ArduinoJson.h>

static const char* HELP =
  "STATUS              Zustand aller Module\n"
  "LIST                alle Einstellungen\n"
  "GET key             eine Einstellung\n"
  "SET key=value       Einstellung setzen (leer = Standard)\n"
  "PIN [123456]        BLE-PIN zeigen oder setzen\n"
  "FORGET_BONDS        alle gekoppelten Handys vergessen\n"
  "RESET_TRIP          aktuelle Fahrt abschliessen, neue beginnen\n"
  "UPLOAD_NOW          WLAN suchen und hochladen (auch über Hotspot)\n"
  "REFUEL              vollgetankt: Reichweite zurücksetzen\n"
  "CAL_IMU             Motorrad steht aufrecht: Lage speichern\n"
  "PAGE n              Display-Seite 1-4, 0 = automatisch (SET pages, SET page_ride)\n"
  "FORMAT_SD JA        löscht die ganze SD-Karte und startet neu\n"
  "IMU                 Neigung und Drehraten jetzt\n"
  "LS                  Dateien auf der SD-Karte\n"
  "DEBUG [s]           Debug-Zeile alle s Sekunden (BLE und USB), DEBUG 0 = aus\n"
  "JSON                alle Live-Werte für die App\n"
  "READ pfad offset    Stück einer Fahrt-Datei für die App\n"
  "REBOOT              Neustart\n";

String debugLine() {
  Live s = snapshot();
  char b[220];
  snprintf(b, sizeof b,
           "DBG %lus heap %uk | GPS %s %s sat %u pdop %.1f %.6f,%.6f %.1f km/h | INA %s bus %.2f V %.0f mA | SD %s | BLE %d WLAN %d",
           (unsigned long)(millis() / 1000), (unsigned)(ESP.getFreeHeap() / 1024),
           s.gpsOk ? "ok" : "FEHLT", s.fix ? "Fix" : "kein Fix", s.sats, s.pdop,
           s.lat / 1e7, s.lon / 1e7, s.kmh,
           s.inaOk ? "ok" : "FEHLT", s.vbus, s.ma, s.sdOk ? "ok" : "FEHLT", s.bleConn, s.wifi);
  return b;
}

static String warnList(uint16_t w) {
  String s;
  const char* names[] = {"Batterie schwach", "Ladung zu gering", "Überspannung", "kein GPS",
                         "Sturz", "Glätte", "Tank Reserve"};
  for (int i = 0; i < 7; i++)
    if (w & (1 << i)) { if (s.length()) s += ", "; s += names[i]; }
  return s.length() ? s : "keine";
}

static String status() {
  Live s = snapshot();
  String r;
  r += "Firmware " FW_VERSION ", Laufzeit " + String(millis() / 1000) + " s\n";
  r += "Zeit: " + (timeValid() ? isoTime(nowUnix()) : String("unbekannt")) + "\n";
  r += "GPS: " + String(!s.gpsOk ? "nicht gefunden" : s.fix ? "Fix" : "kein Fix") + ", " + s.sats +
       " Sat, PDOP " + String(s.pdop, 1) + "\n";
  if (s.fix) r += "  " + String(s.lat / 1e7, 6) + ", " + String(s.lon / 1e7, 6) + ", " + String(s.kmh, 1) + " km/h\n";
  r += "Strom: " + String(!s.inaOk ? "INA226 nicht gefunden" : s.usb ? "5-V-Betrieb (Bus " + String(s.vbus, 2) + " V)" : String("")) +
       (s.inaOk && !s.usb ? String(s.vbat, 2) + " V (Bus " + String(s.vbus, 2) + " V)" : "") +
       (s.inaOk ? ", " + String(s.ma, 0) + " mA" : "") + "\n";
  if (s.crankMin > 0) r += "  tiefste Spannung beim Start: " + String(s.crankMin, 2) + " V\n";
  r += String(STORE_NAME) + ": " + String(s.sdOk ? "ok" : "FEHLER") + ", Fahrt " + (s.trip[0] ? s.trip : "-") + ", " +
       String(s.tripM / 1000.0, 2) + " km, offen " + s.pending + "\n";
  r += "Gesamt " + String(s.odoM / 1000.0, 1) + " km";
  if (s.rangeKm >= 0) r += ", Reichweite " + String((int)s.rangeKm) + " km";
  r += "\n";
  r += "WLAN: " + String(s.wifi ? (s.hotspot ? "Hotspot " : "Heim ") + String(s.ip) : "-") +
       ", MQTT " + (s.mqtt ? "ok" : "-") + ", BLE " + (s.bleConn ? "verbunden" : "-") + "\n";
  r += "Erweiterungen: IMU " + String(s.imuOk ? "ja" : "nein") + ", Temp " + (s.tempOk ? String(s.tempC, 1) + " °C" : "nein") +
       ", Drehzahl " + (s.rpmOn ? String(s.rpm) : "aus") + ", Display " + (s.displayOk ? "ja" : "nein") + "\n";
  if (s.imuOk) r += "  Schräglage " + String(s.leanDeg, 0) + "°, Neigung " + String(s.rollDeg, 0) + "°, Nick " + String(s.pitchDeg, 0) + "°\n";
  r += "Warnungen: " + warnList(s.warn) + "\n";
  return r;
}

static String listSd() {
  if (!snapshot().sdOk) return "ERR keine SD-Karte";
  String r;
  Guard g(sdLock);
  for (const char* d : {"/trips", "/uploaded"}) {
    r += String(d) + ":\n";
    File dir = STORE.open(d);
    File e;
    while (dir && (e = dir.openNextFile())) {
      r += "  " + String(e.name()) + "  " + String((uint32_t)e.size()) + " B\n";
      e.close();
    }
    if (dir) dir.close();
  }
  return r;
}

// Live-Werte für die App. Fehlende Sensoren fehlen auch im JSON.
static String liveJson() {
  Live s = snapshot();
  JsonDocument d;
  auto num = [&](const char* k, double v, int dec) { d[k] = serialized(String(v, (unsigned int)dec)); };
  d["fw"] = FW_VERSION;
  d["up"] = millis() / 1000;
  if (timeValid()) d["t"] = nowUnix();
  d["gps"] = !s.gpsOk ? 0 : s.fix ? 2 : 1;
  d["sat"] = s.sats;
  if (s.fix) {
    num("lat", s.lat / 1e7, 6);
    num("lon", s.lon / 1e7, 6);
    num("kmh", s.kmh, 1);
    num("alt", s.alt, 0);
  }
  d["ina"] = s.inaOk;
  if (s.inaOk) {
    d["usb"] = s.usb;
    if (!s.usb) num("v", s.vbat, 2);
    num("ma", s.ma, 0);
  }
  d["sd"] = s.sdOk;
  if (s.trip[0]) d["trip"] = s.trip;
  num("km", s.tripM / 1000.0, 2);
  d["s"] = s.tripS;
  num("odo", s.odoM / 1000.0, 1);
  if (s.rangeKm >= 0) num("range", s.rangeKm, 0);
  d["pend"] = s.pending;
  d["imu"] = s.imuOk;
  if (s.imuOk) {
    num("roll", s.rollDeg, 1);
    num("pitch", s.pitchDeg, 1);
    num("rr", s.rateRoll, 0);
    num("rp", s.ratePitch, 0);
    num("ry", s.rateYaw, 0);
  }
  if (s.tempOk) num("temp", s.tempC, 1);
  if (s.rpmOn) d["rpm"] = s.rpm;
  d["disp"] = s.displayOk;
  d["page"] = (int)reqPage;
  if (s.wifi) d["ip"] = s.ip;
  d["mqtt"] = s.mqtt;
  d["warn"] = s.warn;
  String r;
  serializeJson(d, r);
  return r;
}

// READ /trips/name.csv 0  ->  erste Zeile Dateigrösse, danach höchstens 4000 Byte ab offset
static String readSd(const String& arg) {
  if (!snapshot().sdOk) return "ERR keine SD-Karte";
  int sp = arg.lastIndexOf(' ');
  String path = sp < 0 ? arg : arg.substring(0, sp);
  long off = sp < 0 ? 0 : arg.substring(sp + 1).toInt();
  if (!(path.startsWith("/trips/") || path.startsWith("/uploaded/")) || path.indexOf("..") >= 0 || off < 0)
    return "ERR nur Dateien in /trips und /uploaded";
  Guard g(sdLock);
  File f = STORE.open(path);
  if (!f || f.isDirectory()) return "ERR Datei nicht gefunden";
  String r = String((uint32_t)f.size()) + "\n";
  if (off < (long)f.size() && f.seek(off)) {
    const size_t n = 4000;
    char* b = (char*)malloc(n);
    if (!b) return "ERR zu wenig Speicher";
    size_t got = f.read((uint8_t*)b, n);
    r.concat(b, got);
    free(b);
  }
  return r;
}

String handleCommand(String line) {
  line.trim();
  if (!line.length()) return "";
  int sp = line.indexOf(' ');
  String cmd = sp < 0 ? line : line.substring(0, sp);
  String arg = sp < 0 ? "" : line.substring(sp + 1);
  cmd.toUpperCase();

  if (cmd == "HELP" || cmd == "?") return HELP;
  if (cmd == "STATUS") return status();
  if (cmd == "LIST") return cfgListCmd();
  if (cmd == "GET") { arg.trim(); return cfgGetCmd(arg); }
  if (cmd == "SET") return cfgSetCmd(arg);
  if (cmd == "PIN") {
    arg.trim();
    if (!arg.length()) return "BLE-PIN " + cfgRaw("pin", "");
    if (arg.length() != 6 || arg.toInt() < 100000) return "ERR PIN muss 6 Ziffern haben";
    bleSetPin(arg.toInt());
    return "OK neue PIN gilt ab der nächsten Kopplung";
  }
  if (cmd == "FORGET_BONDS") { bleForgetBonds(); return "OK Kopplungen gelöscht"; }
  if (cmd == "RESET_TRIP") { reqResetTrip = true; return "OK neue Fahrt"; }
  if (cmd == "UPLOAD_NOW") { reqUpload = true; return "OK Upload angestossen"; }
  if (cmd == "REFUEL") {
    cfgPut("fuel_km", "0");
    Guard g(mLock);
    M.fuelM = 0;
    return "OK vollgetankt";
  }
  if (cmd == "CAL_IMU") {
    if (!snapshot().imuOk) return "ERR keine IMU";
    reqCalImu = true;
    return "OK Lage wird 1 s gemessen";
  }
  if (cmd == "IMU") {
    Live s = snapshot();
    if (!s.imuOk) return "ERR keine IMU";
    char b[120];
    snprintf(b, sizeof b, "Neigung %+.1f° (rechts +), Nick %+.1f° (Bug hoch +), Drehraten %+.0f %+.0f %+.0f °/s",
             s.rollDeg, s.pitchDeg, s.rateRoll, s.ratePitch, s.rateYaw);
    return b;
  }
  if (cmd == "PAGE") { reqPage = constrain(arg.toInt(), 0, PAGES); return "OK Seite " + String(reqPage); }
  if (cmd == "LS") return listSd();
  if (cmd == "JSON") return liveJson();
  if (cmd == "READ") { arg.trim(); return readSd(arg); }
  if (cmd == "FORMAT_SD") {
    arg.trim();
    return arg == "JA" ? sdFormat() : "ERR löscht die ganze SD-Karte. Zum Bestätigen: FORMAT_SD JA";
  }
  if (cmd == "DEBUG") {
    arg.trim();
    debugS = arg.length() ? constrain(arg.toInt(), 0, 3600) : 2;
    return debugS ? "OK Debug alle " + String(debugS) + " s" : "OK Debug aus";
  }
  if (cmd == "REBOOT") { reqReboot = true; return "OK Neustart"; }
  return "ERR unbekannt: " + cmd + " (HELP)";
}
