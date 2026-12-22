// Zeit (Systemuhr läuft in UTC, gestellt von GPS oder NTP) und Hilfsfunktionen.

#include "app.h"
#include <sys/time.h>
#include <time.h>

bool timeValid() { return time(nullptr) > 1700000000; }
uint32_t nowUnix() { return (uint32_t)time(nullptr); }

void setUnix(uint32_t t) {
  struct timeval tv = {(time_t)t, 0};
  settimeofday(&tv, nullptr);
}

String isoTime(uint32_t t) {
  time_t tt = t;
  struct tm g;
  gmtime_r(&tt, &g);
  char b[24];
  strftime(b, sizeof b, "%Y-%m-%dT%H:%M:%SZ", &g);
  return b;
}

String tripStamp(uint32_t t) {
  time_t tt = t;
  struct tm g;
  gmtime_r(&tt, &g);
  char b[20];
  strftime(b, sizeof b, "%Y-%m-%d_%H%M", &g);
  return b;
}

// Ortszeit HH:MM für die Anzeige (Zeitzone aus Einstellung tz)
String localClock() {
  if (!timeValid()) return "--:--";
  time_t tt = time(nullptr);
  struct tm l;
  localtime_r(&tt, &l);
  char b[8];
  strftime(b, sizeof b, "%H:%M", &l);
  return b;
}

// Tage seit 1970-01-01 (Howard Hinnant), unabhängig von der Zeitzone
static int64_t daysFromCivil(int y, int m, int d) {
  y -= m <= 2;
  const int era = (y >= 0 ? y : y - 399) / 400;
  const int yoe = y - era * 400;
  const int doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1;
  const int doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
  return (int64_t)era * 146097 + doe - 719468;
}

uint32_t parseIso(const char* s) {
  int Y, Mo, D, h, mi, se;
  if (sscanf(s, "%d-%d-%dT%d:%d:%d", &Y, &Mo, &D, &h, &mi, &se) != 6) return 0;
  return (uint32_t)(daysFromCivil(Y, Mo, D) * 86400 + h * 3600 + mi * 60 + se);
}

double haversine(double lat1, double lon1, double lat2, double lon2) {
  const double R = 6371000.0, k = PI / 180.0;
  double dlat = (lat2 - lat1) * k, dlon = (lon2 - lon1) * k;
  double a = sin(dlat / 2) * sin(dlat / 2) + cos(lat1 * k) * cos(lat2 * k) * sin(dlon / 2) * sin(dlon / 2);
  return 2 * R * atan2(sqrt(a), sqrt(1 - a));
}

// Teilt eine CSV-Zeile, leere Felder bleiben erhalten. Gibt die Anzahl Felder zurück.
int splitCsv(const String& line, String* out, int max) {
  int n = 0, start = 0;
  int len = line.length();
  while (n < max) {
    int c = line.indexOf(',', start);
    if (c < 0) c = len;
    out[n++] = line.substring(start, c);
    out[n - 1].trim();
    if (c >= len) break;
    start = c + 1;
  }
  return n;
}
