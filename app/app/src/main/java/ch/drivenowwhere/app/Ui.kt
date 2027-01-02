package ch.drivenowwhere.app

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import kotlin.math.abs
import kotlin.math.roundToInt

private val Bg = Color(0xFF14171A)
private val Panel = Color(0xFF1E2327)
private val Ink = Color(0xFFE8E6E1)
private val Muted = Color(0xFF9BA3A8)
private val Amber = Color(0xFFF2A33A)
private val Red = Color(0xFFFF7A66)
private val Green = Color(0xFF7BC58F)
private val Num = TextStyle(fontFeatureSettings = "tnum", fontWeight = FontWeight.Medium)

@Composable
fun AppTheme(content: @Composable () -> Unit) = MaterialTheme(
    colorScheme = darkColorScheme(
        primary = Amber, onPrimary = Color(0xFF2A1A00), secondaryContainer = Color(0xFF3B3326), onSecondaryContainer = Amber,
        background = Bg, onBackground = Ink, surface = Bg, onSurface = Ink, onSurfaceVariant = Muted,
        surfaceContainer = Panel, surfaceContainerHigh = Panel, surfaceContainerHighest = Panel,
        outline = Color(0xFF59626A), outlineVariant = Color(0xFF343B41), error = Red,
    ),
    content = content,
)

@Composable
fun AppScreen(s: UiState, a: Actions) {
    val snack = remember { SnackbarHostState() }
    LaunchedEffect(s.message) { s.message?.let { a.messageShown(); snack.showSnackbar(it) } }
    Scaffold(
        snackbarHost = { SnackbarHost(snack) },
        bottomBar = {
            NavigationBar(containerColor = Panel) {
                Tab.entries.forEach { t ->
                    NavigationBarItem(
                        selected = s.tab == t, onClick = { a.tab(t) },
                        icon = { Icon(painterResource(t.icon), null) },
                        label = { Text(t.title, maxLines = 1, fontSize = 12.sp) },
                    )
                }
            }
        },
    ) { pad ->
        Column(Modifier.padding(pad).fillMaxSize()) {
            if (!s.permitted) Notice("Die App braucht die Berechtigung „Geräte in der Nähe“, um die Blackbox zu finden.", "Erlauben", a::askPermission)
            else if (!s.connected) Notice(s.step.ifEmpty { "Verbinde …" })
            if (s.live == null && s.tab != Tab.FAHRTEN) FirstHelp()
            else when (s.tab) {
                Tab.LIVE -> LivePage(s.live!!, s.connected, a)
                Tab.LAGE -> LagePage(s.live!!, s, a)
                Tab.FAHRTEN -> TripsPage(s, a)
                Tab.EINSTELLUNGEN -> SettingsPage(s, a)
            }
        }
    }
}

@Composable
private fun Notice(text: String, button: String? = null, click: () -> Unit = {}) =
    Row(Modifier.fillMaxWidth().background(Color(0xFF3B3326)).padding(16.dp, 10.dp), verticalAlignment = Alignment.CenterVertically) {
        Text(text, Modifier.weight(1f), color = Amber, fontSize = 14.sp)
        if (button != null) TextButton(click) { Text(button) }
    }

