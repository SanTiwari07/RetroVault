package org.retrovault.console

import android.app.ActivityManager
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.os.BatteryManager
import android.os.Build
import android.os.PowerManager
import android.os.SystemClock
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

object Vault {
    private var catalog: List<JSONObject>? = null
    private var franchiseCatalog: List<JSONObject>? = null
    private val artCache = android.util.LruCache<String, Bitmap>(64)

    val orderedCollections = listOf(
        "Mario Universe",
        "Contra Collection",
        "Childhood 999-in-1",
        "Childhood Classics",
        "Arcade Essentials",
        "Platforming Adventures",
        "Run and Gun",
        "Racing Legends",
        "Tank Battles",
        "Puzzle Classics",
        "Multiplayer Essentials",
        "Hidden Gems",
        "Homebrew Showcase",
        "CHIP-8 Collection"
    )

    fun games(c: Context): List<JSONObject> = (bundled(c) + Storage.imports(c) + desktop(c)).distinctBy { it.getString("sha256") }

    fun bundled(c: Context): List<JSONObject> = catalog ?: JSONArray(c.assets.open("catalog.json").bufferedReader().use { it.readText() }).let { a ->
        (0 until a.length()).map { a.getJSONObject(it) }.also { catalog = it }
    }

    fun franchise(c: Context): List<JSONObject> = franchiseCatalog ?: runCatching {
        val raw = c.assets.open("franchise.json").bufferedReader().use { it.readText() }
        val a = JSONArray(raw)
        (0 until a.length()).map { a.getJSONObject(it) }
    }.getOrDefault(emptyList()).also { franchiseCatalog = it }

    fun collectionsOf(g: JSONObject): List<String> {
        val arr = g.optJSONArray("collections") ?: return emptyList()
        return (0 until arr.length()).mapNotNull { arr.optString(it).takeIf { s -> s.isNotBlank() } }
    }

    private val allowedDesktopCores = setOf("fceumm", "mgba", "jaxe", "snes9x2010", "picodrive", "stella2014", "pcsx_rearmed")

    private fun desktop(c: Context): List<JSONObject> {
        val file = File(c.getExternalFilesDir(null), "desktop/catalog.json")
        if (!file.isFile || file.length() > 8L * 1024 * 1024) return emptyList()
        return runCatching {
            val a = JSONArray(file.readText())
            (0 until a.length()).map { a.getJSONObject(it) }.filter {
                it.optBoolean("desktop") && it.optString("core") in allowedDesktopCores && it.optString("sha256").matches(Regex("[a-f0-9]{64}"))
            }
        }.getOrDefault(emptyList())
    }

    fun artwork(c: Context, id: String): File {
        val webp = File(c.filesDir, "art/$id.webp")
        return if (webp.isFile) webp else File(c.filesDir, "art/$id.png")
    }

    fun displayArt(c: Context, id: String): File {
        val extDir = c.getExternalFilesDir(null)
        for (ext in arrayOf("webp", "png")) {
            val upstream = File(extDir, "artwork/$id.$ext")
            if (upstream.isFile) return upstream
        }
        return artwork(c, id)
    }

    fun hasArt(c: Context, id: String): Boolean {
        if (displayArt(c, id).isFile) return true
        return arrayOf("webp", "png").any { ext ->
            runCatching { c.assets.open("art/$id.$ext").use { true } }.getOrDefault(false)
        }
    }

    private fun decodeBounded(bytes: ByteArray, maxDim: Int = 480): Bitmap? {
        val opts = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeByteArray(bytes, 0, bytes.size, opts)
        var sample = 1
        while (opts.outWidth / sample > maxDim || opts.outHeight / sample > maxDim) sample *= 2
        val realOpts = BitmapFactory.Options().apply { inSampleSize = sample; inPreferredConfig = Bitmap.Config.RGB_565 }
        return BitmapFactory.decodeByteArray(bytes, 0, bytes.size, realOpts)
    }

