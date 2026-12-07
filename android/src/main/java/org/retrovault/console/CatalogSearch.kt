package org.retrovault.console

import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import org.json.JSONObject

data class SearchHit(
    val game: JSONObject?,
    val title: String,
    val platform: String,
    val genre: String,
    val description: String,
    val installed: Boolean,
    val hint: String = ""
)

/**
 * Offline SQLite FTS4 search over installed legal games plus a clearly separated
 * historical memory reference guide (never links to unauthorized downloads).
 */
class CatalogSearch(private val appContext: Context) : SQLiteOpenHelper(appContext, "retrovault_catalog.db", null, 2) {

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL("CREATE VIRTUAL TABLE IF NOT EXISTS games_fts USING fts4(sha256, name, platform, genre, developer, collections, franchise, description)")
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
        db.execSQL("DROP TABLE IF EXISTS games_fts")
        onCreate(db)
    }

    @Synchronized
    fun index(games: List<JSONObject>) {
        val db = writableDatabase
        db.beginTransaction()
        try {
            db.delete("games_fts", null, null)
            val stmt = db.compileStatement("INSERT INTO games_fts(sha256, name, platform, genre, developer, collections, franchise, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?)")
            for (g in games) {
                val cols = Vault.collectionsOf(g).joinToString(" ")
                val playersText = if (g.optInt("players", 1) > 1) "multiplayer ${g.optInt("players")} player" else ""
                stmt.bindString(1, g.optString("sha256"))
                stmt.bindString(2, g.optString("name"))
                stmt.bindString(3, g.optString("platform"))
                stmt.bindString(4, g.optString("genre"))
                stmt.bindString(5, g.optString("developer"))
                stmt.bindString(6, cols)
                stmt.bindString(7, g.optString("franchise"))
                stmt.bindString(8, (g.optString("description") + " " + playersText).trim())
                stmt.executeInsert()
                stmt.clearBindings()
            }
            db.setTransactionSuccessful()
        } finally {
            db.endTransaction()
        }
    }

    fun search(query: String, games: List<JSONObject>): List<SearchHit> {
        val q = query.trim()
        if (q.isEmpty()) {
            return games.map {
                SearchHit(it, it.optString("name"), it.optString("platform"), it.optString("genre"), it.optString("description"), true)
            }
        }
        val byId = games.associateBy { it.optString("sha256") }
        val tokens = q.lowercase().split(Regex("[^a-z0-9]+")).filter { it.length >= 2 }
        val matchedIds = LinkedHashSet<String>()

        if (tokens.isNotEmpty()) {
            val ftsExpr = tokens.joinToString(" OR ") { "$it*" }
            runCatching {
                readableDatabase.rawQuery("SELECT sha256 FROM games_fts WHERE games_fts MATCH ?", arrayOf(ftsExpr)).use { cur ->
                    while (cur.moveToNext()) matchedIds.add(cur.getString(0))
                }
            }
        }

        // Fallback/boost substring match for single chars, collections, or partial words
        val qLow = q.lowercase()
        for (g in games) {
            val id = g.optString("sha256")
            if (id in matchedIds) continue
            val hay = (listOf("name", "platform", "genre", "developer", "franchise", "description").map { g.optString(it) } + Vault.collectionsOf(g)).joinToString(" ").lowercase()
            if (hay.contains(qLow) || (tokens.isNotEmpty() && tokens.any { hay.contains(it) })) {
                matchedIds.add(id)
            }
        }

        val hits = matchedIds.mapNotNull { byId[it] }.map {
            SearchHit(it, it.optString("name"), it.optString("platform"), it.optString("genre"), it.optString("description"), true)
        }.toMutableList()

        // Append separated franchise / 999-in-1 reference entries (awaiting legal import vs unsupported platform)
        val installedTitles = games.map { it.optString("name").lowercase() }.toSet()
        for (ref in Vault.franchise(appContext)) {
            val title = ref.optString("name")
            if (title.lowercase() in installedTitles) continue
            val hay = (listOf("name", "franchise", "platform", "genre", "description").map { ref.optString(it) } + Vault.collectionsOf(ref)).joinToString(" ").lowercase()
            val matches = hay.contains(qLow) || (tokens.isNotEmpty() && tokens.all { hay.contains(it) })
            if (matches) {
                val supported = ref.optBoolean("supported", false)
                val plat = ref.optString("platform")
                val hint = if (supported) {
                    "Awaiting Legal Import ($plat) — import your own legal cartridge via Settings > Import a game folder."
                } else {
                    "Unsupported Platform ($plat) — reference catalog only; emulator core excluded."
                }
                hits.add(SearchHit(null, title, plat, ref.optString("genre"), ref.optString("description"), false, hint))
            }
        }

        // Append discovery-only historical clues cleanly separated when query resembles memory keywords
        if (tokens.isNotEmpty()) {
            for (ref in historicalMemories) {
                val score = tokens.count { ref.searchText.contains(it) }
                val alreadyListed = hits.any { it.title.equals(ref.title, ignoreCase = true) }
                if (score >= 2 && !alreadyListed) {
                    hits.add(
                        SearchHit(
                            game = null,
                            title = ref.title,
                            platform = ref.platform,
                            genre = ref.genre,
                            description = ref.summary,
                            installed = false,
                            hint = "Historical reference only. Import your own legally obtained ROM via Settings > Import a game folder."
                        )
                    )
                }
            }
        }
        return hits
    }

    private data class MemoryRef(val title: String, val platform: String, val genre: String, val summary: String, val searchText: String)

    private val historicalMemories = listOf(
        MemoryRef("Battle City (Tank 1990)", "NES", "Tank / Action", "Classic top-down tank battle where two players defend an eagle base from enemy tanks.", "tank eagle base defend brick walls 1990 battle city nes"),
        MemoryRef("Circus Charlie", "NES", "Arcade", "Circus performer riding a lion and jumping through burning fire rings and tightropes.", "clown circus lion fire rings hoops jump charlie nes"),
        MemoryRef("Road Fighter", "NES", "Racing", "Top-down arcade highway racing avoiding traffic cars and collecting fuel.", "red car racing avoid traffic highway fuel road fighter nes"),
        MemoryRef("Contra", "NES", "Action / Shooter", "Side-scrolling run-and-gun soldier action co-op shooting alien forces.", "man runs shoots soldiers side scrolling gun alien contra nes"),
        MemoryRef("Bomberman", "NES / SNES", "Maze / Multiplayer", "Drop timed bombs in grid mazes to trap enemies and clear blocks.", "bomb maze grid blow up blocks multiplayer bomberman"),
        MemoryRef("Adventure Island", "NES", "Platformer", "Jungle runner throwing axes and riding skateboards while collecting fruit.", "jungle skateboard axe fruit island platformer adventure nes"),
        MemoryRef("Duck Hunt", "NES", "Lightgun", "Target shooting game tracking flying ducks across marshland.", "duck shoot gun dog lightgun zapper nes"),
        MemoryRef("Super Mario Bros.", "NES", "Platformer", "Side-scrolling kingdom platformer jumping over pipes and collecting coins.", "plumber jump mushroom coins pipes mario platformer nes"),
        MemoryRef("Pac-Man", "Arcade / NES", "Maze", "Eat dots inside a neon maze while dodging four pursuing ghosts.", "maze dots ghosts yellow eat arcade pacman"),
        MemoryRef("Tetris", "GameBoy / NES", "Puzzle", "Rotate falling four-block tetrominoes to clear horizontal lines.", "blocks falling puzzle lines tetromino tetris")
    )
}
