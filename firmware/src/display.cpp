// E6: 1,3" OLED SH1106 (I2C 0x3C). Seite 1 Fahrt, 2 Sensoren, 3 System, 4 Lage (live).
// Automatisch: in Fahrt die Seite aus page_ride, im Stand wechseln die Seiten aus pages.
// Feste Seite per PAGE n (USB/BLE) oder Taste 1.

#include "app.h"
#include <Wire.h>
#include <U8g2lib.h>

static U8G2_SH1106_128X64_NONAME_F_HW_I2C oled(U8G2_R0, U8X8_PIN_NONE);

bool displayBegin() {
  {
    Guard g(i2cLock);
    Wire.beginTransmission(ADDR_OLED);
    if (Wire.endTransmission() != 0) return false;
  }
  oled.setBusClock(I2C_HZ);
  {
    Guard g(i2cLock);
    oled.begin();
    oled.setContrast(255);
  }
  Serial.println("Display: ok");
  return true;
}

static const char* warnText(uint16_t w) {
  if (w & WARN_CRASH) return "STURZ erkannt";
  if (w & WARN_OVERVOLT) return "Regler defekt?";
  if (w & WARN_NO_CHARGE) return "Ladung zu gering";
  if (w & WARN_BAT_LOW) return "Batterie schwach";
  if (w & WARN_ICE) return "Glaette!";
  if (w & WARN_FUEL) return "Tank Reserve";
  if (w & WARN_NO_GPS) return "kein GPS";
  return nullptr;
}

static void pageTrip(const Live& s, bool blink) {
  char b[32];
  oled.setFont(u8g2_font_6x12_tf);
  oled.drawStr(0, 10, localClock().c_str());
  if (s.fix) snprintf(b, sizeof b, "%u Sat", s.sats);
  else snprintf(b, sizeof b, "kein Fix");
  oled.drawStr(128 - oled.getStrWidth(b), 10, b);

  oled.setFont(u8g2_font_logisoso32_tn);
  snprintf(b, sizeof b, "%d", (int)(s.kmh + 0.5f));
  oled.drawStr(96 - oled.getStrWidth(b), 48, b);
  oled.setFont(u8g2_font_6x12_tf);
  oled.drawStr(100, 48, "km/h");

  const char* w = warnText(s.warn);
  if (w && blink) {
    oled.drawBox(0, 53, 128, 11);
    oled.setDrawColor(0);
    oled.drawStr((128 - oled.getStrWidth(w)) / 2, 62, w);
    oled.setDrawColor(1);
    return;
  }
  if (s.vbat > 0) snprintf(b, sizeof b, "%.1fV", s.vbat);
  else snprintf(b, sizeof b, "USB");
  oled.drawStr(0, 63, b);
  snprintf(b, sizeof b, "%.1f km", s.tripM / 1000.0);
  oled.drawStr(128 - oled.getStrWidth(b), 63, b);
}

static void line(int y, const char* label, const char* value) {
  oled.drawStr(0, y, label);
  oled.drawUTF8(128 - oled.getUTF8Width(value), y, value);
}

static void pageSensors(const Live& s) {
  char b[24];
  int y = 12;
  oled.setFont(u8g2_font_6x12_tf);
  if (s.imuOk) { snprintf(b, sizeof b, "%d°", (int)fabsf(s.leanDeg)); line(y, "Schraeglage", b); y += 13; }
  if (s.rpmOn) { snprintf(b, sizeof b, "%u", s.rpm); line(y, "Drehzahl", b); y += 13; }
  if (s.tempOk) { snprintf(b, sizeof b, "%.1f°C", s.tempC); line(y, "Luft", b); y += 13; }
  if (s.rangeKm >= 0) { snprintf(b, sizeof b, "%d km", (int)s.rangeKm); line(y, "Reichweite", b); y += 13; }
  snprintf(b, sizeof b, "%u min", (unsigned)(s.movingS / 60));
  line(y, "Fahrzeit", b);
}

