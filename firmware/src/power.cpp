// INA226: Bordspannung und Strom des Boardcomputers, Warnungen.
// Messpunkt liegt hinter dem Verpolschutz D1: vbat = Bus + ud1.

#include "app.h"
#include <Wire.h>

static bool inaWrite(uint8_t reg, uint16_t v) {
  Guard g(i2cLock);
  Wire.beginTransmission(ADDR_INA226);
  Wire.write(reg);
  Wire.write(v >> 8);
  Wire.write(v & 0xFF);
  return Wire.endTransmission() == 0;
}

static bool inaRead(uint8_t reg, uint16_t& v) {
  Guard g(i2cLock);
  Wire.beginTransmission(ADDR_INA226);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(ADDR_INA226, 2) != 2) return false;
  v = (Wire.read() << 8) | Wire.read();
  return true;
}

bool powerBegin() {
  uint16_t id;
  if (!inaRead(0xFE, id) || id != 0x5449) {
    Serial.println("INA226: nicht gefunden");
    return false;
  }
  // Mittelung 16, Wandlungszeit 1,1 ms für Bus und Shunt, kontinuierlich
  inaWrite(0x00, 0x4000 | (0b011 << 9) | (0b100 << 6) | (0b100 << 3) | 0b111);
  // Alert bei Unterspannung 12,0 V an der Batterie (Bus Under-Voltage)
  float limit = 12.0f - cfgNum("ud1");
  inaWrite(0x07, (uint16_t)(limit / 0.00125f));
  inaWrite(0x06, 0x1000);
  pinMode(PIN_INA_ALERT, INPUT_PULLUP);
  Serial.println("INA226: ok");
  return true;
}

// Bedingung muss `ms` lang anliegen, bevor die Warnung kommt
struct Debounce {
  uint32_t since = 0;
  bool update(bool cond, uint32_t ms) {
    if (!cond) { since = 0; return false; }
    if (!since) since = millis();
    return millis() - since >= ms;
  }
};

void powerTask(void*) {
  float ud1 = cfgNum("ud1");
  float shunt = cfgNum("shunt_mr") / 1000.0f;
  uint32_t lastCfg = millis(), fastSince = 0;
  float crankMin = 99;
  Debounce dLow, dNoCharge, dOver;
  for (;;) {
    vTaskDelay(pdMS_TO_TICKS(100));
    if (millis() - lastCfg > 10000) {   // geänderte Einstellungen übernehmen
      ud1 = cfgNum("ud1");
      shunt = cfgNum("shunt_mr") / 1000.0f;
      lastCfg = millis();
    }
    uint16_t bus, sh;
    if (!inaRead(0x02, bus) || !inaRead(0x01, sh)) continue;
    float vbus = bus * 0.00125f;
    float ma = shunt > 0 ? (int16_t)sh * 0.0000025f / shunt * 1000.0f : 0;
    bool usb = vbus < USB_BUS_V;
    float vbat = usb ? 0 : vbus + ud1;
    // Anlassen: tiefste Spannung in den ersten 60 s
    if (!usb && millis() < 60000 && vbat < crankMin) crankMin = vbat;

    float kmh;
    uint16_t warn;
    {
      Guard g(mLock);
      kmh = M.kmh;
      warn = M.warn;
    }
    if (kmh > 30) { if (!fastSince) fastSince = millis(); }
    else fastSince = 0;
    bool running = vbat > VBAT_RUNNING;
    bool fast60 = fastSince && millis() - fastSince > 60000;

    warn &= ~(WARN_BAT_LOW | WARN_NO_CHARGE | WARN_OVERVOLT);
    if (!usb) {
      if (dLow.update(millis() > 15000 && !running && vbat < VBAT_LOW, 5000)) warn |= WARN_BAT_LOW;
      if (dNoCharge.update(fast60 && vbat < VBAT_NOCHARGE, 5000)) warn |= WARN_NO_CHARGE;
      if (dOver.update(vbat > VBAT_OVER, 5000)) warn |= WARN_OVERVOLT;
    }
    uint16_t rpm = rpmRead();
    {
      Guard g(mLock);
      M.vbus = vbus;
      M.vbat = vbat;
      M.ma = ma;
      M.usb = usb;
      M.inaAlert = digitalRead(PIN_INA_ALERT) == LOW;
      M.crankMin = crankMin < 99 ? crankMin : 0;
      M.rpm = rpm;
      // nur eigene Bits ersetzen, andere Tasks setzen ihre Bits selbst
      M.warn = (M.warn & ~(WARN_BAT_LOW | WARN_NO_CHARGE | WARN_OVERVOLT)) | (warn & (WARN_BAT_LOW | WARN_NO_CHARGE | WARN_OVERVOLT));
    }
  }
}
