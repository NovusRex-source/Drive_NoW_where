// Erweiterungen Stufe 1. Jede wird beim Start erkannt; fehlt das Teil, läuft ihr Task nicht.
//   E2 MPU6050: Schräglage und Sturzerkennung
//   E3 PC817:   Drehzahl (nur mit SET rpm_ppr=N)
//   E4 DS18B20: Lufttemperatur, Glättewarnung

#include "app.h"
#include <Wire.h>
#include <OneWire.h>
#include <DallasTemperature.h>

// ---------- E2 MPU6050 ----------

static bool mpuWrite(uint8_t reg, uint8_t v) {
  Guard g(i2cLock);
  Wire.beginTransmission(ADDR_MPU6050);
  Wire.write(reg);
  Wire.write(v);
  return Wire.endTransmission() == 0;
}

// Beschleunigung in g, Drehrate in °/s
static bool mpuRead(float a[3], float w[3]) {
  Guard g(i2cLock);
  Wire.beginTransmission(ADDR_MPU6050);
  Wire.write(0x3B);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(ADDR_MPU6050, 14) != 14) return false;
  int16_t v[7];
  for (int i = 0; i < 7; i++) v[i] = (Wire.read() << 8) | Wire.read();
  for (int i = 0; i < 3; i++) {
    a[i] = v[i] / 4096.0f;      // ±8 g
    w[i] = v[i + 4] / 65.5f;    // ±500 °/s
  }
  return true;
}

bool imuBegin() {
  if (!mpuWrite(0x6B, 0x00)) return false;   // aufwecken
  delay(50);
  mpuWrite(0x1A, 0x03);   // Tiefpass 44 Hz
  mpuWrite(0x1B, 0x08);   // ±500 °/s
  mpuWrite(0x1C, 0x10);   // ±8 g
  Serial.println("IMU: MPU6050 ok");
  return true;
}

// Richtung "oben" im Gehäuse: gespeichert (CAL_IMU bei aufrechtem Motorrad) oder beim Start gemessen
static bool measureUp(float u[3]) {
  float s[3] = {0, 0, 0}, a[3], w[3];
  int n = 0;
  for (int i = 0; i < 50; i++) {
    if (mpuRead(a, w)) { for (int k = 0; k < 3; k++) s[k] += a[k]; n++; }
    vTaskDelay(pdMS_TO_TICKS(20));
  }
  float len = sqrtf(s[0] * s[0] + s[1] * s[1] + s[2] * s[2]);
  if (!n || len < 0.1f) return false;
  for (int k = 0; k < 3; k++) u[k] = s[k] / len;
  return true;
}

// Nullpunkt der Drehraten. Nur übernehmen, wenn das Gehäuse dabei ruhig liegt.
static void measureBias(float b[3]) {
  float s[3] = {0, 0, 0}, lo[3] = {999, 999, 999}, hi[3] = {-999, -999, -999}, a[3], w[3];
  int n = 0;
  for (int i = 0; i < 50; i++) {
    if (mpuRead(a, w)) {
      for (int k = 0; k < 3; k++) { s[k] += w[k]; lo[k] = min(lo[k], w[k]); hi[k] = max(hi[k], w[k]); }
      n++;
    }
    vTaskDelay(pdMS_TO_TICKS(20));
  }
  if (!n) return;
  for (int k = 0; k < 3; k++) if (hi[k] - lo[k] > 4) return;   // bewegt oder Motor läuft
  for (int k = 0; k < 3; k++) b[k] = s[k] / n;
}

static float dot(const float a[3], const float b[3]) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