static void pageSystem(const Live& s) {
  char b[24];
  oled.setFont(u8g2_font_6x12_tf);
  snprintf(b, sizeof b, "%.0f km", s.odoM / 1000.0);
  line(12, "Gesamt", b);
  snprintf(b, sizeof b, "%u", s.pending);
  line(25, "Offene Fahrten", b);
  line(38, "WLAN", s.wifi ? (s.hotspot ? "Hotspot" : "Heim") : "-");
  #ifdef SIM_SD
  line(51, "SD", s.sdOk ? "sim" : "FEHLER");
#else
  line(51, "SD", s.sdOk ? "ok" : "FEHLER");
#endif
  line(64, "Firmware", FW_VERSION);
}

// Künstlicher Horizont: Die Linie bleibt waagrecht zur Strasse, das Motorrad neigt sich.
static void pageAttitude(const Live& s) {
  char b[24];
  oled.setFont(u8g2_font_6x12_tf);
  if (!s.imuOk) { oled.drawStr(0, 12, "kein Lagesensor"); return; }
  const int cx = 31, cy = 32, r = 30;
  oled.drawCircle(cx, cy, r);
  float a = s.rollDeg * PI / 180, c = cosf(a), n = sinf(a);
  float off = constrain(s.pitchDeg, -40.0f, 40.0f) * 0.6f;   // Bug hoch: Linie sinkt
  float half = sqrtf((r - 2) * (r - 2) - off * off);
  float mx = cx + n * off, my = cy + c * off;               // rechts geneigt: Linie dreht nach links
  oled.drawLine(lroundf(mx - c * half), lroundf(my + n * half), lroundf(mx + c * half), lroundf(my - n * half));
  oled.drawBox(cx - 12, cy, 8, 2);      // Motorrad fest in der Mitte
  oled.drawBox(cx + 5, cy, 8, 2);
  oled.drawBox(cx, cy - 1, 2, 4);

  oled.setFont(u8g2_font_logisoso16_tf);
  int deg = (int)lroundf(fabsf(s.rollDeg));
  snprintf(b, sizeof b, "%d°", deg);
  oled.drawUTF8(128 - oled.getUTF8Width(b), 17, b);
  oled.setFont(u8g2_font_6x12_tf);
  if (deg) oled.drawStr(68, 13, s.rollDeg > 0 ? "R" : "L");
  snprintf(b, sizeof b, "%+d°", (int)lroundf(s.pitchDeg));
  auto row = [](int y, const char* label, const char* v) {
    oled.drawStr(68, y, label);
    oled.drawUTF8(128 - oled.getUTF8Width(v), y, v);
  };
  row(30, "Nick", b);
  snprintf(b, sizeof b, "%+d", (int)lroundf(s.rateRoll));  row(41, "roll", b);
  snprintf(b, sizeof b, "%+d", (int)lroundf(s.ratePitch)); row(52, "nick", b);
  snprintf(b, sizeof b, "%+d", (int)lroundf(s.rateYaw));   row(63, "gier", b);   // Drehraten in °/s
}

// ---------- Hinweiszeile und Tasten ----------

static char toastText[24] = "";
static volatile uint32_t toastUntil = 0;
static volatile int shownPage = 1;
static portMUX_TYPE toastMux = portMUX_INITIALIZER_UNLOCKED;

static void toast(const char* t) {
  portENTER_CRITICAL(&toastMux);
  strlcpy(toastText, t, sizeof toastText);
  toastUntil = millis() + 2000;
  portEXIT_CRITICAL(&toastMux);
}

static const char* ACTION[PAGES + 1] = {"", "RESET_TRIP", "REFUEL", "UPLOAD_NOW", "CAL_IMU"};
static const char* HINT[PAGES + 1] = {"", "halten: neue Fahrt", "halten: vollgetankt", "halten: hochladen", "halten: Nullpunkt"};
static const char* DONE[PAGES + 1] = {"", "neue Fahrt", "vollgetankt", "Upload gestartet", "ruhig halten ..."};

static int readButton() {
  int mv = analogReadMilliVolts(PIN_BUTTONS);
  return mv < BTN1_MAX_MV ? 1 : mv < BTN2_MAX_MV ? 2 : 0;
}

