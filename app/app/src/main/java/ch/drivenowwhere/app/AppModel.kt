package ch.drivenowwhere.app

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.IOException

enum class Tab(val title: String, val icon: Int) {
    LIVE("Live", R.drawable.ic_live),
    LAGE("Lage", R.drawable.ic_lage),
    FAHRTEN("Fahrten", R.drawable.ic_fahrten),
    EINSTELLUNGEN("Einstellungen", R.drawable.ic_settings),
}

data class OpenTrip(val file: TripFile, val progress: Float = 0f, val csv: TripCsv? = null, val error: String? = null)

data class UiState(
    val tab: Tab = Tab.LIVE,
    val permitted: Boolean = true,
    val connected: Boolean = false,
    val step: String = "",
    val live: Live? = null,
    val settings: List<Setting> = emptyList(),
    val trips: List<TripFile>? = null,
    val open: OpenTrip? = null,
    val message: String? = null,
    val console: String = "",
)

/** Alles, was die Oberfläche auslösen kann. */
interface Actions {
    fun tab(t: Tab) {}
    fun askPermission() {}
    fun send(cmd: String, done: String) {}
    fun set(key: String, value: String) {}
    fun loadTrips() {}
    fun openTrip(f: TripFile) {}
    fun closeTrip() {}
    fun share(gpx: Boolean) {}
    fun console(cmd: String) {}
    fun messageShown() {}
}

class AppModel(app: Application) : AndroidViewModel(app), Actions {
    private val box = Blackbox(app)
    private val _state = MutableStateFlow(UiState())
    val state: StateFlow<UiState> = _state
    private var loop: Job? = null
    private var download: Job? = null
    private var csvText = ""

    var onPermission: () -> Unit = {}
    var onShare: (File, String) -> Unit = { _, _ -> }

    fun permitted(yes: Boolean) = _state.update { it.copy(permitted = yes) }

    /** Nur im Vordergrund verbunden: schont den Handyakku. */
    fun start() {
        if (loop?.isActive == true) return
        loop = viewModelScope.launch {
            while (true) {
                try {
                    if (!box.bluetoothOn) throw IOException("Bluetooth ist ausgeschaltet")
                    box.connect { s -> _state.update { it.copy(step = s) } }
                    val first = Live.parse(firstAnswer())
                    _state.update { it.copy(connected = true, step = "", live = first) }
                    loadSettings()
                    if (_state.value.tab == Tab.FAHRTEN) loadTrips()
                    poll()
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Exception) {
                    _state.update { it.copy(connected = false, step = e.message ?: "Verbindung verloren") }
                }
                box.close()
                delay(3000)
            }
        }
    }

    fun stop() {
        loop?.cancel()
        loop = null
        box.close()
        _state.update { it.copy(connected = false, step = "") }
    }

    override fun onCleared() = box.close()

    /** Direkt nach dem Verbinden läuft die Verschlüsselung evtl. noch an. */
    private suspend fun firstAnswer(): String {
        repeat(3) { runCatching { return box.command("JSON", 4_000) }.onFailure { if (it is CancellationException) throw it } }
        throw IOException("Keine Antwort. Ist die Firmware der Blackbox aktuell?")
    }

    private suspend fun poll() {
        var misses = 0
        while (box.connected) {
            try {
                val l = Live.parse(box.command("JSON"))
                misses = 0
                _state.update { it.copy(live = l) }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                if (++misses >= 3) throw IOException("Verbindung verloren")
            }
            delay(if (_state.value.tab == Tab.LAGE) 60 else 1000)
        }
        throw IOException("Verbindung verloren")
    }

    private suspend fun loadSettings() {
        val s = Setting.parseList(box.command("LIST", 10_000))
        _state.update { it.copy(settings = s) }
    }

    private fun run(block: suspend () -> Unit) = viewModelScope.launch {
        try {
            block()
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            say(e.message ?: "Fehler")
        }
    }

    private fun say(text: String) = _state.update { it.copy(message = text) }

    override fun tab(t: Tab) {
        _state.update { it.copy(tab = t) }
        if (t == Tab.FAHRTEN && _state.value.connected) loadTrips()
    }

    override fun askPermission() = onPermission()

    override fun send(cmd: String, done: String) {
        run {
            val a = box.command(cmd, if (cmd.startsWith("FORMAT_SD")) 60_000 else 6_000)
            say(if (a.startsWith("ERR")) a.removePrefix("ERR ") else done)
        }
    }

    override fun set(key: String, value: String) {
        run {
            val a = box.command("SET $key=$value")
            if (a.startsWith("ERR")) throw IOException(a.removePrefix("ERR "))
            loadSettings()
            say("Gespeichert")
        }
    }

    override fun loadTrips() {
        run {
            val a = box.command("LS", 15_000)
            if (a.startsWith("ERR")) {
                _state.update { it.copy(trips = emptyList()) }
                throw IOException(a.removePrefix("ERR "))
            }
            _state.update { it.copy(trips = TripFile.parseLs(a)) }
        }
    }

    override fun openTrip(f: TripFile) {
        download?.cancel()
        _state.update { it.copy(open = OpenTrip(f)) }
        download = viewModelScope.launch {
            try {
                csvText = read(f)
                val csv = TripCsv(csvText)
                _state.update { it.copy(open = OpenTrip(f, 1f, csv)) }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                _state.update { it.copy(open = OpenTrip(f, error = e.message ?: "Fehler")) }
            }
        }
    }

    /** Lädt die Datei in Stücken. Die laufende Fahrt wächst dabei, darum gilt die Grösse vom Anfang. */
    private suspend fun read(f: TripFile): String {
        val out = ByteArrayOutputStream()
        var total = -1
        while (total < 0 || out.size() < total) {
            val a = box.command("READ ${f.path} ${out.size()}", 15_000)
            if (a.startsWith("ERR")) throw IOException(a.removePrefix("ERR "))
            if (total < 0) total = a.substringBefore('\n').toInt()
            val part = a.substringAfter('\n', "").toByteArray()
            if (part.isEmpty()) break
            out.write(part)
            _state.update { it.copy(open = OpenTrip(f, out.size().toFloat() / total.coerceAtLeast(1))) }
        }
        return out.toString("UTF-8")
    }

    override fun closeTrip() {
        download?.cancel()
        _state.update { it.copy(open = null) }
    }

    override fun share(gpx: Boolean) {
        val o = _state.value.open ?: return
        val csv = o.csv ?: return
        run {
            val dir = File(getApplication<Application>().cacheDir, "fahrten").apply { mkdirs() }
            val file = File(dir, o.file.name + if (gpx) ".gpx" else ".csv")
            file.writeText(if (gpx) csv.toGpx(o.file.name) else csvText)
            onShare(file, if (gpx) "application/gpx+xml" else "text/csv")
        }
    }

    override fun console(cmd: String) {
        run {
            _state.update { it.copy(console = "> $cmd") }
            val a = box.command(cmd, 15_000)
            _state.update { it.copy(console = "> $cmd\n$a") }
        }
    }

    override fun messageShown() = _state.update { it.copy(message = null) }
}
