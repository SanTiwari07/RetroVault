package org.retrovault.console

import android.app.AlertDialog
import android.graphics.Bitmap
import android.os.*
import android.util.AtomicFile
import android.view.*
import android.widget.*
import androidx.activity.ComponentActivity
import androidx.lifecycle.lifecycleScope
import com.swordfish.libretrodroid.*
import kotlinx.coroutines.launch
import java.io.File
import kotlin.math.abs

class GameActivity : ComponentActivity() {
    lateinit var core: GLRetroView
    lateinit var id: String
    private lateinit var warning: TextView
    private lateinit var hud: LinearLayout
    private val auditing by lazy { intent.getBooleanExtra("audit", false) }
    private var ready = false
    private var frames = 0
    private val timer = Handler(Looper.getMainLooper())
    private var capturePending = false
    private var sessionStarted = 0L
    private var crt = false
    private val calibrate by lazy { intent.getBooleanExtra("calibrate", false) }
    private val times = ArrayList<Long>()
    private var previous = 0L
    private var gameTitle = ""

    private val poll = object : Runnable {
        override fun run() {
            val p = Vault.profile(this@GameActivity)
            val headroom = if (!auditing) Vault.headroom(getSystemService(POWER_SERVICE) as PowerManager) else Float.NaN
            val temp = p.optDouble("temperatureC", -1.0)
            val tStatus = p.optInt("thermalStatus", 0)
            val warm = (!headroom.isNaN() && headroom >= 1f) || temp >= 42.0 || tStatus >= 3
            if (warm && crt && ready) {
                core.shader = ShaderConfig.Default
                crt = false
            }
            warning.text = if (warm) "ThermalGuard: Phone is warm (${String.format("%.1f C", temp)}). Pause and let it cool." else ""
            warning.visibility = if (warm) View.VISIBLE else View.GONE
            timer.postDelayed(this, 15000)
        }
    }

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        id = intent.getStringExtra("id") ?: ""
        val g = Vault.games(this).find { it.getString("sha256") == id } ?: run { finish(); return }
        gameTitle = g.optString("name", "RetroVault")
        @Suppress("DEPRECATION")
        window.decorView.systemUiVisibility = 5894

        val staged = try {
            Storage.stage(this, g)
        } catch (e: Exception) {
            Toast.makeText(this, e.message, Toast.LENGTH_LONG).show()
            finish()
            return
        }

        val data = GLRetroViewData(this).apply {
            crt = getSharedPreferences("shelf", 0).getBoolean("crt", false) && !auditing
            shader = if (crt) ShaderConfig.CRT else ShaderConfig.Default
            preferLowLatencyAudio = false
            coreFilePath = File(applicationInfo.nativeLibraryDir, "lib" + g.getString("core") + ".so").absolutePath
            gameFilePath = staged.absolutePath
            val dir = File(filesDir, "saves/$id").apply { mkdirs() }
            savesDirectory = dir.absolutePath
            val battery = File(dir, "battery.sav")
            if (!auditing && battery.isFile) saveRAMState = battery.readBytes()
            if (g.optString("core") == "jaxe") {
                val o = g.optJSONObject("options")
                val freq = (o?.optInt("tickrate", 12) ?: 12) * 60
                val supported = listOf(300, 400, 500, 600, 750, 800, 1000, 1500, 2000, 3000, 5000, 10000, 25000, 50000, 100000)
                fun flag(key: String) = if (o?.optBoolean(key) == true) "enabled" else "disabled"
                variables = arrayOf(
                    Variable("jaxe_cpu_requency", supported.minBy { abs(it - freq) }.toString()),
                    Variable("jaxe_quirk_1_8xy6_8xye", flag("shiftQuirks")),
                    Variable("jaxe_quirk_2_fx55_fx65", flag("loadStoreQuirks")),
                    Variable("jaxe_quirk_3_bnnn", flag("jumpQuirks")),
                    Variable("jaxe_theme", "Octo")
                )
            }
        }

        core = GLRetroView(this, data)
        lifecycle.addObserver(core)

        val root = FrameLayout(this).apply { setBackgroundColor(0xFF0E0D0C.toInt()) }
        root.addView(core, FrameLayout.LayoutParams(-1, -1, Gravity.CENTER))

        warning = TextView(this).apply {
            setBackgroundColor(0xFFD95D24.toInt())
            setTextColor(0xFFFFFFFF.toInt())
            textSize = 13f
            setPadding(24, 8, 24, 8)
            visibility = View.GONE
        }
        root.addView(warning, FrameLayout.LayoutParams(-2, -2, Gravity.TOP or Gravity.CENTER_HORIZONTAL))