// Taste 1: kurz = nächste Seite, lang = automatisch.
// Taste 2: kurz = zeigt die Aktion der Seite, lang = führt sie aus (nur im Stand).
// Ohne Tasten hält der interne Pullup den Pin hoch.
void buttonTask(void*) {
  analogReadMilliVolts(PIN_BUTTONS);            // Pin als ADC einrichten, danach Pullup einschalten
  gpio_pullup_en((gpio_num_t)PIN_BUTTONS);
  vTaskDelay(pdMS_TO_TICKS(50));
  int last = 0, active = 0, same = 0;
  uint32_t since = 0;
  bool longDone = false;
  for (;;) {
    vTaskDelay(pdMS_TO_TICKS(15));
    int b = readButton();
    same = b == last ? same + 1 : 0;
    last = b;
    if (same < 2) continue;                     // entprellt: dreimal gleich
    if (b && !active) { active = b; since = millis(); longDone = false; }
    if (!active) continue;
    int page = shownPage;
    if (b == active && !longDone && millis() - since > BTN_LONG_MS) {
      longDone = true;
      if (active == 1) { reqPage = 0; toast("automatisch"); }
      else if (snapshot().kmh > MOVING_KMH) toast("nur im Stand");
      else toast(handleCommand(ACTION[page]).startsWith("OK") ? DONE[page] : "geht nicht");
    }
    if (!b) {
      if (!longDone) {
        if (active == 1) reqPage = page % PAGES + 1;
        else toast(HINT[page]);
      }
      active = 0;
    }
  }
}

// Nur geänderte Zeilen senden und den I2C-Bus dazwischen freigeben, sonst stockt der Lagesensor:
// Ein ganzes Bild braucht bei 100 kHz rund 0,1 s.
static void sendChanged(bool all) {
  static uint8_t prev[1024];
  uint8_t* buf = oled.getBufferPtr();
  for (int y = 0; y < 8; y++) {
    if (!all && !memcmp(prev + y * 128, buf + y * 128, 128)) continue;
    memcpy(prev + y * 128, buf + y * 128, 128);
    { Guard g(i2cLock); oled.updateDisplayArea(0, y, 16, 1); }
    vTaskDelay(1);
  }
}

void displayTask(void*) {
  String pages = "1234";
  int ride = 1;
  uint32_t fullMs = 0;
  bool start = true;
  for (;;) {
    if (reqDispCfg) {
      reqDispCfg = false;
      pages = "";
      for (char c : cfgStr("pages")) if (c >= '1' && c < '1' + PAGES) pages += c;
      if (!pages.length()) pages = "1";
      ride = constrain(cfgInt("page_ride"), 1, PAGES);
    }
    Live s = snapshot();
    uint32_t now = millis();
    int page = reqPage;
    if (page == 0) page = s.kmh > MOVING_KMH ? ride : pages[(now / 4000) % pages.length()] - '0';   // im Stand alle 4 s
    shownPage = page;
    oled.clearBuffer();
    if (page == 2) pageSensors(s);
    else if (page == 3) pageSystem(s);
    else if (page == 4) pageAttitude(s);
    else pageTrip(s, (now / 1000) % 2);
    char t[24] = "";
    portENTER_CRITICAL(&toastMux);
    if ((int32_t)(toastUntil - now) > 0) strlcpy(t, toastText, sizeof t);
    portEXIT_CRITICAL(&toastMux);
    const char* w = page != 1 && (now / 1000) % 2 ? warnText(s.warn) : nullptr;   // Warnungen auf jeder Seite
    if (t[0] || w) {
      const char* m = t[0] ? t : w;
      oled.setFont(u8g2_font_6x12_tf);
      oled.drawBox(0, 53, 128, 11);
      oled.setDrawColor(0);
      oled.drawStr((128 - oled.getStrWidth(m)) / 2, 62, m);
      oled.setDrawColor(1);
    }
    bool all = start || now - fullMs > 5000;    // alle 5 s ganz, falls eine Übertragung gestört war
    if (all) { fullMs = now; start = false; }
    sendChanged(all);
    vTaskDelay(pdMS_TO_TICKS(page == 4 ? 40 : 200));
  }
}
