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
    val marioCount: Int,
    val contraCount: Int,
    val childhoodCount: Int,
    val awaitingImportCount: Int,
    val unsupportedCount: Int,
    val lines: List<String>
)

object GameDoctor {
    fun run(c: Context): DiagnosticReport {
        val games = Vault.games(c)
        val franchise = Vault.franchise(c)
        val installedIds = games.mapNotNull { it.optString("franchiseId").takeIf { id -> id.isNotBlank() } }.toSet()
        val installedNames = games.map { it.optString("name").lowercase() }.toSet()

        val awaiting = franchise.filter {
            it.optBoolean("supported", false) &&
                it.optString("id") !in installedIds &&
                it.optString("name").lowercase() !in installedNames
        }
        val unsupported = franchise.filter { !it.optBoolean("supported", false) }

        val marioCount = games.count { "Mario Universe" in Vault.collectionsOf(it) } +
            awaiting.count { it.optString("franchise") == "Mario Universe" } +
            unsupported.count { it.optString("franchise") == "Mario Universe" }
        val contraCount = games.count { "Contra Collection" in Vault.collectionsOf(it) } +
            awaiting.count { it.optString("franchise") == "Contra Collection" }
        val childhoodCount = games.count { "Childhood 999-in-1" in Vault.collectionsOf(it) || "Childhood Classics" in Vault.collectionsOf(it) } +
            awaiting.count { "Childhood 999-in-1" in Vault.collectionsOf(it) }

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
            "Installed playable library: ${games.size} verified open-licensed/imported games across ${platforms.size} consoles",
            "Catalog reference guide: ${awaiting.size} supported awaiting legal user import | ${unsupported.size} unsupported platform entries (metadata only)",
            "Curated hubs: Mario Universe ($marioCount) | Contra Collection ($contraCount) | Childhood Classics & 999-in-1 ($childhoodCount)",
            "Emulator cores: ${if (missingCores.isEmpty()) "All required Libretro cores present (${games.map { it.optString("core") }.distinct().size} cores)" else "Missing: ${missingCores.joinToString()}"}",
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
            marioCount = marioCount,
            contraCount = contraCount,
            childhoodCount = childhoodCount,
            awaitingImportCount = awaiting.size,
            unsupportedCount = unsupported.size,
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
