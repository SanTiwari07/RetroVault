package org.retrovault.console

import android.content.Context
import android.net.Uri
import android.provider.DocumentsContract
import android.util.AtomicFile
import org.json.JSONArray
import org.json.JSONObject
import java.io.*
import java.security.MessageDigest
import java.util.Locale

object Storage {
    private const val LIMIT = 32L * 1024 * 1024
    private const val BUDGET = 160L * 1024 * 1024
    private val formats = mapOf(
        "nes" to ("NES" to "fceumm"),
        "sfc" to ("SNES" to "snes9x2010"),
        "smc" to ("SNES" to "snes9x2010"),
        "md" to ("SegaGenesis" to "picodrive"),
        "gen" to ("SegaGenesis" to "picodrive"),
        "bin" to ("SegaGenesis" to "picodrive"),
        "sms" to ("SegaMasterSystem" to "picodrive"),
        "a26" to ("Atari2600" to "stella2014"),
        "gb" to ("GameBoy" to "mgba"),
        "gbc" to ("GameBoyColor" to "mgba"),
        "gba" to ("GameBoyAdvance" to "mgba"),
        "ch8" to ("CHIP-8" to "jaxe")
    )

    private fun sha(bytes: ByteArray) = bytes.joinToString("") { "%02x".format(it.toInt() and 255) }

    private fun copy(input: InputStream, out: OutputStream): Pair<String, Long> {
        val md = MessageDigest.getInstance("SHA-256")
        var total = 0L
        input.use { src ->
            val buf = ByteArray(32768)
            while (true) {
                val n = src.read(buf)
                if (n < 0) break
                total += n
                require(total <= LIMIT) { "Cartridge exceeds 32 MiB" }
                md.update(buf, 0, n)
                out.write(buf, 0, n)
            }
        }
        return sha(md.digest()) to total
    }

    fun imports(c: Context): List<JSONObject> {
        val f = AtomicFile(File(c.filesDir, "imports.json"))
        val arr = try {
            JSONArray(f.openRead().bufferedReader().use { it.readText() })
        } catch (e: FileNotFoundException) {
            return emptyList()
        }
        return (0 until arr.length()).map { arr.getJSONObject(it) }
    }

