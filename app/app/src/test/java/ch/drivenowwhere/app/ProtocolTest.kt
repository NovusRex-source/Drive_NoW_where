package ch.drivenowwhere.app

import org.junit.Assert.*
import org.junit.Test

class ProtocolTest {
    @Test fun frameAcrossPartsAndDebugLines() {
        val p = FrameParser()
        val all = "DBG x\n".toByteArray() + byteArrayOf(2) + "Grösse °".toByteArray() + byteArrayOf(4)
        var out: String? = null
        for (b in all) p.feed(byteArrayOf(b))?.let { out = it }   // auch Umlaute über Paketgrenzen
        assertEquals("Grösse °", out)
    }

    @Test fun liveWithMissingSensors() {
        val l = Live.parse("""{"fw":"0.1.0","gps":1,"sat":0,"ina":true,"usb":true,"sd":true,"km":0.00,"s":5,"odo":0.0,"imu":false,"warn":9}""")
        assertNull(l.kmh); assertNull(l.temp); assertNull(l.volt)
        assertEquals(listOf("Batterie schwach", "Kein GPS"), l.warnings)
    }

    @Test fun settings() {
        val l = Setting.parseList("ifx_url=http://a/write?db=x&p=1  # InfluxDB, z. B. http://b?c=d\nw1_pass=***  # Passwort\npages=14  # Seiten\n")
        assertEquals("http://a/write?db=x&p=1", l[0].value)
        assertTrue(l[1].secret)
        assertEquals("14", l[2].value)
    }

    @Test fun trips() {
        val l = TripFile.parseLs("/trips:\n  2027-01-02_0459.csv  833 B\n  2027-01-02_0459.json  168 B\n/uploaded:\n  2027-01-03_0800.csv  9 B\n")
        assertEquals(listOf("/uploaded/2027-01-03_0800.csv", "/trips/2027-01-02_0459.csv"), l.map { it.path })
    }

    @Test fun csvToSummaryAndGpx() {
        val c = TripCsv(
            "ts,lat,lon,alt,speed_kmh,heading,sats,pdop,vbat,ibat,lean,rpm,temp\n" +
                "2027-01-02T04:59:00Z,,,,,,0,,12.50,100,0.0,,10.0\n" +
                "2027-01-02T04:59:01Z,47.0000000,8.0000000,500.0,36.0,0.0,9,1.20,12.60,100,-5.0,,10.0\n" +
                "2027-01-02T04:59:02Z,47.0000900,8.0000000,500.0,36.0,0.0,9,1.20,12.60,100,3.0,,10.0\n" +
                "2027-01-02T04:59:03Z,47.00",
        )
        assertEquals(0.010, c.summary.km, 0.0002)
        assertEquals(2L, c.summary.seconds)
        assertEquals(12.5, c.summary.minVolt!!, 0.0)
        assertEquals(5.0, c.summary.maxLean!!, 0.0)
        assertEquals(2, Regex("<trkpt").findAll(c.toGpx("x")).count())
    }
}
