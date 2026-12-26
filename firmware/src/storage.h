#pragma once
// Speicher für Fahrten: microSD oder, mit -DSIM_SD, LittleFS im Flash des ESP.
// SIM_SD ersetzt die SD-Karte für Tests ohne SD-Modul (env:test, 64 KB).

#ifdef SIM_SD
#include <LittleFS.h>
#define STORE LittleFS
#define STORE_NAME "SD (simuliert, Flash)"
#else
#include <SD.h>
#define STORE SD
#define STORE_NAME "SD"
#endif