@Composable
private fun FirstHelp() = Column(Modifier.padding(24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
    Text("Blackbox koppeln", fontSize = 24.sp, fontWeight = FontWeight.SemiBold)
    Text("1. Zündung ein oder Blackbox per USB versorgen.")
    Text("2. In der Nähe bleiben, die App sucht von selbst.")
    Text("3. Android fragt beim ersten Mal nach einer PIN. Die Blackbox gibt sie beim Start über USB aus (Zeile „BLE-PIN“).")
}

// ---------- Live ----------

@Composable
private fun LivePage(l: Live, on: Boolean, a: Actions) = Page {
    if (l.warnings.isNotEmpty()) Card(colors = CardDefaults.cardColors(Color(0xFF4A231D))) {
        Text(l.warnings.joinToString("\n"), Modifier.fillMaxWidth().padding(16.dp), color = Red, fontWeight = FontWeight.SemiBold)
    }
    Column(Modifier.fillMaxWidth().padding(vertical = 4.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Text(l.kmh?.roundToInt()?.toString() ?: "–", style = Num, fontSize = 104.sp, lineHeight = 108.sp, color = if (on) Ink else Muted)
        Text(when (l.gps) { 2 -> "km/h"; 1 -> "km/h · warte auf GPS"; else -> "km/h · GPS fehlt" }, color = Muted)
    }
    Tiles(
        "Batterie" to if (l.usb) "USB" else l.volt?.let { it.f(2) + " V" },
        "Strom" to l.ma?.takeIf { !l.usb }?.let { it.f(0) + " mA" },
        "Fahrt" to l.tripKm.f(1) + " km",
        "Fahrzeit" to duration(l.tripS),
        "Gesamt" to l.odoKm.f(0) + " km",
        "Reichweite" to l.rangeKm?.let { "$it km" },
        "Temperatur" to l.temp?.let { it.f(1) + " °C" },
        if (l.rpm != null) "Drehzahl" to "${l.rpm} /min" else "Uhrzeit" to l.time?.let { clock(it) },
    )
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        var ask by remember { mutableStateOf(false) }
        Button({ a.send("RESET_TRIP", "Neue Fahrt begonnen") }, Modifier.weight(1f), enabled = on && l.sd) { Text("Neue Fahrt") }
        OutlinedButton({ ask = true }, Modifier.weight(1f), enabled = on) { Text("Vollgetankt") }
        if (ask) Confirm("Vollgetankt?", "Die Reichweite beginnt wieder beim vollen Tank.", "Ja", { ask = false }) { a.send("REFUEL", "Reichweite zurückgesetzt") }
    }
    Section("Blackbox") {
        State("GPS", l.gps > 0, when (l.gps) { 2 -> "${l.sats} Satelliten"; 1 -> "kein Fix, ${l.sats} Satelliten"; else -> "fehlt" })
        State("SD-Karte", l.sd, if (l.sd) "zeichnet auf".takeIf { l.trip != null } ?: "bereit" else "fehlt oder voll")
        State("Spannungsmesser", l.ina)
        State("Lagesensor", l.imu)
        State("Temperaturfühler", l.temp != null)
        State("Display", l.display)
        State("WLAN", l.ip != null, l.ip ?: "nicht verbunden", optional = true)
        State("Home Assistant", l.mqtt, if (l.mqtt) "verbunden" else "nicht verbunden", optional = true)
    }
}

@Composable
private fun State(name: String, ok: Boolean, text: String = if (ok) "ok" else "fehlt", optional: Boolean = false) =
    Row(Modifier.fillMaxWidth().padding(vertical = 6.dp)) {
        Text(name, Modifier.weight(1f))
        Text(text, color = if (ok) Green else if (optional) Muted else Red)
    }

@Composable
private fun Tiles(vararg t: Pair<String, String?>) = Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
    t.toList().chunked(2).forEach { row ->
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            row.forEach { (name, value) ->
                Column(Modifier.weight(1f).background(Panel, RoundedCornerShape(8.dp)).padding(14.dp, 10.dp)) {
                    Text(name, color = Muted, fontSize = 13.sp)
                    Text(value ?: "–", style = Num, fontSize = 22.sp, color = if (value == null) Muted else Ink)
                }
            }
        }
    }
}

// ---------- Lage ----------

@Composable
private fun LagePage(l: Live, s: UiState, a: Actions) = Page {
    if (!l.imu) { Text("Die Blackbox findet den Lagesensor nicht. Stecker J2 prüfen."); return@Page }
    Horizon(l.roll, l.pitch, Modifier.fillMaxWidth().padding(horizontal = 24.dp).aspectRatio(1f))
    val deg = abs(l.roll).roundToInt()
    Text(
        if (deg == 0) "0°" else "$deg° ${if (l.roll > 0) "rechts" else "links"}",
        Modifier.align(Alignment.CenterHorizontally), style = Num, fontSize = 40.sp,
    )
    Tiles(
        "Nick (Bug hoch +)" to "%+d°".format(l.pitch.roundToInt()), "Kippen" to "%+d °/s".format(l.rateRoll),
        "Nicken" to "%+d °/s".format(l.ratePitch), "Drehen" to "%+d °/s".format(l.rateYaw),
    )
    var ask by remember { mutableStateOf(false) }
    Button({ ask = true }, Modifier.fillMaxWidth(), enabled = s.connected) { Text("Nullpunkt setzen") }
    if (ask) Confirm("Nullpunkt setzen?", "Motorrad aufrecht und ruhig hinstellen. Die Blackbox misst eine Sekunde lang.", "Setzen", { ask = false }) {
        a.send("CAL_IMU", "Nullpunkt wird gemessen, ruhig halten")
    }
    val axis = s.settings.find { it.key == "imu_fwd" }?.value ?: return@Page
    Section("Sensorachse in Fahrtrichtung") {
        Text("Neigung und Nick vertauscht oder seitenverkehrt? Andere Achse wählen.", color = Muted, fontSize = 14.sp)
        Chips(listOf("x", "-x", "y", "-y", "z", "-z"), { it == axis }, s.connected, { it }) { a.set("imu_fwd", it) }
    }
}

