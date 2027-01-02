package ch.drivenowwhere.app

import android.graphics.Bitmap
import android.graphics.Canvas
import androidx.activity.ComponentActivity
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File

/** Zeichnet alle Seiten mit Beispieldaten nach build/bilder/. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = "w400dp-h860dp-xhdpi")
class ScreenshotTest {
    @get:Rule val rule = createAndroidComposeRule<ComponentActivity>()

    private val live = Live(
        firmware = "0.1.0", time = 1798866000, gps = 2, sats = 11, kmh = 63.4, ina = true, volt = 13.82, ma = 112.0,
        sd = true, trip = "2027-01-02_0459", tripKm = 18.4, tripS = 1710, odoKm = 412.0, rangeKm = 146, imu = true,
        roll = 24f, pitch = 6f, rateRoll = 12, ratePitch = -3, rateYaw = 18, temp = 10.8, display = true, page = 4, ip = "192.168.1.20", warn = 32,
    )
    private val settings = Setting.parseList(
        "w1_ssid=Daheim  # WLAN 1\nw1_pass=***  # Passwort\ntank_l=13  # Tank\ncons=4.5  # Verbrauch\nodo_km=412  # km\n" +
            "pages=14  # Seiten\npage_ride=1  # Fahrt\nimu_fwd=x  # Achse\nmq_host=  # Broker\n",
    )
    private val base = UiState(connected = true, live = live, settings = settings)

    private fun shot(name: String, s: UiState) {
        rule.setContent { AppTheme { AppScreen(s, object : Actions {}) } }
        rule.waitForIdle()
        val dir = File("build/bilder").apply { mkdirs() }
        rule.runOnUiThread {
            val v = rule.activity.window.decorView
            val b = Bitmap.createBitmap(v.width, v.height, Bitmap.Config.ARGB_8888)
            v.draw(Canvas(b))
            File(dir, "$name.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) }
        }
    }

    @Test fun live() = shot("live", base)
    @Test fun lage() = shot("lage", base.copy(tab = Tab.LAGE))
    @Test fun fahrten() = shot("fahrten", base.copy(tab = Tab.FAHRTEN, trips = TripFile.parseLs("/trips:\n  2027-01-02_0459.csv  183300 B\n  2027-01-01_1310.csv  90112 B\n/uploaded:\n  2026-12-30_0915.csv  240100 B\n")))
    @Test fun einstellungen() = shot("einstellungen", base.copy(tab = Tab.EINSTELLUNGEN))
    @Test fun start() = shot("start", UiState(step = "Suche Blackbox …"))
}
