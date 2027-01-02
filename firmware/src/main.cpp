// Drive NoW where – Boardcomputer für die Condor A350
// Start: Module erkennen, letzte Fahrt abschliessen, Tasks starten.
// loop(): Befehle über USB-Seriell.

#include "app.h"
#include <Wire.h>

Live M;
SemaphoreHandle_t mLock, i2cLock, sdLock;
volatile bool reqUpload = false, reqResetTrip = false, reqCalImu = false, reqReboot = false, otaActive = false;
volatile int reqPage = 0;
volatile bool reqDispCfg = true;
#ifndef DEBUG_S
#define DEBUG_S 0
#endif
volatile int debugS = DEBUG_S;

Live snapshot() {
  Guard g(mLock);
  return M;
}

static void start(TaskFunction_t fn, const char* name, uint32_t stack, UBaseType_t prio) {
  xTaskCreatePinnedToCore(fn, name, stack, nullptr, prio, nullptr, 1);
}

void setup() {
  Serial.begin(115200);
  Serial.setTxTimeoutMs(0);   // ohne USB-Host nicht blockieren
  delay(1500);                // Zeit, den seriellen Monitor zu verbinden
  Serial.println("\nDrive NoW where " FW_VERSION);

  mLock = xSemaphoreCreateMutex();
  i2cLock = xSemaphoreCreateMutex();
  sdLock = xSemaphoreCreateMutex();
  cfgBegin();
  setenv("TZ", cfgStr("tz").c_str(), 1);
  tzset();
  M.odoM = cfgNum("odo_km") * 1000.0;
  M.fuelM = cfgNum("fuel_km") * 1000.0;

  Wire.begin(PIN_SDA, PIN_SCL, I2C_HZ);

  M.sdOk = sdBegin();
  if (M.sdOk) finalizeOldTrips();
  M.inaOk = powerBegin();
  M.gpsOk = gpsBegin();
  M.imuOk = imuBegin();
  M.tempOk = tempBegin();
  M.rpmOn = rpmBegin();
  M.displayOk = displayBegin();
  bleBegin();

  if (M.gpsOk) start(gpsTask, "gps", 4096, 3);
  if (M.inaOk) start(powerTask, "power", 3072, 2);
  if (M.sdOk) start(loggerTask, "logger", 8192, 2);
  if (M.imuOk) start(imuTask, "imu", 4096, 2);
  if (M.tempOk) start(tempTask, "temp", 3072, 1);
  if (M.displayOk) {
    start(displayTask, "display", 4096, 1);
    start(buttonTask, "buttons", 6144, 1);
  }
  start(bleTask, "ble", 8192, 1);
  start(netTask, "net", 12288, 1);

  Serial.println("BLE-PIN: " + cfgRaw("pin", ""));
  Serial.println("Bereit. HELP für Befehle.");
}

void loop() {
  static String buf;
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      String r = handleCommand(buf);
      if (r.length()) Serial.println(r);
      buf = "";
    } else if (buf.length() < 256) {
      buf += c;
    }
  }
  static uint32_t lastDbg = 0;
  if (debugS > 0 && millis() - lastDbg >= (uint32_t)debugS * 1000) {
    lastDbg = millis();
    Serial.println(debugLine());
  }
  if (reqReboot) {
    delay(500);
    ESP.restart();
  }
  vTaskDelay(pdMS_TO_TICKS(20));
}
