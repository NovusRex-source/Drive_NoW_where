// BLE: Live-Daten (1 Hz Notify) und Befehle. Beides nur nach Kopplung mit PIN.
// Die PIN wird beim ersten Start zufällig erzeugt und über USB-Seriell ausgegeben (Befehl PIN).

#include "app.h"
#include <NimBLEDevice.h>

static const char* SVC_UUID  = "84c3b60a-6344-449c-92c1-7f0421716c84";
static const char* LIVE_UUID = "70fa2dab-9d03-4f2f-8fd7-25d43eef8963";
static const char* CMD_UUID  = "45c34b0e-786d-4129-a802-825f777d6250";

static NimBLEServer* server;
static NimBLECharacteristic *liveC, *cmdC;
static volatile bool secure = false;
static SemaphoreHandle_t cmdLock;
static String pendingCmd;

class ServerCB : public NimBLEServerCallbacks {
  void onConnect(NimBLEServer*, NimBLEConnInfo&) override {
    Guard g(mLock);
    M.bleConn = true;
  }
  void onDisconnect(NimBLEServer* s, NimBLEConnInfo&, int) override {
    secure = false;
    Guard g(mLock);
    M.bleConn = s->getConnectedCount() > 0;
  }
  uint32_t onPassKeyDisplay() override { return (uint32_t)cfgRaw("pin", "0").toInt(); }
  void onAuthenticationComplete(NimBLEConnInfo& info) override {
    secure = info.isEncrypted() && info.isAuthenticated();
    if (!secure) server->disconnect(info.getConnHandle());
  }
};

class CmdCB : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic* c, NimBLEConnInfo&) override {
    NimBLEAttValue v = c->getValue();
    Guard g(cmdLock);
    pendingCmd = String((const char*)v.data(), v.length());
  }
};

void bleSetPin(uint32_t pin) {
  cfgPut("pin", String(pin));
  NimBLEDevice::setSecurityPasskey(pin);
}

void bleForgetBonds() { NimBLEDevice::deleteAllBonds(); }

void bleBegin() {
  cmdLock = xSemaphoreCreateMutex();
  if (cfgRaw("pin", "").length() != 6) cfgPut("pin", String(100000 + esp_random() % 900000));
  uint32_t pin = cfgRaw("pin", "0").toInt();

  NimBLEDevice::init(BLE_NAME);
  NimBLEDevice::setPower(3);   // dBm
  NimBLEDevice::setSecurityAuth(true, true, true);   // Bonding, MITM, Secure Connections
  NimBLEDevice::setSecurityIOCap(BLE_HS_IO_DISPLAY_ONLY);
  NimBLEDevice::setSecurityPasskey(pin);

  server = NimBLEDevice::createServer();
  server->setCallbacks(new ServerCB());
  server->advertiseOnDisconnect(true);   // sonst nach der ersten Trennung unsichtbar bis zum Neustart
  NimBLEService* svc = server->createService(SVC_UUID);
  liveC = svc->createCharacteristic(LIVE_UUID,
      NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::READ_ENC | NIMBLE_PROPERTY::READ_AUTHEN | NIMBLE_PROPERTY::NOTIFY);
  cmdC = svc->createCharacteristic(CMD_UUID,
      NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::WRITE_ENC | NIMBLE_PROPERTY::WRITE_AUTHEN | NIMBLE_PROPERTY::NOTIFY);
  cmdC->setCallbacks(new CmdCB());

  NimBLEAdvertising* adv = NimBLEDevice::getAdvertising();
  adv->setName(BLE_NAME);
  adv->addServiceUUID(SVC_UUID);
  adv->enableScanResponse(true);
  adv->start();
  Serial.println("BLE: ok");
}

static void put16(uint8_t* p, uint16_t v) { p[0] = v; p[1] = v >> 8; }
static void put32(uint8_t* p, uint32_t v) { p[0] = v; p[1] = v >> 8; p[2] = v >> 16; p[3] = v >> 24; }

// Antwort in Stücken senden (MTU)
static void reply(const String& s) {
  const int chunk = 180;
  for (int i = 0; i < (int)s.length(); i += chunk) {
    String part = s.substring(i, min((int)s.length(), i + chunk));
    // Ist der Sendepuffer voll, schlägt notify fehl: kurz warten und wiederholen
    for (int n = 0; n < 50 && secure && !cmdC->notify((const uint8_t*)part.c_str(), part.length()); n++)
      vTaskDelay(pdMS_TO_TICKS(20));
    vTaskDelay(pdMS_TO_TICKS(5));
  }
}

void bleTask(void*) {
  uint32_t last = 0, lastDbg = 0;
  for (;;) {
    vTaskDelay(pdMS_TO_TICKS(20));
    String cmd;
    {
      Guard g(cmdLock);
      cmd = pendingCmd;
      pendingCmd = "";
    }
    if (cmd.length() && secure) {
      // Die App stellt 0x01 voran und bekommt die Antwort zwischen 0x02 und 0x04.
      // So erkennt sie Anfang und Ende. BLE-Terminals bekommen reinen Text.
      if (cmd[0] == 1) reply("\x02" + handleCommand(cmd.substring(1)) + "\x04");
      else reply(handleCommand(cmd));
    }

    if (secure && debugS > 0 && millis() - lastDbg >= (uint32_t)debugS * 1000) {
      lastDbg = millis();
      reply(debugLine() + "\n");
    }

    if (millis() - last < 1000) continue;
    last = millis();
    Live s = snapshot();
    uint8_t p[24];
    put32(p + 0, timeValid() ? nowUnix() : 0);
    put32(p + 4, s.fix ? s.lat : 0);
    put32(p + 8, s.fix ? s.lon : 0);
    put16(p + 12, (uint16_t)(s.kmh * 10));
    put16(p + 14, (uint16_t)(s.vbat * 1000));
    put32(p + 16, (uint32_t)s.tripM);
    put16(p + 20, (uint16_t)min<uint32_t>(s.tripS, 65535));
    p[22] = s.sats;
    p[23] = (s.fix ? 1 : 0) | (s.usb ? 2 : 0) | (s.warn ? 4 : 0) | (s.crash ? 8 : 0);
    liveC->setValue(p, sizeof p);
    if (secure) liveC->notify();
  }
}
