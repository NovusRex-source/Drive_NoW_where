package ch.drivenowwhere.app

import android.Manifest
import android.content.ActivityNotFoundException
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.viewModels
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.core.content.FileProvider

class MainActivity : ComponentActivity() {
    private val model: AppModel by viewModels()
    private val needed = arrayOf(Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_CONNECT)
    private var asked = false
    private val request = registerForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { begin() }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge(SystemBarStyle.dark(0), SystemBarStyle.dark(0))
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        model.onPermission = {
            // Nach zweimaligem Ablehnen fragt Android nicht mehr: dann in die App-Einstellungen
            if (asked && needed.none { shouldShowRequestPermissionRationale(it) })
                startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName")))
            else { asked = true; request.launch(needed) }
        }
        model.onShare = { file, type ->
            val uri = FileProvider.getUriForFile(this, "$packageName.files", file)
            val send = Intent(Intent.ACTION_SEND).setType(type).putExtra(Intent.EXTRA_STREAM, uri)
                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            try { startActivity(Intent.createChooser(send, file.name)) } catch (_: ActivityNotFoundException) {}
        }
        setContent {
            val s by model.state.collectAsState()
            AppTheme { AppScreen(s, model) }
        }
    }

    override fun onStart() {
        super.onStart()
        if (granted() || asked) begin() else { asked = true; request.launch(needed) }
    }

    override fun onStop() {
        super.onStop()
        model.stop()
    }

    override fun onDestroy() {
        model.onPermission = {}
        model.onShare = { _, _ -> }
        super.onDestroy()
    }

    private fun granted() = needed.all { checkSelfPermission(it) == PackageManager.PERMISSION_GRANTED }

    private fun begin() {
        model.permitted(granted())
        if (granted()) model.start()
    }
}