        hud = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setBackgroundColor(0xCC1A1918.toInt())
            setPadding(24, 12, 24, 12)
            visibility = View.GONE
        }
        fun hudBtn(label: String, action: () -> Unit) = Button(this).apply {
            text = label
            isAllCaps = false
            setTextColor(0xFFF3EEE5.toInt())
            setBackgroundColor(0xFF35312D.toInt())
            setOnClickListener { action() }
        }
        hud.addView(TextView(this).apply {
            text = "$gameTitle  (${g.optString("platform")})"
            setTextColor(0xFFF3EEE5.toInt())
            textSize = 14f
            setPadding(0, 0, 24, 0)
        })
        hud.addView(hudBtn("Save (F5)") {
            if (ready) {
                persist("state-v1", core.serializeState())
                Toast.makeText(this, "State saved", Toast.LENGTH_SHORT).show()
            }
        })
        hud.addView(hudBtn("Load (F8)") {
            if (ready) {
                val sf = File(filesDir, "saves/$id/state-v1")
                if (sf.exists()) {
                    core.unserializeState(sf.readBytes())
                    Toast.makeText(this, "State restored", Toast.LENGTH_SHORT).show()
                } else Toast.makeText(this, "No saved state yet", Toast.LENGTH_SHORT).show()
            }
        })
        hud.addView(hudBtn("Exit (Esc)") { finish() })
        root.addView(hud, FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM))

        core.setOnClickListener {
            if (!auditing) hud.visibility = if (hud.visibility == View.VISIBLE) View.GONE else View.VISIBLE
        }

        setContentView(root)

        lifecycleScope.launch {
            core.getGLRetroErrors().collect {
                Toast.makeText(this@GameActivity, "Emulator error $it", Toast.LENGTH_LONG).show()
                finish()
            }
        }
        lifecycleScope.launch {
            core.getGLRetroEvents().collect {
                if (it == GLRetroView.GLRetroEvents.FrameRendered) {
                    ready = true
                    frames++
                    val now = System.nanoTime()
                    if (previous != 0L && times.size < 3600) times.add(now - previous)
                    previous = now
                    if (calibrate && times.size == 3599) recordCalibration()
                    if (auditing && frames == 170) {
                        core.sendKeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_DPAD_UP, 0)
                        core.sendKeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_BUTTON_START, 0)
                        timer.postDelayed({
                            if (::core.isInitialized) {
                                core.sendKeyEvent(KeyEvent.ACTION_UP, KeyEvent.KEYCODE_DPAD_UP, 0)
                                core.sendKeyEvent(KeyEvent.ACTION_UP, KeyEvent.KEYCODE_BUTTON_START, 0)
                            }
                        }, 120)
                    }
                    if (frames in listOf(220, 265, 480) && !Vault.artwork(this@GameActivity, id).exists()) capture()
                }
            }
        }
        timer.post(poll)
        if (auditing) timer.postDelayed({ endAudit() }, 5000)
        if (!auditing && intent.getBooleanExtra("resume", false)) {
            timer.postDelayed({
                if (ready) File(filesDir, "saves/$id/state-v1").takeIf { it.exists() }?.let { core.unserializeState(it.readBytes()) }
            }, 900)
        }
    }

    override fun onStart() {
        super.onStart()
        if (::core.isInitialized && auditing) {
            core.audioEnabled = false
        }
    }

    private fun recordCalibration() {
        if (times.size < 2) return
        val sorted = times.sorted()
        val json = Vault.profile(this)
        val fps = 1e9 / times.average()
        json.put("sha256", id).put("samples", times.size).put("observedFPS", fps)
        json.put("p50Ms", sorted[sorted.size / 2] / 1e6)
        json.put("p95Ms", sorted[(sorted.size * .95).toInt()] / 1e6)
        json.put("p99Ms", sorted[(sorted.size * .99).toInt()] / 1e6)
        json.put("grade", when {
            fps >= 59.5 && json.getDouble("p99Ms") <= 18.5 -> "Excellent"
            fps >= 50 -> "Playable"
            else -> "Experimental"
        })
        File(filesDir, "compatibility_profiles.json").writeText(json.toString(2))
        Toast.makeText(this, "Calibration saved: " + json.getString("grade"), Toast.LENGTH_LONG).show()
    }

    private fun endAudit() {
        val sorted = times.sorted()
        fun percentile(q: Double) = if (sorted.isEmpty()) 0.0 else sorted[((sorted.size - 1) * q).toInt()] / 1e6
        val result = org.json.JSONObject()
            .put("id", id)
            .put("frames", frames)
            .put("p50Ms", percentile(.5))
            .put("p95Ms", percentile(.95))
            .put("p99Ms", percentile(.99))
            .put("captured", Vault.artwork(this, id).isFile)
        val dir = File(filesDir, "audit").apply { mkdirs() }
        File(dir, "$id.json").writeText(result.toString())
        finish()
    }

    private fun capture() {
        if (Build.VERSION.SDK_INT < 24 || capturePending || core.width < 2 || core.height < 2) return
        capturePending = true
        val w = 320
        val h = (w.toLong() * core.height / core.width).toInt().coerceIn(1, 640)
        val img = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
        PixelCopy.request(core, img, { result ->
            capturePending = false
            if (result == PixelCopy.SUCCESS) {
                val pixels = IntArray(w * h)
                img.getPixels(pixels, 0, w, 0, 0, w, h)
                fun isBlackRow(y: Int) = (0 until w).all { pixels[y * w + it] == -0x1000000 }
                fun isBlackCol(x: Int) = (0 until h).all { pixels[it * w + x] == -0x1000000 }
                val x0 = (0 until w).firstOrNull { !isBlackCol(it) } ?: 0
                val x1 = ((w - 1) downTo x0).firstOrNull { !isBlackCol(it) } ?: (w - 1)
                val y0 = (0 until h).firstOrNull { !isBlackRow(it) } ?: 0
                val y1 = ((h - 1) downTo y0).firstOrNull { !isBlackRow(it) } ?: (h - 1)
                val inner = ArrayList<Int>((x1 - x0 + 1) * (y1 - y0 + 1))
                for (y in y0..y1) {
                    for (x in x0..x1) inner.add(pixels[y * w + x])
                }
                val counts = inner.groupingBy { it }.eachCount()
                if (inner.size >= 64 && counts.size > 1 && (counts.values.maxOrNull() ?: inner.size) < inner.size * 0.9995) {
                    val file = Vault.artwork(this, id)
                    file.parentFile?.mkdirs()
                    file.outputStream().use { img.compress(Bitmap.CompressFormat.PNG, 100, it) }
                }
            }
            img.recycle()
        }, timer)
    }

    private fun persist(name: String, bytes: ByteArray) {
        if (bytes.isEmpty()) return
        val f = AtomicFile(File(filesDir, "saves/$id/$name"))
        val stream = f.startWrite()
        try {
            stream.write(bytes)
            f.finishWrite(stream)
        } catch (e: Exception) {
            f.failWrite(stream)
            throw e
        }
    }

    override fun onResume() {
        super.onResume()
        if (!auditing) sessionStarted = SystemClock.elapsedRealtime()
        PhonePad.input = { port, key, action -> if (ready) core.sendKeyEvent(action, key, port) }
    }

    override fun onPause() {
        PhonePad.release()
        PhonePad.input = null
        if (sessionStarted != 0L && ready) {
            val p = getSharedPreferences("shelf", 0)
            p.edit().putLong("hoursMs", p.getLong("hoursMs", 0) + SystemClock.elapsedRealtime() - sessionStarted).apply()
        }
        sessionStarted = 0
        if (ready && !auditing) runCatching { persist("battery.sav", core.serializeSRAM()) }
        previous = 0
        super.onPause()
    }

    override fun onDestroy() {
        timer.removeCallbacksAndMessages(null)
        super.onDestroy()
    }

    override fun dispatchKeyEvent(e: KeyEvent): Boolean {
        if (!::core.isInitialized) return super.dispatchKeyEvent(e)
        if (e.keyCode in listOf(KeyEvent.KEYCODE_ESCAPE, KeyEvent.KEYCODE_F5, KeyEvent.KEYCODE_F8, KeyEvent.KEYCODE_F11)) {
            if (e.action == KeyEvent.ACTION_UP && ready) when (e.keyCode) {
                KeyEvent.KEYCODE_ESCAPE -> finish()
                KeyEvent.KEYCODE_F5 -> {
                    persist("state-v1", core.serializeState())
                    Toast.makeText(this, "State saved", Toast.LENGTH_SHORT).show()
                }
                KeyEvent.KEYCODE_F8 -> {
                    val sf = File(filesDir, "saves/$id/state-v1")
                    if (sf.exists()) {
                        core.unserializeState(sf.readBytes())
                        Toast.makeText(this, "State restored", Toast.LENGTH_SHORT).show()
                    }
                }
                KeyEvent.KEYCODE_F11 -> {
                    @Suppress("DEPRECATION")
                    window.decorView.systemUiVisibility = 5894
                    hud.visibility = if (hud.visibility == View.VISIBLE) View.GONE else View.VISIBLE
                }
            }
            return true
        }
        val wasd = getSharedPreferences("shelf", 0).getBoolean("wasd", false)
        val k = if (wasd && e.keyCode in listOf(51, 29, 47, 32)) {
            mapOf(51 to 19, 29 to 21, 47 to 20, 32 to 22).getValue(e.keyCode)
        } else when (e.keyCode) {
            54 -> 96 // Z -> A
            52 -> 97 // X -> B
            29 -> 99 // A -> X
            47 -> 100 // S -> Y
            45 -> 102 // Q -> L1
            33 -> 103 // E -> R1
            66 -> 108 // Enter -> Start
            60, 59 -> 109 // Shift -> Select
            else -> e.keyCode
        }
        if (k in 19..22 || k in 96..110) {
            core.sendKeyEvent(e.action, k, 0)
            return true
        }
        return super.dispatchKeyEvent(e)
    }
}
