// WLAN, Upload (InfluxDB, MQTT, Webhook), Uhrzeit per NTP und OTA-Update.
// Heim-WLAN (w1) wird bevorzugt. Über den Hotspot (w2) gehen nur Status und Ereignisse,
// ganze Fahrten nur mit up_hotspot=1.

#include "app.h"
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <PubSubClient.h>
#include <ArduinoOTA.h>
#include <ArduinoJson.h>
#include "storage.h"
#include <vector>

static WiFiClient mqNet;
static PubSubClient mqtt(mqNet);
static String mqHost;          // PubSubClient speichert nur den Zeiger
static bool otaReady = false;
static int slot = 0;           // 1 = Heim, 2 = Hotspot

static const char* T_STATUS = HOSTNAME "/status";
static const char* T_STATE  = HOSTNAME "/state";
static const char* T_LOC    = HOSTNAME "/location";
static const char* T_TRIP   = HOSTNAME "/trip";
static const char* T_EVENT  = HOSTNAME "/event";

static bool waitConnected(uint32_t ms) {
  uint32_t t0 = millis();
  while (millis() - t0 < ms) {
    if (WiFi.status() == WL_CONNECTED) return true;
    vTaskDelay(pdMS_TO_TICKS(200));
  }
  return false;
}

static bool wifiConnect() {
  String s1 = cfgStr("w1_ssid"), s2 = cfgStr("w2_ssid");
  if (!s1.length() && !s2.length()) return false;
  WiFi.mode(WIFI_STA);
  WiFi.setHostname(HOSTNAME);
  bool home = false;
  if (s1.length()) {
    int n = WiFi.scanNetworks();
    for (int i = 0; i < n; i++)
      if (WiFi.SSID(i) == s1) home = true;
    WiFi.scanDelete();
  }
  // Hotspot auch ohne Scan versuchen: das iPhone sendet seinen Namen nicht immer
  int order[2] = {home ? 1 : 0, s2.length() ? 2 : 0};
  for (int k : order) {
    if (!k) continue;
    String ssid = k == 1 ? s1 : s2;
    String pass = cfgStr(k == 1 ? "w1_pass" : "w2_pass");
    WiFi.begin(ssid.c_str(), pass.c_str());
    if (waitConnected(15000)) {
      slot = k;
      Serial.printf("WLAN: %s (%s), IP %s\n", ssid.c_str(), k == 1 ? "Heim" : "Hotspot",
                    WiFi.localIP().toString().c_str());
      return true;
    }
    WiFi.disconnect();
  }
  return false;
}

static void otaBegin() {
  if (otaReady) return;
  String pass = cfgStr("ota_pass");
  if (!pass.length()) pass = cfgRaw("pin", "");
  ArduinoOTA.setHostname(HOSTNAME);
  ArduinoOTA.setPassword(pass.c_str());
  ArduinoOTA.onStart([]() {
    otaActive = true;
    Serial.println("OTA: Update startet");
  });
  ArduinoOTA.onError([](ota_error_t e) {
    otaActive = false;
    Serial.printf("OTA: Fehler %u\n", e);
  });
  ArduinoOTA.begin();
  otaReady = true;
}

static int httpPost(const String& url, const String& body, const char* type, const String& auth) {
  HTTPClient http;
  WiFiClient plain;
  WiFiClientSecure tls;
  bool ok;
  if (url.startsWith("https")) {
    tls.setInsecure();   // Zertifikat nicht geprüft, Geheimnis ist die Webhook-ID
    ok = http.begin(tls, url);
  } else {
    ok = http.begin(plain, url);
  }
  if (!ok) return -1;
  http.setTimeout(15000);
  http.addHeader("Content-Type", type);
  if (auth.length()) http.addHeader("Authorization", auth);
  int code = http.POST(body);
  http.end();
  return code;
}