// Fahrtrichtung (rechtwinklig zu oben) und links im Gehäuse, aus SET imu_fwd
static void bodyAxes(const float up[3], float fwd[3], float left[3]) {
  String c = cfgStr("imu_fwd");
  float sign = c.startsWith("-") ? -1 : 1;
  int ax = c.endsWith("y") ? 1 : c.endsWith("z") ? 2 : 0;
  if (fabsf(up[ax]) > 0.8f) ax = (ax + 1) % 3;   // Achse zeigt nach oben: nächste nehmen
  float f[3] = {0, 0, 0};
  f[ax] = sign;
  float d = dot(f, up), len = 0;
  for (int k = 0; k < 3; k++) { fwd[k] = f[k] - d * up[k]; len += fwd[k] * fwd[k]; }
  len = sqrtf(len);
  for (int k = 0; k < 3; k++) fwd[k] /= len;
  left[0] = up[1] * fwd[2] - up[2] * fwd[1];
  left[1] = up[2] * fwd[0] - up[0] * fwd[2];
  left[2] = up[0] * fwd[1] - up[1] * fwd[0];
}

void imuTask(void*) {
  float up[3] = {0, 0, 1};
  String saved = cfgRaw("imu_up", "");
  if (saved.length() && sscanf(saved.c_str(), "%f,%f,%f", &up[0], &up[1], &up[2]) == 3) {
    Serial.println("IMU: gespeicherte Lage");
  } else {
    measureUp(up);
  }
  float af[3] = {up[0], up[1], up[2]};
  float lean = 0;
  float bias[3] = {0, 0, 0}, fwd[3], left[3];
  measureBias(bias);
  String fwdCfg = cfgStr("imu_fwd");
  bodyAxes(up, fwd, left);
  float roll = 0, pitch = 0;
  bool first = true;
  uint32_t lastUs = micros(), cfgMs = millis();
  uint32_t impactMs = 0, tiltSince = 0, uprightSince = 0;
  bool crashed = false;
  for (;;) {
    vTaskDelay(pdMS_TO_TICKS(20));   // 50 Hz
    if (reqCalImu) {
      reqCalImu = false;
      if (measureUp(up)) {
        cfgPut("imu_up", String(up[0], 4) + "," + String(up[1], 4) + "," + String(up[2], 4));
        Serial.println("IMU: Lage gespeichert");
      }
      measureBias(bias);
      bodyAxes(up, fwd, left);
      first = true;
    }
    float a[3], w[3];
    if (!mpuRead(a, w)) continue;
    for (int k = 0; k < 3; k++) w[k] -= bias[k];
    uint32_t us = micros();
    float dt = min((us - lastUs) * 1e-6f, 0.2f);
    lastUs = us;
    if (millis() - cfgMs > 2000) {   // SET imu_fwd wirkt ohne Neustart
      cfgMs = millis();
      String c = cfgStr("imu_fwd");
      if (c != fwdCfg) { fwdCfg = c; bodyAxes(up, fwd, left); first = true; }
    }
    float g = sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]);
    if (g > 4.0f) impactMs = millis();
    for (int k = 0; k < 3; k++) af[k] += 0.05f * (a[k] - af[k]);
    float afl = sqrtf(af[0] * af[0] + af[1] * af[1] + af[2] * af[2]);
    float tilt = afl > 0.1f ? acosf(constrain((af[0] * up[0] + af[1] * up[1] + af[2] * up[2]) / afl, -1.0f, 1.0f)) * 180 / PI : 0;

    float kmh;
    {
      Guard l(mLock);
      kmh = M.kmh;
    }
    // Schräglage aus Gierrate und Geschwindigkeit: tan(lean) = v * omega / g
    float yaw = (w[0] * up[0] + w[1] * up[1] + w[2] * up[2]) * PI / 180;
    float target = kmh > 10 ? atanf(kmh / 3.6f * yaw / 9.81f) * 180 / PI : 0;
    lean += 0.1f * (target - lean);

    // Neigung live: Drehrate aufsummiert, langsam auf die Schwerkraft gezogen. In der Kurve zeigt die
    // Beschleunigung immer "aufrecht", darum gilt dann die Schräglage aus Gierrate und Geschwindigkeit.
    float rRoll = dot(w, fwd), rPitch = -dot(w, left), rYaw = dot(w, up);
    float ax = dot(a, fwd), ay = dot(a, left), az = dot(a, up);
    float refRoll = kmh > 10 ? -target : atan2f(ay, az) * 180 / PI;
    float refPitch = atan2f(ax, sqrtf(ay * ay + az * az)) * 180 / PI;
    if (first) { roll = refRoll; pitch = refPitch; first = false; }
    float k = dt / (0.5f + dt);      // Zeitkonstante 0,5 s
    roll += rRoll * dt;
    float dr = refRoll - roll;
    if (dr > 180) dr -= 360; else if (dr < -180) dr += 360;
    roll += k * dr;
    if (roll > 180) roll -= 360; else if (roll < -180) roll += 360;
    pitch += rPitch * dt;
    pitch += k * (refPitch - pitch);

    // Sturz: Stoss > 4 g, danach > 60° gekippt für 5 s, langsamer als 5 km/h
    bool tilted = tilt > 60 && kmh < 5;
    if (tilted) { if (!tiltSince) tiltSince = millis(); }
    else tiltSince = 0;
    if (!crashed && tiltSince && millis() - tiltSince > 5000 && impactMs && millis() - impactMs < 30000) {
      crashed = true;
      { Guard l(mLock); M.crash = true; M.warn |= WARN_CRASH; }
      logEvent("crash");
    }
    // Wieder aufgestellt: 10 s unter 30°
    if (tilt < 30) { if (!uprightSince) uprightSince = millis(); }
    else uprightSince = 0;
    if (crashed && uprightSince && millis() - uprightSince > 10000) {
      crashed = false;
      impactMs = 0;
      Guard l(mLock);
      M.crash = false;
      M.warn &= ~WARN_CRASH;
    }
    Guard l(mLock);
    M.leanDeg = lean;
    M.rollDeg = roll;
    M.pitchDeg = pitch;
    M.rateRoll = rRoll;
    M.ratePitch = rPitch;
    M.rateYaw = rYaw;
  }
}

