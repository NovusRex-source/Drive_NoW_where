// Einstellungen im NVS des ESP. Alle Werte werden als Text gespeichert.
// Zugangsdaten stehen nur hier, nie im Code oder im Repository.

#include "app.h"
#include <Preferences.h>

static Preferences prefs;
static SemaphoreHandle_t cfgLock;

struct Key {
  const char* name;
  const char* def;
  bool secret;
  const char* help;
};

static const Key KEYS[] = {
  {"w1_ssid",    "",   false, "WLAN 1 (Heim), wird bevorzugt"},
  {"w1_pass",    "",   true,  "Passwort WLAN 1"},
  {"w2_ssid",    "",   false, "WLAN 2 (Handy-Hotspot)"},
  {"w2_pass",    "",   true,  "Passwort WLAN 2"},
  {"up_hotspot", "0",  false, "Fahrten auch über Hotspot hochladen (0/1)"},
  {"mq_host",    "",   false, "MQTT-Broker (leer = aus)"},
  {"mq_port",    "1883", false, "MQTT-Port"},
  {"mq_user",    "",   false, "MQTT-Benutzer"},
  {"mq_pass",    "",   true,  "MQTT-Passwort"},
  {"ifx_url",    "",   false, "InfluxDB-Write-URL, z. B. http://192.168.1.10:8086/write?db=motorrad&u=X&p=Y"},
  {"ifx_auth",   "",   true,  "Authorization-Header für InfluxDB 2, z. B. Token abc (leer = keiner)"},
  {"hook_url",   "",   true,  "Home-Assistant-Webhook für unterwegs (leer = aus)"},
  {"ota_pass",   "",   true,  "OTA-Passwort (leer = BLE-PIN)"},
  {"tz",         "CET-1CEST,M3.5.0,M10.5.0/3", false, "Zeitzone (POSIX) für Anzeige"},
  {"ud1",        "0.80", false, "Spannungsabfall D1 in V (mit Multimeter messen)"},
  {"shunt_mr",   "10", false, "Shunt INA226 in mOhm"},
  {"rpm_ppr",    "0",  false, "Drehzahl: Impulse pro Umdrehung (0 = aus)"},
  {"tank_l",     "0",  false, "Tankinhalt in l (0 = keine Reichweite)"},
  {"cons",       "0",  false, "Verbrauch in l/100 km"},
  {"pages",      "1234", false, "Display: Seiten im Stand (1 Fahrt, 2 Sensoren, 3 System, 4 Lage)"},
  {"page_ride",  "1",  false, "Display: Seite während der Fahrt (1-4)"},
  {"imu_fwd",    "x",  false, "Achse des IMU in Fahrtrichtung: x, -x, y, -y, z, -z"},
  {"odo_km",     "0",  false, "Gesamtkilometer"},
  {"fuel_km",    "0",  false, "km seit dem letzten Tanken"},
};
static const int NKEYS = sizeof(KEYS) / sizeof(KEYS[0]);

static const Key* findKey(const String& k) {
  for (int i = 0; i < NKEYS; i++)
    if (k == KEYS[i].name) return &KEYS[i];
  return nullptr;
}

void cfgBegin() {
  cfgLock = xSemaphoreCreateMutex();
  prefs.begin("dnw", false);
}

String cfgRaw(const char* key, const char* def) {
  Guard g(cfgLock);
  if (!prefs.isKey(key)) return def;
  return prefs.getString(key, def);
}

String cfgStr(const char* key) {
  const Key* k = findKey(key);
  return cfgRaw(key, k ? k->def : "");
}

long cfgInt(const char* key) { return cfgStr(key).toInt(); }
double cfgNum(const char* key) { return cfgStr(key).toDouble(); }

void cfgPut(const char* key, const String& value) {
  Guard g(cfgLock);
  prefs.putString(key, value);
}

static String shown(const Key& k, const String& v) {
  if (k.secret && v.length()) return "***";
  return v;
}

// SET key=value. Leerer Wert setzt auf den Standard zurück.
String cfgSetCmd(const String& arg) {
  int eq = arg.indexOf('=');
  if (eq < 1) return "ERR Format: SET key=value";
  String key = arg.substring(0, eq);
  key.trim();
  String val = arg.substring(eq + 1);   // Wert nicht trimmen: SSIDs können Leerzeichen haben
  const Key* k = findKey(key);
  if (!k) return "ERR unbekannter Schlüssel: " + key + " (LIST)";
  if (val.length() == 0) {
    Guard g(cfgLock);
    prefs.remove(k->name);
  } else {
    cfgPut(k->name, val);
  }
  // Werte, die sofort wirken
  if (key == "pages" || key == "page_ride") reqDispCfg = true;
  if (key == "odo_km") { Guard g(mLock); M.odoM = cfgNum("odo_km") * 1000.0; }
  if (key == "fuel_km") { Guard g(mLock); M.fuelM = cfgNum("fuel_km") * 1000.0; }
  if (key == "tz") { setenv("TZ", cfgStr("tz").c_str(), 1); tzset(); }
  return String("OK ") + k->name + "=" + shown(*k, cfgStr(k->name));
}

String cfgGetCmd(const String& key) {
  const Key* k = findKey(key);
  if (!k) return "ERR unbekannter Schlüssel: " + key;
  return String(k->name) + "=" + shown(*k, cfgStr(k->name));
}

String cfgListCmd() {
  String s;
  for (int i = 0; i < NKEYS; i++) {
    s += KEYS[i].name;
    s += "=";
    s += shown(KEYS[i], cfgStr(KEYS[i].name));
    s += "  # ";
    s += KEYS[i].help;
    s += "\n";
  }
  return s;
}
