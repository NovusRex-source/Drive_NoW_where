package ch.drivenowwhere.app

import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.time.Instant
import java.util.Locale
import kotlin.math.asin
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt

/** Setzt Antworten der Blackbox zusammen: 0x02 Text 0x04. Alles ausserhalb (z. B. Debug-Zeilen) fällt weg. */
class FrameParser {
    private val buf = ByteArrayOutputStream()
    private var inside = false

    fun reset() {
        buf.reset()
        inside = false
    }

    /** Gibt die Antwort zurück, sobald sie vollständig ist. */
    fun feed(part: ByteArray): String? {
        for (b in part) when {
            b == START -> { buf.reset(); inside = true }
            b == END && inside -> { inside = false; return buf.toByteArray().toString(Charsets.UTF_8) }
            inside -> buf.write(b.toInt())
        }
        return null
    }

    companion object {
        private const val START: Byte = 2
        private const val END: Byte = 4
        fun request(cmd: String): ByteArray = byteArrayOf(1) + cmd.toByteArray(Charsets.UTF_8)
    }
}

/** Live-Werte aus dem Befehl JSON. null = Sensor fehlt oder Wert unbekannt. */
data class Live(
    val firmware: String = "",
    val time: Long? = null,
    val gps: Int = 0,               // 0 fehlt, 1 kein Fix, 2 Fix
    val sats: Int = 0,
    val lat: Double? = null,
    val lon: Double? = null,
    val kmh: Double? = null,
    val ina: Boolean = false,
    val usb: Boolean = false,
    val volt: Double? = null,
    val ma: Double? = null,
    val sd: Boolean = false,
    val trip: String? = null,
    val tripKm: Double = 0.0,
    val tripS: Long = 0,
    val odoKm: Double = 0.0,
    val rangeKm: Int? = null,
    val pending: Int = 0,
    val imu: Boolean = false,
    val roll: Float = 0f,
    val pitch: Float = 0f,
    val rateRoll: Int = 0,
    val ratePitch: Int = 0,
    val rateYaw: Int = 0,
    val temp: Double? = null,
    val rpm: Int? = null,
    val display: Boolean = false,
    val page: Int = 0,
    val ip: String? = null,
    val mqtt: Boolean = false,
    val warn: Int = 0,
) {
    val warnings: List<String> get() = WARN.filterIndexed { i, _ -> warn and (1 shl i) != 0 }

    companion object {
        /** Reihenfolge wie die Bits WARN_… in firmware/src/app.h */
        private val WARN = listOf(
            "Batterie schwach", "Ladung zu gering", "Überspannung: Regler prüfen", "Kein GPS",
            "Sturz erkannt", "Glätte möglich", "Tank auf Reserve",
        )

        fun parse(json: String): Live {
            val o = JSONObject(json)
            fun d(k: String) = if (o.has(k)) o.getDouble(k) else null
            fun s(k: String) = if (o.has(k)) o.getString(k) else null
            return Live(
                firmware = o.optString("fw"), time = if (o.has("t")) o.getLong("t") else null,
                gps = o.optInt("gps"), sats = o.optInt("sat"), lat = d("lat"), lon = d("lon"), kmh = d("kmh"),
                ina = o.optBoolean("ina"), usb = o.optBoolean("usb"), volt = d("v"), ma = d("ma"),
                sd = o.optBoolean("sd"), trip = s("trip"), tripKm = d("km") ?: 0.0, tripS = o.optLong("s"),
                odoKm = d("odo") ?: 0.0, rangeKm = d("range")?.toInt(), pending = o.optInt("pend"),
                imu = o.optBoolean("imu"), roll = (d("roll") ?: 0.0).toFloat(), pitch = (d("pitch") ?: 0.0).toFloat(),
                rateRoll = o.optInt("rr"), ratePitch = o.optInt("rp"), rateYaw = o.optInt("ry"),
                temp = d("temp"), rpm = if (o.has("rpm")) o.getInt("rpm") else null,
                display = o.optBoolean("disp"), page = o.optInt("page"), ip = s("ip"), mqtt = o.optBoolean("mqtt"),
                warn = o.optInt("warn"),
            )
        }
    }
}

/** Eine Zeile aus LIST: name=wert  # Hilfe */
data class Setting(val key: String, val value: String, val help: String) {
    val secret get() = key in SECRET