/** Künstlicher Horizont: Das Motorrad bleibt fest, die Strasse kippt. */
@Composable
private fun Horizon(roll: Float, pitch: Float, m: Modifier) = Canvas(m) {
    val r = size.minDimension / 2
    val clip = Path().apply { addOval(androidx.compose.ui.geometry.Rect(center, r)) }
    clipPath(clip) {
        drawRect(Color(0xFF2B4A5E))
        rotate(-roll, center) {
            val y = center.y + pitch.coerceIn(-40f, 40f) / 40f * r * 0.8f
            drawRect(Color(0xFF4A3B2A), Offset(center.x - 2 * r, y), androidx.compose.ui.geometry.Size(4 * r, 4 * r))
            drawLine(Ink, Offset(center.x - 2 * r, y), Offset(center.x + 2 * r, y), 2.dp.toPx())
        }
    }
    for (d in listOf(-45, -30, -15, 0, 15, 30, 45)) rotate(d.toFloat(), center) {
        drawLine(Ink, Offset(center.x, center.y - r), Offset(center.x, center.y - r * if (d == 0) 0.86f else 0.92f), 2.dp.toPx())
    }
    val w = 5.dp.toPx()
    drawLine(Amber, Offset(center.x - r * 0.5f, center.y), Offset(center.x - r * 0.15f, center.y), w, StrokeCap.Round)
    drawLine(Amber, Offset(center.x + r * 0.15f, center.y), Offset(center.x + r * 0.5f, center.y), w, StrokeCap.Round)
    drawCircle(Amber, w * 0.8f)
    drawCircle(Color(0xFF59626A), r, style = Stroke(2.dp.toPx()))
}

// ---------- Fahrten ----------

@Composable
private fun TripsPage(s: UiState, a: Actions) {
    s.open?.let { TripDetail(it, a); return }
    val trips = s.trips
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(16.dp)) {
        item {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("Fahrten", Modifier.weight(1f), fontSize = 24.sp, fontWeight = FontWeight.SemiBold)
                TextButton(a::loadTrips, enabled = s.connected) { Text("Neu laden") }
            }
        }
        if (trips.isNullOrEmpty()) item {
            Text(if (trips == null) "Die Liste erscheint, sobald die Blackbox verbunden ist." else "Keine Fahrten auf der SD-Karte.", color = Muted)
        }
        items(trips.orEmpty(), key = { it.path }) { f ->
            Row(Modifier.fillMaxWidth().clickable(enabled = s.connected) { a.openTrip(f) }.padding(vertical = 14.dp), verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text(tripTitle(f.name))
                    Text(if (f.name == s.live?.trip) "läuft gerade" else if (f.uploaded) "hochgeladen" else "nur auf der SD-Karte", color = Muted, fontSize = 14.sp)
                }
                Text(if (f.size < 1024) "${f.size} B" else "${f.size / 1024} KB", style = Num, color = Muted)
            }
            HorizontalDivider()
        }
    }
}

@Composable
private fun TripDetail(o: OpenTrip, a: Actions) = Page {
    BackHandler { a.closeTrip() }
    Text(tripTitle(o.file.name), fontSize = 24.sp, fontWeight = FontWeight.SemiBold)
    when {
        o.error != null -> {
            Text(o.error, color = Red)
            Button({ a.openTrip(o.file) }) { Text("Nochmals laden") }
        }
        o.csv == null -> {
            LinearProgressIndicator({ o.progress }, Modifier.fillMaxWidth())
            Text("Lade ${(o.progress * 100).toInt()} % über Bluetooth", color = Muted)
        }
        else -> {
            val t = o.csv.summary
            Tiles(
                "Strecke" to t.km.f(1) + " km", "Dauer" to duration(t.seconds),
                "Höchstgeschwindigkeit" to t.maxKmh.f(0) + " km/h", "Grösste Schräglage" to t.maxLean?.let { it.f(0) + "°" },
                "Tiefste Spannung" to t.minVolt?.let { it.f(2) + " V" }, "GPS-Punkte" to "${t.points}",
            )
            Button({ a.share(true) }, Modifier.fillMaxWidth(), enabled = t.points > 0) { Text("Route teilen (GPX)") }
            if (t.points == 0) Text("Ohne GPS-Fix gibt es keine Route.", color = Muted, fontSize = 14.sp)
            OutlinedButton({ a.share(false) }, Modifier.fillMaxWidth()) { Text("Messwerte teilen (CSV)") }
        }
    }
    TextButton(a::closeTrip) { Text("Zurück zur Liste") }
}

