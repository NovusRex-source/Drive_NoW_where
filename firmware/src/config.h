#pragma once
// Pins und feste Werte. Pinplan: docs/erweiterungen.md

#define FW_VERSION "0.1.0"
#define HOSTNAME   "drivenowwhere"
#define BLE_NAME   "DriveNoWwhere"

// Grundversion
#define PIN_INA_ALERT 1   // INA226 ALERT, aktiv low
#define PIN_GPS_RX    5   // ESP RX  <- GPS TX
#define PIN_GPS_TX    6   // ESP TX  -> GPS RX
#define PIN_SDA       8
#define PIN_SCL       9
#define PIN_SD_CS    10
#define PIN_SD_MOSI  11
#define PIN_SD_SCK   12
#define PIN_SD_MISO  13

// Erweiterungen (werden beim Start erkannt oder per SET eingeschaltet)
#define PIN_BUTTONS   2   // E6 zwei Tasten am Display über eine Ader (ADC)
#define PIN_RPM       4   // E3 PC817, aktiv low
#define PIN_DS18B20   7   // E4 1-Wire

// I2C-Adressen
#define ADDR_INA226  0x40
#define ADDR_MPU6050 0x68
#define ADDR_OLED    0x3C

#define I2C_HZ        100000   // 100 kHz wegen Displaykabel bis 1 m
#define SD_HZ         10000000

// Tasten am Display: Taste 1 direkt nach GND, Taste 2 über 10 kΩ nach GND, 10 kΩ Pullup nach 3,3 V
#define BTN1_MAX_MV   300      // darunter Taste 1
#define BTN2_MAX_MV   2200     // darunter Taste 2, darüber keine
#define BTN_LONG_MS   1200     // ab hier "lang gedrückt"
#define PAGES         4        // Display-Seiten

// Zeiten
#define FLUSH_S        5       // CSV auf SD sichern
#define SUMMARY_S     30       // Zusammenfassung neu schreiben
#define WIFI_RETRY_MS 60000    // bekanntes WLAN suchen
#define STATE_MS      30000    // MQTT-Status senden
#define INFLUX_LINES  200      // Zeilen pro HTTP-Block

// Schwellen
#define MOVING_KMH     3.0f
#define VBAT_LOW      12.2f
#define VBAT_RUNNING  13.0f    // darüber lädt die Lichtmaschine
#define VBAT_NOCHARGE 13.2f
#define VBAT_OVER     14.8f
#define USB_BUS_V      6.0f    // Bus darunter: Betrieb ohne 12 V (USB-C oder 5V-Pin mit 5,1 V)
#define ICE_C          3.0f
#define FUEL_RESERVE_KM 30.0f