static void discovery(const char* id, const char* name, const char* tmpl, const char* unit,
                      const char* dclass, const char* sclass) {
  JsonDocument d;
  d["name"] = name;
  d["unique_id"] = String(HOSTNAME "_") + id;
  d["state_topic"] = T_STATE;
  d["value_template"] = tmpl;
  if (unit) d["unit_of_measurement"] = unit;
  if (dclass) d["device_class"] = dclass;
  if (sclass) d["state_class"] = sclass;
  d["availability_topic"] = T_STATUS;
  JsonObject dev = d["device"].to<JsonObject>();
  dev["identifiers"].to<JsonArray>().add(HOSTNAME);
  dev["name"] = "Motorrad Boardcomputer";
  dev["manufacturer"] = "DIY";
  dev["model"] = "ESP32-S3 Super Mini";
  dev["sw_version"] = FW_VERSION;
  String p;
  serializeJson(d, p);
  mqtt.publish((String("homeassistant/sensor/" HOSTNAME "/") + id + "/config").c_str(), p.c_str(), true);
}

static void sendDiscovery() {
  discovery("vbat", "Batterie", "{{ value_json.vbat }}", "V", "voltage", "measurement");
  discovery("odometer", "Kilometerstand", "{{ value_json.odometer_km }}", "km", "distance", "total_increasing");
  discovery("pending", "Offene Fahrten", "{{ value_json.pending_trips }}", nullptr, nullptr, "measurement");
  discovery("last_trip_end", "Letzte Fahrt", "{{ value_json.last_trip_end }}", nullptr, "timestamp", nullptr);
  discovery("range", "Reichweite", "{{ value_json.range_km | default(None) }}", "km", "distance", "measurement");
  discovery("temp", "Lufttemperatur", "{{ value_json.temp | default(None) }}", "°C", "temperature", "measurement");
  // Standort als device_tracker
  JsonDocument d;
  d["name"] = "Motorrad";
  d["unique_id"] = HOSTNAME "_tracker";
  d["json_attributes_topic"] = T_LOC;
  d["source_type"] = "gps";
  d["availability_topic"] = T_STATUS;
  d["device"]["identifiers"].to<JsonArray>().add(HOSTNAME);
  String p;
  serializeJson(d, p);
  mqtt.publish("homeassistant/device_tracker/" HOSTNAME "/config", p.c_str(), true);
}

static bool mqttEnsure() {
  if (mqtt.connected()) return true;
  static uint32_t lastTry = 0;
  if (lastTry && millis() - lastTry < 30000) return false;
  lastTry = millis();
  mqHost = cfgStr("mq_host");
  if (!mqHost.length()) return false;
  mqtt.setServer(mqHost.c_str(), cfgInt("mq_port"));
  mqtt.setBufferSize(2048);
  mqtt.setKeepAlive(30);
  mqtt.setSocketTimeout(5);
  String u = cfgStr("mq_user"), p = cfgStr("mq_pass");
  bool ok = mqtt.connect(HOSTNAME, u.length() ? u.c_str() : nullptr, p.length() ? p.c_str() : nullptr,
                         T_STATUS, 0, true, "offline");
  if (!ok) {
    Serial.printf("MQTT: Verbindung fehlgeschlagen (%d)\n", mqtt.state());
    return false;
  }
  mqtt.publish(T_STATUS, "online", true);
  sendDiscovery();
  Serial.println("MQTT: verbunden");
  return true;
}

static String stateJson(const Live& s) {
  JsonDocument d;
  if (s.vbat > 0) d["vbat"] = roundf(s.vbat * 100) / 100.0f;
  d["odometer_km"] = roundf(s.odoM / 100.0) / 10.0f;
  d["pending_trips"] = s.pending;
  uint32_t le = cfgRaw("last_end", "0").toInt();
  if (le) d["last_trip_end"] = isoTime(le);
  if (s.rangeKm >= 0) d["range_km"] = (int)s.rangeKm;
  if (s.tempOk) d["temp"] = roundf(s.tempC * 10) / 10.0f;
  d["warn"] = s.warn;
  d["wifi"] = slot == 1 ? "home" : "hotspot";
  d["fw"] = FW_VERSION;
  String p;
  serializeJson(d, p);
  return p;
}