// ---------- Einstellungen ----------

private class Group(val title: String, vararg val keys: Pair<String, String>)

private val GROUPS = listOf(
    Group("Motorrad", "tank_l" to "Tankinhalt (l)", "cons" to "Verbrauch (l/100 km)", "odo_km" to "Gesamtkilometer",
        "rpm_ppr" to "Zündimpulse pro Umdrehung (0 = aus)", "ud1" to "Spannungsabfall D1 (V)", "shunt_mr" to "Shunt INA226 (mΩ)"),
    Group("WLAN", "w1_ssid" to "WLAN daheim", "w1_pass" to "Passwort daheim", "w2_ssid" to "Handy-Hotspot",
        "w2_pass" to "Passwort Hotspot", "up_hotspot" to "Über Hotspot hochladen (0/1)"),
    Group("Home Assistant", "mq_host" to "MQTT-Broker", "mq_port" to "MQTT-Port", "mq_user" to "MQTT-Benutzer",
        "mq_pass" to "MQTT-Passwort", "ifx_url" to "InfluxDB-Adresse", "ifx_auth" to "InfluxDB-Zugang", "hook_url" to "Webhook für unterwegs"),
    Group("System", "tz" to "Zeitzone", "ota_pass" to "Update-Passwort"),
)
private val PAGE_NAMES = listOf("Automatisch", "Fahrt", "Sensoren", "System", "Lage")

@Composable
private fun SettingsPage(s: UiState, a: Actions) = Page {
    val on = s.connected
    val cfg = s.settings.associateBy { it.key }
    var edit by remember { mutableStateOf<Pair<String, Setting>?>(null) }
    var ask by remember { mutableStateOf("") }

    Section("Display") {
        Text("Jetzt anzeigen", color = Muted, fontSize = 14.sp)
        Chips(PAGE_NAMES.indices.toList(), { it == s.live?.page }, on, { PAGE_NAMES[it] }) { a.send("PAGE $it", "Display: ${PAGE_NAMES[it]}") }
        cfg["pages"]?.let { p ->
            Text("Im Stand abwechselnd", color = Muted, fontSize = 14.sp)
            Chips((1..4).toList(), { "$it" in p.value }, on, { PAGE_NAMES[it] }) { n ->
                val v = (1..4).filter { ("$it" in p.value) != (it == n) }.joinToString("")
                if (v.isNotEmpty()) a.set("pages", v)
            }
        }
        cfg["page_ride"]?.let { p ->
            Text("Während der Fahrt", color = Muted, fontSize = 14.sp)
            Chips((1..4).toList(), { "$it" == p.value }, on, { PAGE_NAMES[it] }) { a.set("page_ride", "$it") }
        }
    }
    GROUPS.forEach { g ->
        Section(g.title) {
            g.keys.forEach { (key, label) ->
                cfg[key]?.let { c ->
                    Row(Modifier.fillMaxWidth().clickable(enabled = on) { edit = label to c }.padding(vertical = 12.dp)) {
                        Text(label, Modifier.weight(1f))
                        Spacer(Modifier.width(12.dp))
                        Text(if (c.secret && c.value.isNotEmpty()) "gesetzt" else c.value.ifEmpty { "leer" }, Modifier.widthIn(max = 170.dp), color = Muted, maxLines = 1)
                    }
                }
            }
        }
    }
    Section("Wartung") {
        OutlinedButton({ a.send("UPLOAD_NOW", "Blackbox sucht WLAN und lädt hoch") }, Modifier.fillMaxWidth(), enabled = on) { Text("Fahrten jetzt hochladen") }
        OutlinedButton({ ask = "pin" }, Modifier.fillMaxWidth(), enabled = on) { Text("Bluetooth-PIN ändern") }
        OutlinedButton({ ask = "reboot" }, Modifier.fillMaxWidth(), enabled = on) { Text("Blackbox neu starten") }
        OutlinedButton({ ask = "format" }, Modifier.fillMaxWidth(), enabled = on, colors = ButtonDefaults.outlinedButtonColors(contentColor = Red)) { Text("SD-Karte löschen") }
    }
    Section("Befehl senden") {
        var cmd by remember { mutableStateOf("") }
        OutlinedTextField(cmd, { cmd = it }, Modifier.fillMaxWidth(), placeholder = { Text("z. B. STATUS oder HELP") }, singleLine = true,
            trailingIcon = { TextButton({ a.console(cmd.trim()) }, enabled = on && cmd.isNotBlank()) { Text("Senden") } })
        if (s.console.isNotEmpty()) Text(s.console, fontFamily = FontFamily.Monospace, fontSize = 12.sp, lineHeight = 17.sp)
    }
    Text("App 0.1.0 · Firmware ${s.live?.firmware}", color = Muted, fontSize = 13.sp)

    edit?.let { (label, c) -> EditDialog(label, c, { edit = null }) { a.set(c.key, it) } }
    val close = { ask = "" }
    when (ask) {
        "reboot" -> Confirm("Neu starten?", "Die Verbindung bricht kurz ab. Die laufende Fahrt wird abgeschlossen.", "Neu starten", close) { a.send("REBOOT", "Blackbox startet neu") }
        "format" -> Confirm("SD-Karte löschen?", "Alle Fahrten auf der Karte gehen verloren, auch nicht hochgeladene. Das lässt sich nicht rückgängig machen.", "Alles löschen", close) { a.send("FORMAT_SD JA", "Karte gelöscht, Blackbox startet neu") }
        "pin" -> EditDialog("Neue PIN (6 Ziffern)", Setting("pin", "", "Gilt ab der nächsten Kopplung. Die erste Ziffer darf keine 0 sein."), close, { Regex("[1-9][0-9]{5}").matches(it) }) { a.send("PIN $it", "Neue PIN gespeichert") }
    }
}

