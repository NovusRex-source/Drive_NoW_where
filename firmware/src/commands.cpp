// Befehle über USB-Seriell (pio device monitor) und BLE (Befehls-Characteristic).

#include "app.h"
#include "storage.h"
#include <WiFi.h>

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
  "PAGE n              Display-Seite 1-3, 0 = automatisch\n"
  "LS                  Dateien auf der SD-Karte\n"
  "DEBUG [s]           Debug-Zeile alle s Sekunden (BLE und USB), DEBUG 0 = aus\n"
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
  r += "Strom: " + String(!s.inaOk ? "INA226 nicht gefunden" : s.usb ? "USB-Betrieb (Bus " + String(s.vbus, 2) + " V)" : String("")) +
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
  if (s.imuOk) r += "  Schräglage " + String(s.leanDeg, 0) + "°\n";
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
  if (cmd == "PAGE") { reqPage = constrain(arg.toInt(), 0, 3); return "OK Seite " + String(reqPage); }
  if (cmd == "LS") return listSd();
  if (cmd == "DEBUG") {
    arg.trim();
    debugS = arg.length() ? constrain(arg.toInt(), 0, 3600) : 2;
    return debugS ? "OK Debug alle " + String(debugS) + " s" : "OK Debug aus";
  }
  if (cmd == "REBOOT") { reqReboot = true; return "OK Neustart"; }
  return "ERR unbekannt: " + cmd + " (HELP)";
}
