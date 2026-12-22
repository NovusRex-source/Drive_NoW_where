// GPS Quescan G10A-F30 (u-blox M10) an UART1: UBX-NAV-PVT mit 5 Hz.

#include "app.h"
#include <SparkFun_u-blox_GNSS_v3.h>

static SFE_UBLOX_GNSS_SERIAL gnss;

static bool connectAt(uint32_t baud) {
  Serial1.updateBaudRate(baud);
  delay(50);
  return gnss.begin(Serial1);
}

bool gpsBegin() {
  Serial1.setRxBufferSize(2048);
  Serial1.begin(115200, SERIAL_8N1, PIN_GPS_RX, PIN_GPS_TX);
  // Gespeicherte Konfiguration (115200) zuerst, sonst Werkseinstellung 38400
  bool fast = connectAt(115200);
  if (!fast) {
    if (!connectAt(38400)) {
      Serial.println("GPS: keine Antwort (Verkabelung TX/RX prüfen)");
      return false;
    }
    gnss.setSerialRate(115200);
    delay(100);
    if (!connectAt(115200)) {
      Serial.println("GPS: Wechsel auf 115200 Baud fehlgeschlagen");
      return false;
    }
  }
  gnss.setUART1Output(COM_TYPE_UBX);           // NMEA aus
  gnss.setNavigationFrequency(5);
  if (!gnss.setDynamicModel(DYN_MODEL_BIKE)) gnss.setDynamicModel(DYN_MODEL_AUTOMOTIVE);
  gnss.setAutoPVT(true);
  gnss.saveConfiguration();
  Serial.println("GPS: ok");
  return true;
}

void gpsTask(void*) {
  uint32_t lastClockSet = 0, lastFixMs = 0;
  for (;;) {
    if (gnss.getPVT()) {
      uint8_t ft = gnss.getFixType();
      bool fix = gnss.getGnssFixOk() && ft >= 2 && ft <= 4;
      {
        Guard g(mLock);
        M.fix = fix;
        M.sats = gnss.getSIV();
        M.pdop = gnss.getPDOP() / 100.0f;
        if (fix) {
          M.lat = gnss.getLatitude();
          M.lon = gnss.getLongitude();
          M.alt = gnss.getAltitudeMSL() / 1000.0f;
          M.kmh = gnss.getGroundSpeed() * 0.0036f;
          M.heading = gnss.getHeading() / 100000.0f;
        } else {
          M.kmh = 0;
        }
      }
      if (fix) lastFixMs = millis();
      // Systemuhr einmal pro Minute stellen
      if (gnss.getTimeValid() && gnss.getDateValid() && millis() - lastClockSet > 60000) {
        uint32_t t = gnss.getUnixEpoch();
        if (t > 1700000000) {
          setUnix(t);
          lastClockSet = millis();
        }
      }
    }
    // Kein Fix seit 2 min (nach dem Start oder unterwegs)
    bool noGps = millis() > 120000 && millis() - lastFixMs > 120000;
    {
      Guard g(mLock);
      if (noGps) M.warn |= WARN_NO_GPS;
      else M.warn &= ~WARN_NO_GPS;
    }
    vTaskDelay(pdMS_TO_TICKS(20));
  }
}