@Composable
private fun EditDialog(label: String, c: Setting, close: () -> Unit, valid: (String) -> Boolean = { true }, save: (String) -> Unit) {
    var v by remember { mutableStateOf(if (c.secret) "" else c.value) }
    val number = c.key in setOf("tank_l", "cons", "odo_km", "rpm_ppr", "ud1", "shunt_mr", "mq_port", "up_hotspot", "pin")
    val ok = valid(v) && (!number || v.isEmpty() || v.toDoubleOrNull() != null) && !(c.secret && v.isEmpty())
    AlertDialog(
        onDismissRequest = close,
        title = { Text(label) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                OutlinedTextField(v, { v = if (number) it.replace(',', '.') else it }, singleLine = true, modifier = Modifier.fillMaxWidth(),
                    visualTransformation = if (c.secret) PasswordVisualTransformation() else VisualTransformation.None,
                    keyboardOptions = KeyboardOptions(keyboardType = if (number) KeyboardType.Decimal else if (c.secret) KeyboardType.Password else KeyboardType.Text))
                Text(c.help, color = Muted, fontSize = 13.sp)
                if (c.secret && c.value.isNotEmpty()) TextButton({ save(""); close() }) { Text("Gespeicherten Wert löschen") }
            }
        },
        confirmButton = { TextButton({ save(v); close() }, enabled = ok) { Text("Speichern") } },
        dismissButton = { TextButton(close) { Text("Abbrechen") } },
    )
}

// ---------- Bausteine ----------

@Composable
private fun Page(content: @Composable ColumnScope.() -> Unit) =
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), Arrangement.spacedBy(12.dp), content = content)

@Composable
private fun Section(title: String, content: @Composable ColumnScope.() -> Unit) =
    Column(Modifier.fillMaxWidth().padding(top = 12.dp), Arrangement.spacedBy(4.dp)) {
        Text(title, color = Amber, fontWeight = FontWeight.SemiBold, fontSize = 17.sp)
        content()
    }

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun <T> Chips(all: List<T>, selected: (T) -> Boolean, on: Boolean, name: (T) -> String, click: (T) -> Unit) =
    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        all.forEach { FilterChip(selected(it), { click(it) }, { Text(name(it)) }, enabled = on) }
    }

@Composable
private fun Confirm(title: String, text: String, yes: String, close: () -> Unit, act: () -> Unit) = AlertDialog(
    onDismissRequest = close, title = { Text(title) }, text = { Text(text) },
    confirmButton = { TextButton({ act(); close() }) { Text(yes) } },
    dismissButton = { TextButton(close) { Text("Abbrechen") } },
)

private fun clock(t: Long) = DateTimeFormatter.ofPattern("HH:mm").format(Instant.ofEpochSecond(t).atZone(ZoneId.systemDefault()))

/** 2027-01-02_0459 (UTC) -> 02.01.2027, 05:59 */
internal fun tripTitle(name: String): String = runCatching {
    val t = java.time.LocalDateTime.parse(name.take(15), DateTimeFormatter.ofPattern("yyyy-MM-dd_HHmm"))
    DateTimeFormatter.ofPattern("dd.MM.yyyy, HH:mm").format(t.atZone(ZoneId.of("UTC")).withZoneSameInstant(ZoneId.systemDefault())) +
        name.drop(15).replace("_", " · Teil ")
}.getOrDefault(name)