// ---------- E3 Drehzahl ----------

static volatile uint32_t rpmLast = 0, rpmPeriod = 0;
static uint16_t ppr = 0;

static void IRAM_ATTR rpmIsr() {
  uint32_t now = micros();
  uint32_t dt = now - rpmLast;
  if (dt < 3000) return;   // Prellen/Störungen: über 20000 Impulse/min ignorieren
  rpmPeriod = dt;
  rpmLast = now;
}

bool rpmBegin() {
  ppr = cfgInt("rpm_ppr");
  if (!ppr) return false;
  pinMode(PIN_RPM, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_RPM), rpmIsr, FALLING);
  Serial.printf("Drehzahl: ein, %u Impulse/U\n", ppr);
  return true;
}

uint16_t rpmRead() {
  if (!ppr) return 0;
  uint32_t last = rpmLast, period = rpmPeriod;
  if (!period || micros() - last > 1000000) return 0;
  return (uint16_t)(60000000UL / period / ppr);
}

// ---------- E4 DS18B20 ----------

static OneWire oneWire(PIN_DS18B20);
static DallasTemperature dallas(&oneWire);

bool tempBegin() {
  dallas.begin();
  if (dallas.getDeviceCount() == 0) return false;
  dallas.setResolution(11);
  dallas.setWaitForConversion(false);
  Serial.println("Temperatur: DS18B20 ok");
  return true;
}

void tempTask(void*) {
  for (;;) {
    dallas.requestTemperatures();
    vTaskDelay(pdMS_TO_TICKS(2000));
    float c = dallas.getTempCByIndex(0);
    Guard g(mLock);
    if (c == DEVICE_DISCONNECTED_C) {
      M.tempOk = false;
      continue;
    }
    M.tempOk = true;
    M.tempC = c;
    if (c < ICE_C) M.warn |= WARN_ICE;
    else if (c > ICE_C + 1) M.warn &= ~WARN_ICE;
  }
}
