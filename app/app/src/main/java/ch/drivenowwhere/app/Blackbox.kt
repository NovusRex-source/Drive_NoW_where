package ch.drivenowwhere.app

import android.annotation.SuppressLint
import android.bluetooth.*
import android.bluetooth.le.ScanCallback
import android.bluetooth.le.ScanFilter
import android.bluetooth.le.ScanResult
import android.bluetooth.le.ScanSettings
import android.content.Context
import android.os.Build
import android.os.ParcelUuid
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.delay
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withTimeout
import kotlinx.coroutines.withTimeoutOrNull
import java.io.IOException
import java.util.UUID

/** Bluetooth-Verbindung zur Blackbox. Die Berechtigungen prüft MainActivity vor dem ersten Aufruf. */
@SuppressLint("MissingPermission")
class Blackbox(private val ctx: Context) {
    private val adapter get() = ctx.getSystemService(BluetoothManager::class.java).adapter

    private class Link {
        val events = Channel<String>(Channel.UNLIMITED)
        val parser = FrameParser()
        @Volatile var gatt: BluetoothGatt? = null
        @Volatile var cmd: BluetoothGattCharacteristic? = null
        @Volatile var answer: CompletableDeferred<String>? = null
        @Volatile var open = true
    }

    @Volatile private var link: Link? = null
    private val lock = Mutex()

    val connected get() = link?.let { it.open && it.cmd != null } == true
    val bluetoothOn get() = adapter?.isEnabled == true

    /** Verbindet und koppelt beim ersten Mal. [step] meldet den Fortschritt für die Anzeige. */
    suspend fun connect(step: (String) -> Unit) {
        close()
        step("Suche Blackbox …")
        val device = scan() ?: throw IOException("Blackbox nicht gefunden. Ist die Zündung an?")
        val l = Link()
        link = l
        try {
            step("Verbinde …")
            l.gatt = device.connectGatt(ctx, false, callback(l), BluetoothDevice.TRANSPORT_LE)
            l.await("connected", 15_000)
            if (device.bondState != BluetoothDevice.BOND_BONDED) {
                step("Kopplung: PIN der Blackbox eingeben")
                device.createBond()
                withTimeoutOrNull(90_000) {
                    while (device.bondState != BluetoothDevice.BOND_BONDED) {
                        if (!l.open) throw IOException("Kopplung abgebrochen. Stimmt die PIN?")
                        delay(200)
                    }
                } ?: throw IOException("Keine PIN eingegeben")
                delay(500)
            }
            step("Lese Dienste …")
            val g = l.gatt!!
            g.requestMtu(247)
            l.await("mtu", 5_000)
            g.discoverServices()
            l.await("services", 10_000)
            val c = g.getService(SERVICE)?.getCharacteristic(COMMAND) ?: throw IOException("Blackbox-Dienst fehlt")
            g.setCharacteristicNotification(c, true)
            val cccd = c.getDescriptor(CCCD) ?: throw IOException("Blackbox-Dienst fehlt")
            if (Build.VERSION.SDK_INT >= 33) g.writeDescriptor(cccd, BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE)
            else {
                @Suppress("DEPRECATION") run {
                    cccd.value = BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE
                    g.writeDescriptor(cccd)
                }
            }
            l.await("descriptor", 10_000)
            g.requestConnectionPriority(BluetoothGatt.CONNECTION_PRIORITY_HIGH)
            l.cmd = c
        } catch (e: Exception) {
            close()
            if (e is TimeoutCancellationException) throw IOException("Blackbox antwortet nicht")
            throw e
        }
    }