    fun loadArtBitmap(c: Context, id: String): Bitmap? {
        artCache.get(id)?.let { if (!it.isRecycled) return it }
        val disk = displayArt(c, id)
        val bmp = if (disk.isFile) {
            runCatching { decodeBounded(disk.readBytes()) }.getOrNull()
        } else {
            arrayOf("webp", "png").firstNotNullOfOrNull { ext ->
                runCatching { c.assets.open("art/$id.$ext").use { decodeBounded(it.readBytes()) } }.getOrNull()
            }
        }
        if (bmp != null) artCache.put(id, bmp)
        return bmp
    }

    private var lastHeadroom = 0L
    private var headroom = Float.NaN

    @Synchronized
    fun headroom(pm: PowerManager): Float {
        val now = SystemClock.elapsedRealtime()
        if (Build.VERSION.SDK_INT >= 30 && now - lastHeadroom >= 15000) {
            headroom = runCatching { pm.getThermalHeadroom(0) }.getOrDefault(Float.NaN)
            lastHeadroom = now
        }
        return headroom
    }

    fun systemGrade(c: Context, platform: String): String {
        val calFile = File(c.filesDir, "compatibility_profiles.json")
        if (calFile.isFile) {
            runCatching {
                val cal = JSONObject(calFile.readText())
                val g = cal.optString("grade")
                if (g.isNotBlank()) return g
            }
        }
        val mem = ActivityManager.MemoryInfo()
        (c.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager).getMemoryInfo(mem)
        val ramMiB = mem.totalMem / 1048576
        val hasArm64 = Build.SUPPORTED_ABIS.any { it.contains("64") }
        return when (platform) {
            "CHIP-8", "Atari2600", "GameBoy", "GameBoyColor", "NES", "SegaMasterSystem" -> "Excellent"
            "SNES", "SegaGenesis", "GameBoyAdvance" -> if (ramMiB >= 1500 && hasArm64) "Excellent" else if (ramMiB >= 1024) "Playable" else "Experimental"
            "PlayStation1" -> if (ramMiB >= 2048 && hasArm64) "Playable" else "Experimental"
            else -> if (ramMiB >= 2048) "Playable" else "Experimental"
        }
    }

    fun profile(c: Context): JSONObject {
        val pm = c.getSystemService(Context.POWER_SERVICE) as PowerManager
        val battery = c.registerReceiver(null, IntentFilter(Intent.ACTION_BATTERY_CHANGED))
        val mem = ActivityManager.MemoryInfo()
        (c.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager).getMemoryInfo(mem)
        val displays = (c.getSystemService(Context.DISPLAY_SERVICE) as android.hardware.display.DisplayManager).displays
        val features = c.packageManager.systemAvailableFeatures
        val gpu = (c.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager).deviceConfigurationInfo.glEsVersion
        val calFile = File(c.filesDir, "compatibility_profiles.json")
        val calGrade = if (calFile.isFile) runCatching { JSONObject(calFile.readText()).optString("grade", "") }.getOrDefault("") else ""
        return JSONObject()
            .put("model", Build.MODEL)
            .put("board", Build.BOARD)
            .put("gles", gpu)
            .put("vulkanVersion", if (Build.VERSION.SDK_INT >= 24) features.firstOrNull { it.name == "android.hardware.vulkan.version" }?.version ?: 0 else 0)
            .put("displays", displays.size)
            .put("displayMode", if (displays.size > 1) "Secondary display connected" else "Built-in display / USB mirror")
            .put("availableRamMiB", mem.availMem / 1048576)
            .put("compatibility", calGrade.ifBlank { "Heuristic (run 60s calibration)" })
            .put("sessionHours", c.getSharedPreferences("shelf", 0).getLong("hoursMs", 0) / 3600000.0)
            .put("soc", if (Build.VERSION.SDK_INT >= 31) Build.SOC_MODEL else Build.HARDWARE)
            .put("api", Build.VERSION.SDK_INT)
            .put("abi", Build.SUPPORTED_ABIS.joinToString())
            .put("ramMiB", mem.totalMem / 1048576)
            .put("freeMiB", c.filesDir.usableSpace / 1048576)
            .put("usbHost", c.packageManager.hasSystemFeature("android.hardware.usb.host"))
            .put("temperatureC", (battery?.getIntExtra(BatteryManager.EXTRA_TEMPERATURE, -1) ?: -1) / 10.0)
            .put("thermalStatus", if (Build.VERSION.SDK_INT >= 29) pm.currentThermalStatus else -1)
    }
}