    /** Tree grant is acquired from the system picker. Only matching game files are read. */
    @Synchronized
    fun scan(c: Context, tree: Uri): Int {
        val resolver = c.contentResolver
        val games = imports(c).associateBy { it.getString("sha256") }.toMutableMap()
        val existing = Vault.bundled(c).map { it.getString("sha256") }.toSet()
        val before = games.size
        val queue = java.util.ArrayDeque<String>()
        val seen = mutableSetOf<String>()
        queue.add(DocumentsContract.getTreeDocumentId(tree))
        while (queue.isNotEmpty()) {
            val dir = queue.removeFirst()
            if (!seen.add(dir)) continue
            val children = DocumentsContract.buildChildDocumentsUriUsingTree(tree, dir)
            resolver.query(children, arrayOf("document_id", "_display_name", "mime_type", "_size"), null, null, null)?.use { cur ->
                while (cur.moveToNext()) {
                    val doc = cur.getString(0)
                    if (cur.getString(2) == DocumentsContract.Document.MIME_TYPE_DIR) {
                        queue.add(doc)
                        continue
                    }
                    val name = cur.getString(1) ?: continue
                    val ext = name.substringAfterLast('.', "").lowercase(Locale.ROOT)
                    var fmt = formats[ext] ?: continue
                    if (cur.getLong(3) > LIMIT) continue
                    val uri = DocumentsContract.buildDocumentUriUsingTree(tree, doc)
                    val tmp = File.createTempFile("rv-import-", null, c.cacheDir)
                    try {
                        val src = resolver.openInputStream(uri) ?: continue
                        val (id, size) = tmp.outputStream().use { copy(src, it) }
                        if (id in existing || size == 0L) continue
                        val header = ByteArray(512)
                        val count = tmp.inputStream().use { it.read(header) }
                        if (ext == "bin") {
                            val hasSega = count >= 0x110 && String(header, 0x100, 4, Charsets.US_ASCII) == "SEGA"
                            if (!hasSega && size in listOf(2048L, 4096L, 8192L, 16384L, 32768L, 65536L)) {
                                fmt = "Atari2600" to "stella2014"
                            }
                        }
                        val valid = when (ext) {
                            "nes" -> count >= 16 && header.take(4) == listOf<Byte>(78, 69, 83, 26)
                            "gb", "gbc" -> size >= 0x150 && RandomAccessFile(tmp, "r").use { it.seek(0x104); it.readInt() == 0xceed6666.toInt() }
                            "gba" -> count >= 192 && header[178] == 0x96.toByte()
                            "sfc", "smc" -> size >= 32768
                            "md", "gen", "bin" -> size >= 2048
                            "sms" -> size >= 8192
                            "a26" -> size in listOf(2048L, 4096L, 8192L, 16384L, 32768L, 65536L)
                            else -> size in 2..65024
                        }
                        if (valid) {
                            games[id] = JSONObject()
                                .put("sha256", id)
                                .put("path", "$id.$ext")
                                .put("uri", uri.toString())
                                .put("size", size)
                                .put("name", name.substringBeforeLast('.'))
                                .put("platform", fmt.first)
                                .put("core", fmt.second)
                                .put("genre", "Imported")
                                .put("developer", "Local import")
                                .put("license", "User-provided cartridge")
                                .put("description", "User-imported ${fmt.first} ROM from local storage.")
                        }
                    } finally {
                        tmp.delete()
                    }
                }
            }
        }
        val f = AtomicFile(File(c.filesDir, "imports.json"))
        val out = f.startWrite()
        try {
            out.write(JSONArray(games.values.toList()).toString().toByteArray())
            f.finishWrite(out)
        } catch (e: Exception) {
            f.failWrite(out)
            throw e
        }
        return games.size - before
    }

    @Synchronized
    fun stage(c: Context, g: JSONObject): File {
        val id = g.getString("sha256")
        require(id.matches(Regex("[a-f0-9]{64}")))
        val ext = g.getString("path").substringAfterLast('.').lowercase(Locale.ROOT)
        require(ext in formats) { "Unsupported format: $ext" }
        val dir = File(c.cacheDir, "roms").apply { mkdirs() }
        val target = File(dir, "$id.$ext")
        if (target.isFile && target.length() == g.getLong("size") && target.inputStream().use { src ->
                val md = MessageDigest.getInstance("SHA-256")
                val buf = ByteArray(32768)
                while (true) {
                    val n = src.read(buf)
                    if (n < 0) break
                    md.update(buf, 0, n)
                }
                sha(md.digest()) == id
            }
        ) {
            target.setLastModified(System.currentTimeMillis())
            return target
        }
        val src = if (g.has("uri")) c.contentResolver.openInputStream(Uri.parse(g.getString("uri")))
        else if (g.optBoolean("desktop")) File(c.getExternalFilesDir(null), "desktop/$id.$ext").inputStream()
        else c.assets.open("roms/$id")
        requireNotNull(src) { "Game is unavailable. Reconnect its storage and rescan." }
        val tmp = File.createTempFile("stage-", null, dir)
        try {
            val (actual, size) = tmp.outputStream().use { copy(src, it) }
            require(actual == id && size == g.getLong("size")) { "Cartridge changed. Rescan its folder." }
            check(tmp.renameTo(target)) { "Unable to stage cartridge" }
        } finally {
            tmp.delete()
        }
        val files = dir.listFiles().orEmpty()
        var total = files.sumOf { it.length() }
        for (f in files.filter { it != target }.sortedBy { it.lastModified() }) {
            if (total <= BUDGET) break
            val bytes = f.length()
            if (f.delete()) total -= bytes
        }
        return target
    }
}