    /** Schickt einen Befehl und wartet auf die vollständige Antwort. Immer nur einer gleichzeitig. */
    suspend fun command(text: String, timeoutMs: Long = 6_000): String = lock.withLock {
        val l = link?.takeIf { it.open } ?: throw IOException("Nicht verbunden")
        val g = l.gatt ?: throw IOException("Nicht verbunden")
        val c = l.cmd ?: throw IOException("Nicht verbunden")
        val answer = CompletableDeferred<String>()
        l.parser.reset()
        l.answer = answer
        val data = FrameParser.request(text)
        val sent = if (Build.VERSION.SDK_INT >= 33) {
            g.writeCharacteristic(c, data, BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT) == BluetoothStatusCodes.SUCCESS
        } else {
            @Suppress("DEPRECATION") run {
                c.writeType = BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT
                c.value = data
                g.writeCharacteristic(c)
            }
        }
        try {
            if (!sent) throw IOException("Senden fehlgeschlagen")
            withTimeoutOrNull(timeoutMs) { answer.await() } ?: throw IOException("Keine Antwort von der Blackbox")
        } finally {
            l.answer = null
        }
    }

    fun close() {
        val l = link ?: return
        link = null
        l.drop("Getrennt")
        l.gatt?.disconnect()
        l.gatt?.close()
    }

    private suspend fun scan(): BluetoothDevice? {
        val scanner = adapter?.bluetoothLeScanner ?: throw IOException("Bluetooth ist ausgeschaltet")
        val found = CompletableDeferred<BluetoothDevice?>()
        val cb = object : ScanCallback() {
            override fun onScanResult(type: Int, r: ScanResult) { found.complete(r.device) }
            override fun onScanFailed(error: Int) { found.complete(null) }
        }
        val filter = ScanFilter.Builder().setServiceUuid(ParcelUuid(SERVICE)).build()
        val settings = ScanSettings.Builder().setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY).build()
        scanner.startScan(listOf(filter), settings, cb)
        try {
            return withTimeoutOrNull(12_000) { found.await() }
        } finally {
            runCatching { scanner.stopScan(cb) }
        }
    }

    private suspend fun Link.await(what: String, ms: Long) = withTimeout(ms) {
        while (true) {
            if (!open) throw IOException("Verbindung verloren")
            val e = events.receive()
            if (e == what) break
            if (e == "lost") throw IOException("Verbindung verloren")
        }
    }

    private fun Link.drop(reason: String) {
        open = false
        events.trySend("lost")
        answer?.completeExceptionally(IOException(reason))
    }

    private fun callback(l: Link) = object : BluetoothGattCallback() {
        override fun onConnectionStateChange(g: BluetoothGatt, status: Int, state: Int) {
            if (state == BluetoothProfile.STATE_CONNECTED) l.events.trySend("connected")
            else if (state == BluetoothProfile.STATE_DISCONNECTED) {
                l.drop("Verbindung verloren")
                g.close()
            }
        }
        override fun onMtuChanged(g: BluetoothGatt, mtu: Int, status: Int) { l.events.trySend("mtu") }
        override fun onServicesDiscovered(g: BluetoothGatt, status: Int) { l.events.trySend("services") }
        override fun onDescriptorWrite(g: BluetoothGatt, d: BluetoothGattDescriptor, status: Int) { l.events.trySend("descriptor") }
        override fun onCharacteristicWrite(g: BluetoothGatt, c: BluetoothGattCharacteristic, status: Int) {
            if (status != BluetoothGatt.GATT_SUCCESS)
                l.answer?.completeExceptionally(IOException("Blackbox lehnt ab. Kopplung in den Android-Einstellungen löschen und neu koppeln."))
        }
        override fun onCharacteristicChanged(g: BluetoothGatt, c: BluetoothGattCharacteristic, value: ByteArray) {
            if (c.uuid == COMMAND) l.parser.feed(value)?.let { l.answer?.complete(it) }
        }
        @Deprecated("bis Android 12")
        override fun onCharacteristicChanged(g: BluetoothGatt, c: BluetoothGattCharacteristic) {
            @Suppress("DEPRECATION")
            if (Build.VERSION.SDK_INT < 33) onCharacteristicChanged(g, c, c.value)
        }
    }

    private companion object {
        val SERVICE: UUID = UUID.fromString("84c3b60a-6344-449c-92c1-7f0421716c84")
        val COMMAND: UUID = UUID.fromString("45c34b0e-786d-4129-a802-825f777d6250")
        val CCCD: UUID = UUID.fromString("00002902-0000-1000-8000-00805f9b34fb")
    }
}
