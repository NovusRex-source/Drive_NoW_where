// E6: 1,3" OLED SH1106 (I2C 0x3C). Seite 1 Fahrt, Seite 2 Sensoren, Seite 3 System.
// Während der Fahrt immer Seite 1, im Stand wechseln die Seiten. PAGE n per Befehl.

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

void displayTask(void*) {
  uint32_t tick = 0;
  for (;;) {
    vTaskDelay(pdMS_TO_TICKS(250));
    tick++;
    Live s = snapshot();
    int page = reqPage;
    if (page == 0) page = s.kmh > MOVING_KMH ? 1 : 1 + (tick / 16) % 3;   // im Stand alle 4 s
    oled.clearBuffer();
    if (page == 2) pageSensors(s);
    else if (page == 3) pageSystem(s);
    else pageTrip(s, (tick / 4) % 2);
    Guard g(i2cLock);
    oled.sendBuffer();
  }
}