static void publishState() {
  Live s = snapshot();
  String st = stateJson(s);
  if (mqtt.connected()) {
    mqtt.publish(T_STATE, st.c_str(), true);
    if (s.fix) {
      JsonDocument d;
      d["latitude"] = serialized(String(s.lat / 1e7, 6));
      d["longitude"] = serialized(String(s.lon / 1e7, 6));
      d["gps_accuracy"] = (int)(s.pdop * 5);
      d["speed"] = (int)s.kmh;
      String p;
      serializeJson(d, p);
      mqtt.publish(T_LOC, p.c_str(), true);
    }
  }
  String hook = cfgStr("hook_url");
  if (hook.length() && slot == 2) {   // unterwegs: Status per Webhook
    String body = "{\"type\":\"state\",\"state\":" + st;
    if (s.fix) body += ",\"lat\":" + String(s.lat / 1e7, 6) + ",\"lon\":" + String(s.lon / 1e7, 6);
    body += "}";
    httpPost(hook, body, "application/json", "");
  }
}

static bool sendEvent(const String& ev) {
  bool ok = false;
  if (mqttEnsure()) ok |= mqtt.publish(T_EVENT, ev.c_str());
  String hook = cfgStr("hook_url");
  if (hook.length()) {
    int c = httpPost(hook, "{\"type\":\"event\",\"event\":" + ev + "}", "application/json", "");
    ok |= c >= 200 && c < 300;
  }
  return ok;
}

// CSV in Blöcken als Line Protocol an InfluxDB
static bool uploadInflux(const String& name, String url, const String& auth) {
  if (url.indexOf("precision=") < 0) url += (url.indexOf('?') < 0 ? "?" : "&") + String("precision=s");
  String path = "/trips/" + name + ".csv";
  String cols[20];
  int ncols = 0;
  size_t pos = 0;
  int blocks = 0;
  for (;;) {
    String body;
    int lines = 0;
    bool eof;
    {
      Guard g(sdLock);
      File f = STORE.open(path);
      if (!f) return false;
      if (pos == 0) ncols = splitCsv(f.readStringUntil('\n'), cols, 20);
      else f.seek(pos);
      String v[20];
      while (lines < INFLUX_LINES && f.available()) {
        String line = f.readStringUntil('\n');
        int n = splitCsv(line, v, 20);
        uint32_t t = n ? parseIso(v[0].c_str()) : 0;
        if (!t) continue;
        String fields;
        for (int i = 1; i < n && i < ncols; i++) {
          if (!v[i].length()) continue;
          if (fields.length()) fields += ',';
          fields += cols[i] + "=" + v[i];
        }
        if (!fields.length()) continue;
        body += "track,trip=" + name + " " + fields + " " + String(t) + "\n";
        lines++;
      }
      pos = f.position();
      eof = !f.available();
      f.close();
    }
    if (lines) {
      int code = httpPost(url, body, "text/plain; charset=utf-8", auth);
      if (code != 204 && code != 200) {
        Serial.printf("InfluxDB: HTTP %d bei %s\n", code, name.c_str());
        return false;
      }
      blocks++;
    }
    if (eof) break;
    vTaskDelay(pdMS_TO_TICKS(10));
  }
  return true;
}

static bool readFile(const String& path, String& out) {
  Guard g(sdLock);
  File f = STORE.open(path);
  if (!f) return false;
  out = f.readString();
  f.close();
  return true;
}

