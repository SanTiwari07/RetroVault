package org.retrovault.console

import android.content.Context
import org.json.JSONObject
import java.io.File

data class DiagnosticReport(
    val totalGames: Int,
    val platforms: Map<String, Int>,
    val missingCores: List<String>,
    val artworkCovered: Int,
    val stagedCount: Int,
    val stagedBytes: Long,
    val biosCount: Int,
    val hasWifiOrHotspot: Boolean,
    val displaySummary: String,
    val thermalSummary: String,
    val lines: List<String>
)

object GameDoctor {
    fun run(c: Context): DiagnosticReport {
        val games = Vault.games(c)
        val platforms = games.groupingBy { it.optString("platform", "Unknown") }.eachCount().toSortedMap()
        val nativeDir = File(c.applicationInfo.nativeLibraryDir)
        val missingCores = games.map { it.optString("core") }.distinct().filter { core ->
            core.isBlank() || !File(nativeDir, "lib$core.so").isFile
        }.sorted()

        var artworkCovered = 0
        for (g in games) {
            val id = g.optString("sha256")
            if (Vault.hasArt(c, id)) artworkCovered++
        }

        val cacheDir = File(c.cacheDir, "roms")
        val stagedFiles = cacheDir.listFiles().orEmpty().filter { it.isFile }
        val stagedBytes = stagedFiles.sumOf { it.length() }

        val biosDir = File(c.getExternalFilesDir(null), "bios").apply { mkdirs() }
        val biosCount = biosDir.listFiles().orEmpty().count { it.isFile }

        val profile = Vault.profile(c)
        val wifiReady = PhonePad.hasPrivateInterface()
        val displaySummary = profile.optString("displayMode", "Built-in display / USB mirror")
        val temp = profile.optDouble("temperatureC", -1.0)
        val thermalStatus = profile.optInt("thermalStatus", -1)
        val thermalSummary = "Battery ${if (temp > 0) String.format("%.1f C", temp) else "n/a"} | Thermal status $thermalStatus"

        val lines = mutableListOf(
            "Library: ${games.size} verified playable games across ${platforms.size} consoles",
            "Emulator cores: ${if (missingCores.isEmpty()) "All required Libretro cores present" else "Missing: ${missingCores.joinToString()}"}",
            "Artwork coverage: $artworkCovered / ${games.size} (${if (games.isNotEmpty()) artworkCovered * 100 / games.size else 0}%)",
            "SAF staging cache: ${stagedFiles.size} staged ROMs (${stagedBytes / 1024} KiB)",
            "Optional BIOS folder (${biosDir.name}): $biosCount files",
            "PhonePad network: ${if (wifiReady) "Local Wi-Fi / hotspot interface ready" else "No local Wi-Fi or hotspot IP detected"}",
            "Display bridge: $displaySummary (${profile.optInt("displays", 1)} display(s))",
            "ThermalGuard: $thermalSummary",
            "Session reuse timer: ${String.format("%.2f", profile.optDouble("sessionHours", 0.0))} hours logged on ${profile.optString("model")}"
        )

        return DiagnosticReport(
            totalGames = games.size,
            platforms = platforms,
            missingCores = missingCores,
            artworkCovered = artworkCovered,
            stagedCount = stagedFiles.size,
            stagedBytes = stagedBytes,
            biosCount = biosCount,
            hasWifiOrHotspot = wifiReady,
            displaySummary = displaySummary,
            thermalSummary = thermalSummary,
            lines = lines
        )
    }

    fun profileWithCalibration(c: Context): JSONObject {
        val base = Vault.profile(c)
        val calFile = File(c.filesDir, "compatibility_profiles.json")
        if (calFile.isFile) {
            runCatching {
                val cal = JSONObject(calFile.readText())
                base.put("compatibility", cal.optString("grade", "Calibrated"))
                base.put("observedFPS", cal.optDouble("observedFPS", 0.0))
                base.put("p99Ms", cal.optDouble("p99Ms", 0.0))
            }
        }
        return base
    }
}