    companion object {
        private val SECRET = setOf("w1_pass", "w2_pass", "mq_pass", "ifx_auth", "hook_url", "ota_pass")

        fun parseList(text: String): List<Setting> = text.lines().mapNotNull { line ->
            val eq = line.indexOf('=')
            val hash = line.lastIndexOf("  # ")
            if (eq < 1 || hash < eq) null
            else Setting(line.substring(0, eq), line.substring(eq + 1, hash), line.substring(hash + 4))
        }
    }
}

/** Fahrt-Datei aus LS. */
data class TripFile(val path: String, val size: Long) {
    val name get() = path.substringAfterLast('/').removeSuffix(".csv")
    val uploaded get() = path.startsWith("/uploaded/")

    companion object {
        /** Neueste zuerst. */
        fun parseLs(text: String): List<TripFile> {
            var dir = ""
            val out = mutableListOf<TripFile>()
            for (line in text.lines()) {
                if (line.startsWith("/")) { dir = line.trim().removeSuffix(":"); continue }
                val m = ROW.matchEntire(line.trim()) ?: continue
                if (m.groupValues[1].endsWith(".csv")) out += TripFile("$dir/${m.groupValues[1]}", m.groupValues[2].toLong())
            }
            return out.sortedByDescending { it.name }
        }

        private val ROW = Regex("""(\S+)\s+(\d+) B""")
    }
}

data class Point(val time: String, val lat: Double?, val lon: Double?, val alt: Double?, val kmh: Double?)

data class TripSummary(val km: Double, val seconds: Long, val maxKmh: Double, val minVolt: Double?, val maxLean: Double?, val points: Int)

/** Fahrt als CSV, Spalten über den Kopf gefunden. Eine abgeschnittene letzte Zeile stört nicht. */
class TripCsv(text: String) {
    val points: List<Point>
    val summary: TripSummary

    init {
        val lines = text.lines().filter { it.isNotBlank() }
        val head = lines.firstOrNull()?.split(',') ?: emptyList()
        val rows = lines.drop(1).map { it.split(',') }.filter { it.size == head.size }
        fun List<String>.num(k: String) = head.indexOf(k).takeIf { it >= 0 }?.let { this[it].toDoubleOrNull() }
        points = rows.map { Point(it[0], it.num("lat"), it.num("lon"), it.num("alt"), it.num("speed_kmh")) }
        var m = 0.0
        var prev: Point? = null
        for (p in points) {
            val q = prev
            if (q?.lat != null && q.lon != null && p.lat != null && p.lon != null && max(q.kmh ?: 0.0, p.kmh ?: 0.0) > 3)
                m += distance(q.lat, q.lon, p.lat, p.lon)
            prev = p
        }
        val t = points.mapNotNull { runCatching { Instant.parse(it.time).epochSecond }.getOrNull() }
        summary = TripSummary(
            km = m / 1000, seconds = if (t.isEmpty()) 0 else t.last() - t.first(),
            maxKmh = points.maxOfOrNull { it.kmh ?: 0.0 } ?: 0.0,
            minVolt = rows.mapNotNull { it.num("vbat") }.filter { it > 5 }.minOrNull(),
            maxLean = rows.mapNotNull { it.num("lean") }.maxOfOrNull { kotlin.math.abs(it) },
            points = points.count { it.lat != null },
        )
    }

    fun toGpx(name: String): String = buildString {
        append("<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n")
        append("<gpx version=\"1.1\" creator=\"Drive NoW where\" xmlns=\"http://www.topografix.com/GPX/1/1\">\n")
        append("<trk><name>$name</name><trkseg>\n")
        for (p in points) if (p.lat != null && p.lon != null) {
            append("<trkpt lat=\"${p.lat}\" lon=\"${p.lon}\">")
            if (p.alt != null) append("<ele>${p.alt}</ele>")
            append("<time>${p.time}</time></trkpt>\n")
        }
        append("</trkseg></trk>\n</gpx>\n")
    }

    private fun distance(a1: Double, o1: Double, a2: Double, o2: Double): Double {
        val r = Math.PI / 180
        val h = sin((a2 - a1) * r / 2).pow(2) + cos(a1 * r) * cos(a2 * r) * sin((o2 - o1) * r / 2).pow(2)
        return 2 * 6371000 * asin(sqrt(h))
    }
}

fun duration(s: Long): String = if (s >= 3600) "${s / 3600} h ${s % 3600 / 60} min" else "${s / 60} min"
fun Double.f(digits: Int): String = String.format(Locale.GERMAN, "%.${digits}f", this)