static void moveUploaded(const String& name) {
  Guard g(sdLock);
  for (const char* ext : {".csv", ".json"}) {
    String from = "/trips/" + name + ext, to = "/uploaded/" + name + ext;
    if (STORE.exists(to)) STORE.remove(to);
    STORE.rename(from, to);
  }
}

static void uploadTrips() {
  String ifx = cfgStr("ifx_url"), auth = cfgStr("ifx_auth"), hook = cfgStr("hook_url");
  bool useMq = cfgStr("mq_host").length() > 0;
  if (!ifx.length() && !useMq && !hook.length()) return;
  String cur;
  {
    Guard g(mLock);
    cur = M.trip;
  }
  std::vector<String> names;
  {
    Guard g(sdLock);
    File dir = STORE.open("/trips");
    File e;
    while (dir && (e = dir.openNextFile())) {
      String n = e.name();
      n = n.substring(n.lastIndexOf('/') + 1);
      if (n.endsWith(".json")) {
        n = n.substring(0, n.length() - 5);
        if (n != cur) names.push_back(n);
      }
      e.close();
    }
    if (dir) dir.close();
  }
  for (const String& n : names) {
    if (otaActive || WiFi.status() != WL_CONNECTED) return;
    String js;
    if (!readFile("/trips/" + n + ".json", js)) continue;
    bool ok = true;
    if (ifx.length()) ok = uploadInflux(n, ifx, auth);
    if (ok && useMq) ok = mqttEnsure() && mqtt.publish(T_TRIP, js.c_str());
    if (ok && hook.length()) {
      int c = httpPost(hook, "{\"type\":\"trip\",\"trip\":" + js + "}", "application/json", "");
      ok = c >= 200 && c < 300;
    }
    if (!ok) {
      Serial.printf("Upload %s fehlgeschlagen, später nochmals\n", n.c_str());
      return;
    }
    moveUploaded(n);
    Serial.printf("Upload %s ok\n", n.c_str());
  }
}

void netTask(void*) {
  uint32_t lastTry = 0, lastState = 0, lastUpload = 0;
  bool wasUp = false;
  String ev;
  bool evPending = false;
  for (;;) {
    vTaskDelay(pdMS_TO_TICKS(100));
    if (!evPending) evPending = takeEvent(ev);
    bool up = WiFi.status() == WL_CONNECTED;

    if (!up) {
      if (wasUp) {
        Serial.println("WLAN: getrennt");
        Guard g(mLock);
        M.wifi = M.mqtt = M.hotspot = false;
        M.ip[0] = 0;
      }
      wasUp = false;
      bool due = !lastTry || millis() - lastTry > WIFI_RETRY_MS || reqUpload || evPending;
      if (!due || otaActive) continue;
      lastTry = millis();
      if (!wifiConnect()) {
        reqUpload = false;
        continue;
      }
      up = true;
    }
    if (!wasUp) {
      wasUp = true;
      lastState = lastUpload = 0;
      if (!timeValid()) configTzTime(cfgStr("tz").c_str(), "pool.ntp.org", "time.google.com");
      otaBegin();
      Guard g(mLock);
      M.wifi = true;
      M.hotspot = slot == 2;
      strlcpy(M.ip, WiFi.localIP().toString().c_str(), sizeof M.ip);
    }

    ArduinoOTA.handle();
    if (otaActive) continue;
    mqttEnsure();
    mqtt.loop();
    {
      Guard g(mLock);
      M.mqtt = mqtt.connected();
    }
    if (evPending && sendEvent(ev)) evPending = false;
    if (!lastState || millis() - lastState > STATE_MS) {
      lastState = millis();
      publishState();
    }
    bool allowed = slot == 1 || cfgInt("up_hotspot") == 1;
    if (reqUpload || (allowed && (!lastUpload || millis() - lastUpload > 60000))) {
      reqUpload = false;
      lastUpload = millis();
      uploadTrips();
      int p = countPending();
      Guard g(mLock);
      M.pending = p;
    }
  }
}
