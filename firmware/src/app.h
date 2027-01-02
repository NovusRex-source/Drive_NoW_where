#pragma once
// Gemeinsames Datenmodell und Schnittstellen aller Module.
// Jedes Modul läuft als eigener FreeRTOS-Task und liest/schreibt das Modell nur unter mLock.

#include <Arduino.h>
#include "config.h"

// Warnungen (Bits)
enum : uint16_t {
  WARN_BAT_LOW   = 1 << 0,
  WARN_NO_CHARGE = 1 << 1,
  WARN_OVERVOLT  = 1 << 2,
  WARN_NO_GPS    = 1 << 3,
  WARN_CRASH     = 1 << 4,
  WARN_ICE       = 1 << 5,
  WARN_FUEL      = 1 << 6,
};

struct Live {
  // GPS
  bool gpsOk = false, fix = false;
  int32_t lat = 0, lon = 0;          // 1e-7 Grad
  float alt = 0, kmh = 0, heading = 0, pdop = 0;
  uint8_t sats = 0;
  // Strom (INA226)
  bool inaOk = false, usb = false, inaAlert = false;
  float vbus = 0, vbat = 0, ma = 0, crankMin = 0;
  // Fahrt
  char trip[24] = "";
  double tripM = 0, odoM = 0, fuelM = 0;
  uint32_t tripS = 0, movingS = 0;
  float rangeKm = -1;
  // Erweiterungen
  bool imuOk = false, crash = false;
  float leanDeg = 0;                 // Schräglage in Fahrt (Log)
  float rollDeg = 0, pitchDeg = 0;   // Neigung live: rechts +, Bug hoch +
  float rateRoll = 0, ratePitch = 0, rateYaw = 0;   // Drehraten in °/s
  bool tempOk = false;
  float tempC = 0;
  bool rpmOn = false;
  uint16_t rpm = 0;
  bool displayOk = false;
  // Status
  bool sdOk = false, wifi = false, hotspot = false, mqtt = false, bleConn = false;
  uint16_t pending = 0;
  uint16_t warn = 0;
  char ip[16] = "";
};

extern Live M;
extern SemaphoreHandle_t mLock, i2cLock, sdLock;

struct Guard {
  SemaphoreHandle_t s;
  explicit Guard(SemaphoreHandle_t x) : s(x) { xSemaphoreTake(s, portMAX_DELAY); }
  ~Guard() { xSemaphoreGive(s); }
};
Live snapshot();

// Anfragen zwischen Tasks
extern volatile bool reqUpload, reqResetTrip, reqCalImu, reqReboot, otaActive;
extern volatile int reqPage;   // 0 = automatisch
extern volatile bool reqDispCfg;   // Seiten-Einstellungen neu lesen
extern volatile int debugS;    // Debug-Zeile alle n s über BLE und USB, 0 = aus
String debugLine();

// Einstellungen (NVS), settings.cpp
void   cfgBegin();
String cfgStr(const char* key);
long   cfgInt(const char* key);
double cfgNum(const char* key);
String cfgRaw(const char* key, const char* def = "");
void   cfgPut(const char* key, const String& value);
String cfgSetCmd(const String& arg);
String cfgGetCmd(const String& key);
String cfgListCmd();

// Zeit und Hilfsfunktionen, util.cpp
bool     timeValid();
uint32_t nowUnix();
void     setUnix(uint32_t t);
String   isoTime(uint32_t t);
uint32_t parseIso(const char* s);
String   tripStamp(uint32_t t);
String   localClock();
double   haversine(double lat1, double lon1, double lat2, double lon2);
int      splitCsv(const String& line, String* out, int max);

// Module
bool gpsBegin();      void gpsTask(void*);
bool powerBegin();    void powerTask(void*);
String sdFormat();   // löscht die ganze Karte
bool sdBegin();       void loggerTask(void*);
void finalizeOldTrips();
int  countPending();
void bleBegin();      void bleTask(void*);
void bleSetPin(uint32_t pin);
void bleForgetBonds();
void netTask(void*);
bool displayBegin();  void displayTask(void*);
void buttonTask(void*);
bool imuBegin();      void imuTask(void*);
bool tempBegin();     void tempTask(void*);
bool rpmBegin();      uint16_t rpmRead();

// Ereignis (z. B. Sturz): SD, MQTT/Webhook, BLE
void logEvent(const char* type);
bool takeEvent(String& json);

// Befehle über USB-Seriell und BLE, commands.cpp
String handleCommand(String line);
