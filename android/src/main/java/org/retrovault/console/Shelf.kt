package org.retrovault.console

import android.app.*
import android.content.Intent
import android.graphics.*
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.StateListDrawable
import android.os.*
import android.text.Editable
import android.text.TextUtils
import android.text.TextWatcher
import android.view.*
import android.widget.*
import org.json.JSONObject
import java.io.File

class Shelf : Activity() {
    private val prefs by lazy { getSharedPreferences("shelf", 0) }
    private val searchEngine by lazy { CatalogSearch(this) }
    private var all = listOf<JSONObject>()
    private var hits = listOf<SearchHit>()

    private lateinit var contentHost: FrameLayout
    private lateinit var navBar: LinearLayout
    private lateinit var statusLine: TextView

    private var activeTab = "Home"
    private var platformFilter = "All consoles"
    private var genreFilter = "All genres"
    private var collectionFilter = "All collections"
    private var sortMode = "A-Z"
    private var classicsMode = false
    private var searchQuery = ""
    private var auditIndex = -1

    private val bgMain = 0xFF1A1918.toInt()
    private val bgCard = 0xFF262422.toInt()
    private val bgSurface = 0xFF302D2A.toInt()
    private val fgText = 0xFFF3EEE5.toInt()
    private val fgMuted = 0xFFAEA498.toInt()
    private val accent = 0xFFD95D24.toInt()
    private val border = 0xFF3C3732.toInt()

    private fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()

    private fun pillBg(fill: Int, stroke: Int = border, radiusDp: Int = 8) = GradientDrawable().apply {
        setColor(fill)
        cornerRadius = dp(radiusDp).toFloat()
        setStroke(dp(1), stroke)
    }

    private fun cardSelector(): StateListDrawable {
        val focused = GradientDrawable().apply {
            setColor(bgSurface)
            cornerRadius = dp(10).toFloat()
            setStroke(dp(2), accent)
        }
        val normal = GradientDrawable().apply {
            setColor(bgCard)
            cornerRadius = dp(10).toFloat()
            setStroke(dp(1), border)
        }
        return StateListDrawable().apply {
            addState(intArrayOf(android.R.attr.state_focused), focused)
            addState(intArrayOf(android.R.attr.state_selected), focused)
            addState(intArrayOf(), normal)
        }
    }

    private fun txt(s: String, size: Float = 14f, color: Int = fgText, bold: Boolean = false) = TextView(this).apply {
        text = s
        textSize = size
        setTextColor(color)
        if (bold) typeface = Typeface.DEFAULT_BOLD
    }

    private fun btn(label: String, primary: Boolean = false, action: () -> Unit) = Button(this).apply {
        text = label
        isAllCaps = false
        isSingleLine = true
        isFocusable = true
        textSize = 13f
        setTextColor(fgText)
        val fill = if (primary) accent else bgSurface
        val stroke = if (primary) accent else border
        val normalBg = pillBg(fill, stroke, 6)
        val focusedBg = GradientDrawable().apply {
            setColor(fill)
            cornerRadius = dp(6).toFloat()
            setStroke(dp(2), if (primary) fgText else accent)
        }
        background = StateListDrawable().apply {
            addState(intArrayOf(android.R.attr.state_focused), focusedBg)
            addState(intArrayOf(android.R.attr.state_selected), focusedBg)
            addState(intArrayOf(), normalBg)
        }
        setPadding(dp(11), dp(7), dp(11), dp(7))
        minHeight = dp(36)
        minWidth = 0
        setOnClickListener { action() }
    }

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        all = Vault.games(this)
        Thread { searchEngine.index(all) }.start()

        @Suppress("DEPRECATION")
        window.decorView.systemUiVisibility = 5894

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(bgMain)
            setPadding(dp(18), dp(12), dp(18), dp(12))
        }

        // Top Navigation Bar
        val topRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(0, 0, 0, dp(10))
        }
        topRow.addView(ImageView(this).apply {
            setImageResource(R.mipmap.ic_launcher)
            scaleType = ImageView.ScaleType.FIT_CENTER
        }, LinearLayout.LayoutParams(dp(28), dp(28)).apply { rightMargin = dp(8) })
        topRow.addView(txt("RetroVault", 21f, fgText, true).apply { setPadding(0, 0, dp(16), 0) })

        navBar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        topRow.addView(navBar, LinearLayout.LayoutParams(0, -2, 1f))

        statusLine = txt("", 12f, fgMuted)
        topRow.addView(statusLine)
        root.addView(topRow)

        contentHost = FrameLayout(this)
        root.addView(contentHost, LinearLayout.LayoutParams(-1, 0, 1f))

        setContentView(root)
        renderNav()
        renderTab()

        if ((applicationInfo.flags and android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE) != 0) {
            val single = intent.getStringExtra("game")
            if (state == null && intent.getBooleanExtra("audit", false)) {
                auditIndex = intent.getIntExtra("offset", 0)
                auditNext()
            } else if (single != null) {
                all.find { it.getString("sha256") == single }?.let { launch(it) }
            }
        }
    }

    private fun renderNav() {
        navBar.removeAllViews()
        listOf("Home", "Library", "Classics", "PhonePad", "Device", "Settings").forEach { tab ->
            val b = btn(tab, activeTab == tab) {
                val prev = activeTab
                activeTab = tab
                classicsMode = (tab == "Classics")
                if (tab == "Classics" || (tab == "Library" && prev != "Library")) {
                    collectionFilter = "All collections"
                    platformFilter = "All consoles"
                    genreFilter = "All genres"
                }
                renderNav()
                renderTab()
            }
            val lp = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6) }
            navBar.addView(b, lp)
        }
        val p = Vault.profile(this)
        val temp = p.optDouble("temperatureC", -1.0)
        val tempText = if (temp > 0) "${String.format("%.1f C", temp)}" else "Thermal OK"
        statusLine.text = "${all.size} Games  |  $tempText"
    }

    private fun renderTab() {
        contentHost.removeAllViews()
        when (activeTab) {
            "Home" -> contentHost.addView(buildHomeView())
            "Library", "Classics" -> contentHost.addView(buildLibraryView())
            "PhonePad" -> contentHost.addView(buildPhonePadView())
            "Device" -> contentHost.addView(buildDeviceView())
            "Settings" -> contentHost.addView(buildSettingsView())
        }
    }

    private fun hasSavedState(id: String) = File(filesDir, "saves/$id/state-v1").isFile

    private fun buildHomeView(): View {
        val scroll = ScrollView(this)
        val col = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }

        val recents = all.filter { prefs.contains("last" + it.getString("sha256")) }
            .sortedByDescending { prefs.getLong("last" + it.getString("sha256"), 0) }
        val hero = recents.firstOrNull() ?: all.firstOrNull()

        if (hero != null) {
            val heroId = hero.getString("sha256")
            val heroCard = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                background = pillBg(bgCard, accent, 10)
                setPadding(dp(16), dp(14), dp(16), dp(14))
                gravity = Gravity.CENTER_VERTICAL
            }
            val artView = ImageView(this).apply {
                scaleType = ImageView.ScaleType.FIT_CENTER
                background = pillBg(0xFF141312.toInt(), border, 6)
                Vault.loadArtBitmap(this@Shelf, heroId)?.let { setImageBitmap(it) }
            }
            heroCard.addView(artView, LinearLayout.LayoutParams(dp(190), dp(136)).apply { rightMargin = dp(18) })

            val info = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
            val prefix = if (recents.isNotEmpty()) "CONTINUE PLAYING" else "FEATURED STARTER"
            info.addView(txt(prefix, 11f, accent, true))
            info.addView(txt(hero.getString("name"), 22f, fgText, true).apply { setPadding(0, dp(2), 0, dp(4)) })
            val plat = hero.getString("platform")
            val grade = Vault.systemGrade(this, plat)
            info.addView(txt("$plat  |  ${hero.optString("genre", "Homebrew")}  |  Compatibility: $grade", 13f, fgMuted))
            info.addView(txt(hero.optString("description", "Verified open-licensed cartridge.").take(150), 13f, fgText).apply {
                setPadding(0, dp(6), 0, dp(10))
            })

            val actions = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            val hasState = hasSavedState(heroId)
            actions.addView(btn(if (hasState) "Resume" else "Play", true) { launch(hero, resume = hasState) }.apply {
                layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(8) }
            })
            if (hasState) {
                actions.addView(btn("Start Fresh") { launch(hero, resume = false) }.apply {
                    layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(8) }
                })
            }
            actions.addView(btn("Game Details") { showDetails(hero) }.apply {
                layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(8) }
            })
            actions.addView(btn("Surprise Me") {
                all.randomOrNull()?.let { showDetails(it) }
            })
            info.addView(actions)
            heroCard.addView(info, LinearLayout.LayoutParams(0, -2, 1f))
            col.addView(heroCard, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(14) })
        }

        // Curated Collections & Franchise Hubs (keeps CHIP-8 neatly separated)
        val franchise = Vault.franchise(this)
        col.addView(txt("CURATED COLLECTIONS & CHILDHOOD HUBS", 12f, fgMuted, true).apply { setPadding(0, dp(2), 0, dp(6)) })
        val collScroll = HorizontalScrollView(this)
        val collRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val allColls = listOf("All collections") + Vault.orderedCollections
        for (cName in allColls) {
            val instCnt = if (cName == "All collections") all.size else all.count { cName in Vault.collectionsOf(it) }
            val refCnt = if (cName == "All collections") 0 else franchise.count { cName in Vault.collectionsOf(it) }
            val label = if (cName == "All collections") "All ($instCnt)"
            else if (refCnt > 0 && instCnt == 0) "$cName ($refCnt ref)"
            else "$cName ($instCnt)"
            collRow.addView(btn(label, collectionFilter == cName) {
                collectionFilter = cName
                platformFilter = "All consoles"
                activeTab = "Library"
                classicsMode = false
                renderNav()
                renderTab()
            }.apply { layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(8) } })
        }
        collScroll.addView(collRow)
        col.addView(collScroll, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(12) })

        // Browse Consoles Row
        col.addView(txt("BROWSE CONSOLES", 12f, fgMuted, true).apply { setPadding(0, dp(2), 0, dp(6)) })
        val consoleScroll = HorizontalScrollView(this)
        val consoleRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val counts = all.groupingBy { it.getString("platform") }.eachCount()
        val consoles = listOf("All consoles" to all.size) + counts.entries.sortedByDescending { it.value }.map { it.key to it.value }
        for ((name, cnt) in consoles) {
            consoleRow.addView(btn("$name ($cnt)", platformFilter == name) {
                platformFilter = name
                collectionFilter = "All collections"
                activeTab = "Library"
                classicsMode = false
                renderNav()
                renderTab()
            }.apply { layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(8) } })
        }
        consoleScroll.addView(consoleRow)
        col.addView(consoleScroll, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(14) })

        // Recently Played / Favorites Strip
        val favs = all.filter { prefs.getBoolean("fav" + it.getString("sha256"), false) }
        val stripTitle = if (recents.isNotEmpty()) "RECENTLY PLAYED" else if (favs.isNotEmpty()) "FAVORITES" else "CHILDHOOD CLASSICS HIGHLIGHTS"
        val nonChip8 = all.filter { it.optString("platform") != "CHIP-8" }
        val stripGames = (if (recents.isNotEmpty()) recents else if (favs.isNotEmpty()) favs else nonChip8.filter {
            it.optString("platform") in listOf("NES", "SNES", "SegaGenesis", "SegaMasterSystem", "PlayStation1", "GameBoy", "GameBoyAdvance")
        }).take(10)

        col.addView(txt(stripTitle, 12f, fgMuted, true).apply { setPadding(0, dp(2), 0, dp(6)) })
        val stripScroll = HorizontalScrollView(this)
        val stripRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for (g in stripGames) {
            stripRow.addView(makeCompactCard(g), LinearLayout.LayoutParams(dp(160), -2).apply { rightMargin = dp(10) })
        }
        stripScroll.addView(stripRow)
        col.addView(stripScroll, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(12) })

        // Multiplayer Essentials Row
        val mpGames = all.filter { it.optInt("players", 1) > 1 || "Multiplayer Essentials" in Vault.collectionsOf(it) }.take(10)
        if (mpGames.isNotEmpty()) {
            col.addView(txt("MULTIPLAYER ESSENTIALS (PHONEPAD CO-OP READY)", 12f, fgMuted, true).apply { setPadding(0, dp(2), 0, dp(6)) })
            val mpScroll = HorizontalScrollView(this)
            val mpRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            for (g in mpGames) {
                mpRow.addView(makeCompactCard(g), LinearLayout.LayoutParams(dp(160), -2).apply { rightMargin = dp(10) })
            }
            mpScroll.addView(mpRow)
            col.addView(mpScroll)
        }

        scroll.addView(col)
        return scroll
    }

    private fun makeCompactCard(g: JSONObject): View {
        val id = g.getString("sha256")
        return LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = cardSelector()
            isFocusable = true
            setPadding(dp(8), dp(8), dp(8), dp(8))
            addView(ImageView(this@Shelf).apply {
                scaleType = ImageView.ScaleType.FIT_CENTER
                setBackgroundColor(0xFF141312.toInt())
                Vault.loadArtBitmap(this@Shelf, id)?.let { setImageBitmap(it) }
            }, LinearLayout.LayoutParams(-1, dp(108)))
            addView(txt(g.getString("name"), 14f, fgText, true).apply {
                isSingleLine = true
                ellipsize = TextUtils.TruncateAt.END
                setPadding(0, dp(6), 0, dp(2))
            })
            addView(txt("${g.getString("platform")} · ${g.optString("genre", "Homebrew")}", 11f, fgMuted).apply {
                isSingleLine = true
                ellipsize = TextUtils.TruncateAt.END
            })
            setOnClickListener { showDetails(g) }
        }
    }

    private fun buildLibraryView(): View {
        val col = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }

        val filterBar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(0, 0, 0, dp(10))
        }
        val searchBox = EditText(this).apply {
            hint = "Search title, Mario, Contra, tank, co-op..."
            setText(searchQuery)
            setTextColor(fgText)
            setHintTextColor(fgMuted)
            background = pillBg(bgCard, border, 6)
            setPadding(dp(12), dp(8), dp(12), dp(8))
            isSingleLine = true
        }
        filterBar.addView(searchBox, LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = dp(8) })

        val collBtn = btn(if (collectionFilter == "All collections") "Collections" else collectionFilter) {
            val colls = listOf("All collections") + Vault.orderedCollections
            AlertDialog.Builder(this).setTitle("Curated Collection").setItems(colls.toTypedArray()) { _, i ->
                collectionFilter = colls[i]
                renderTab()
            }.show()
        }
        filterBar.addView(collBtn, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6) })

        val consoleBtn = btn(platformFilter) {
            val names = listOf("All consoles") + all.map { it.getString("platform") }.distinct().sorted()
            AlertDialog.Builder(this).setTitle("Filter by Console").setItems(names.toTypedArray()) { _, i ->
                platformFilter = names[i]
                renderTab()
            }.show()
        }
        filterBar.addView(consoleBtn, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6) })

        val genreBtn = btn(genreFilter) {
            val genres = listOf("All genres") + all.map { it.optString("genre", "Homebrew") }.distinct().sorted()
            AlertDialog.Builder(this).setTitle("Filter by Genre").setItems(genres.toTypedArray()) { _, i ->
                genreFilter = genres[i]
                renderTab()
            }.show()
        }
        filterBar.addView(genreBtn, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6) })

        val sortBtn = btn("Sort: $sortMode") {
            val modes = arrayOf("A-Z", "Recent", "Console", "Favorites")
            AlertDialog.Builder(this).setTitle("Sort Order").setItems(modes) { _, i ->
                sortMode = modes[i]
                renderTab()
            }.show()
        }
        filterBar.addView(sortBtn, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6) })

        val countLabel = txt("", 13f, fgMuted)
        filterBar.addView(countLabel)
        col.addView(filterBar)

        val grid = GridView(this).apply {
            numColumns = if (classicsMode) 1 else GridView.AUTO_FIT
            columnWidth = dp(176)
            verticalSpacing = dp(10)
            horizontalSpacing = dp(10)
            isFocusable = true
        }
        col.addView(grid, LinearLayout.LayoutParams(-1, 0, 1f))

        fun applyFilter() {
            val rawHits = searchEngine.search(searchQuery, all)
            val filteredInstalled = rawHits.filter { h ->
                h.installed && h.game != null &&
                    (platformFilter == "All consoles" || h.platform == platformFilter) &&
                    (genreFilter == "All genres" || h.genre == genreFilter) &&
                    (collectionFilter == "All collections" || collectionFilter in Vault.collectionsOf(h.game)) &&
                    (!classicsMode || collectionFilter == "CHIP-8 Collection" || platformFilter == "CHIP-8" || h.platform != "CHIP-8") &&
                    (sortMode != "Favorites" || prefs.getBoolean("fav" + h.game.getString("sha256"), false))
            }.sortedWith(
                when (sortMode) {
                    "Recent" -> compareByDescending { prefs.getLong("last" + it.game!!.getString("sha256"), 0) }
                    "Console" -> compareBy<SearchHit> { it.platform }.thenBy { it.title.lowercase() }
                    else -> compareBy { it.title.lowercase() }
                }
            )
            val collRefs = if (collectionFilter != "All collections") {
                val installedNames = all.map { it.optString("name").lowercase() }.toSet()
                Vault.franchise(this).filter { ref ->
                    collectionFilter in Vault.collectionsOf(ref) &&
                        ref.optString("name").lowercase() !in installedNames &&
                        (platformFilter == "All consoles" || ref.optString("platform") == platformFilter)
                }.map { ref ->
                    val supported = ref.optBoolean("supported", false)
                    val plat = ref.optString("platform")
                    SearchHit(
                        game = null,
                        title = ref.optString("name"),
                        platform = plat,
                        genre = ref.optString("genre"),
                        description = ref.optString("description"),
                        installed = false,
                        hint = if (supported) "Awaiting Legal Import ($plat) — supply your own legal ROM (${ref.optString("acquisition")})."
                        else "Unsupported Platform ($plat) — reference guide only; core excluded."
                    )
                }
            } else emptyList()
            val discoveryOnly = (rawHits.filter { !it.installed } + collRefs).distinctBy { it.title + "|" + it.platform }
            hits = filteredInstalled + discoveryOnly
            val prefix = if (classicsMode) "999-in-1 Classics Menu: " else if (collectionFilter != "All collections") "$collectionFilter: " else ""
            countLabel.text = "$prefix${filteredInstalled.size} playable" + if (discoveryOnly.isNotEmpty()) " + ${discoveryOnly.size} ref" else ""

            grid.adapter = object : BaseAdapter() {
                override fun getCount() = hits.size
                override fun getItem(i: Int) = hits[i]
                override fun getItemId(i: Int) = i.toLong()
                override fun getView(i: Int, reuse: View?, parent: ViewGroup): View {
                    val hit = hits[i]
                    val card = LinearLayout(this@Shelf).apply {
                        orientation = if (classicsMode) LinearLayout.HORIZONTAL else LinearLayout.VERTICAL
                        gravity = if (classicsMode) Gravity.CENTER_VERTICAL else Gravity.TOP
                        background = cardSelector()
                        isFocusable = false
                        setPadding(dp(8), dp(8), dp(8), dp(8))
                    }
                    if (hit.installed && hit.game != null) {
                        val id = hit.game.getString("sha256")
                        val bmp = Vault.loadArtBitmap(this@Shelf, id)
                        val img = ImageView(this@Shelf).apply {
                            scaleType = ImageView.ScaleType.FIT_CENTER
                            setBackgroundColor(0xFF141312.toInt())
                            if (bmp != null) setImageBitmap(bmp)
                        }
                        val imgLp = if (classicsMode) LinearLayout.LayoutParams(dp(76), dp(57)).apply { rightMargin = dp(12) }
                        else LinearLayout.LayoutParams(-1, dp(112))
                        card.addView(img, imgLp)

                        val textCol = LinearLayout(this@Shelf).apply { orientation = LinearLayout.VERTICAL }
                        val numPrefix = if (classicsMode) String.format("%03d.  ", i + 1) else ""
                        textCol.addView(txt(numPrefix + hit.title, 14f, fgText, true).apply {
                            isSingleLine = true
                            ellipsize = TextUtils.TruncateAt.END
                            if (!classicsMode) setPadding(0, dp(6), 0, dp(2))
                        })
                        val favMark = if (prefs.getBoolean("fav$id", false)) "  [Fav]" else ""
                        val mpMark = if (hit.game.optInt("players", 1) > 1) "  ·  ${hit.game.optInt("players")}P" else ""
                        textCol.addView(txt("${hit.platform} · ${hit.genre}$mpMark$favMark", 11f, fgMuted).apply {
                            isSingleLine = true
                            ellipsize = TextUtils.TruncateAt.END
                        })
                        card.addView(textCol, LinearLayout.LayoutParams(-1, -2))
                    } else {
                        val tag = if (hit.hint.startsWith("Unsupported")) "UNSUPPORTED PLATFORM" else "AWAITING LEGAL IMPORT"
                        card.addView(txt("$tag: ${hit.title}", 13f, accent, true))
                        card.addView(txt("${hit.platform} · ${hit.genre}\n${hit.hint}", 12f, fgMuted))
                    }
                    return card
                }
            }
        }

        grid.setOnItemClickListener { _, _, i, _ ->
            val hit = hits[i]
            if (hit.installed && hit.game != null) showDetails(hit.game)
            else AlertDialog.Builder(this)
                .setTitle(hit.title)
                .setMessage("${hit.platform} (${hit.genre})\n\n${hit.description}\n\n${hit.hint}")
                .setPositiveButton("Import Folder") { _, _ ->
                    startActivityForResult(Intent(Intent.ACTION_OPEN_DOCUMENT_TREE), 10)
                }
                .setNegativeButton("Close", null)
                .show()
        }

        searchBox.addTextChangedListener(object : TextWatcher {
            override fun afterTextChanged(s: Editable?) {
                searchQuery = s?.toString() ?: ""
                applyFilter()
            }
            override fun beforeTextChanged(s: CharSequence?, st: Int, c: Int, a: Int) {}
            override fun onTextChanged(s: CharSequence?, st: Int, b: Int, c: Int) {}
        })

        applyFilter()
        return col
    }

    private fun showDetails(g: JSONObject) {
        val id = g.getString("sha256")
        val plat = g.getString("platform")
        val favKey = "fav$id"
        val isFav = prefs.getBoolean(favKey, false)
        val hasState = hasSavedState(id)

        val panel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(18), dp(14), dp(18), dp(14))
            setBackgroundColor(bgCard)
        }
        val top = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        val art = ImageView(this).apply {
            scaleType = ImageView.ScaleType.FIT_CENTER
            setBackgroundColor(0xFF141312.toInt())
            Vault.loadArtBitmap(this@Shelf, id)?.let { setImageBitmap(it) }
        }
        top.addView(art, LinearLayout.LayoutParams(dp(160), dp(120)).apply { rightMargin = dp(14) })

        val meta = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        meta.addView(txt("$plat  ·  ${g.optString("genre", "Homebrew")}", 12f, accent, true))
        meta.addView(txt("Developer: ${g.optString("developer", "Unknown")}", 13f, fgText))
        meta.addView(txt("License: ${g.optString("license", "Reviewed")}", 12f, fgMuted))
        meta.addView(txt("Compatibility: ${Vault.systemGrade(this, plat)} (${g.optString("core")})", 12f, fgMuted))
        meta.addView(txt("Controls: Arrows/WASD + Z/X + Q/E + Enter/Shift + F5/F8", 11f, fgMuted))
        top.addView(meta, LinearLayout.LayoutParams(0, -2, 1f))
        panel.addView(top)

        panel.addView(txt(g.optString("description", "Verified game cartridge."), 13f, fgText).apply {
            setPadding(0, dp(10), 0, dp(6))
        })
        panel.addView(txt("Source: ${g.optString("source", "Local")}\nSHA-256: ${id.take(16)}...", 11f, fgMuted))

        val builder = AlertDialog.Builder(this)
            .setTitle(g.getString("name"))
            .setView(panel)
            .setPositiveButton(if (hasState) "Resume" else "Play") { _, _ -> launch(g, resume = hasState) }
            .setNeutralButton(if (isFav) "Unfavorite" else "Favorite") { _, _ ->
                prefs.edit().putBoolean(favKey, !isFav).apply()
                renderTab()
            }
            .setNegativeButton("Close", null)
        builder.show()
    }

    private fun buildPhonePadView(): View {
        val scroll = ScrollView(this)
        val card = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = pillBg(bgCard, border, 10)
            setPadding(dp(18), dp(14), dp(18), dp(14))
        }
        card.addView(txt("PhonePad Local Wireless Controllers", 18f, fgText, true))
        card.addView(txt("Turn any spare smartphone on the same Wi-Fi or hotspot into Player 1-4 without installing another app.", 13f, fgMuted).apply {
            setPadding(0, dp(2), 0, dp(10))
        })

        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.TOP }
        val qrImage = ImageView(this).apply {
            setBackgroundColor(Color.WHITE)
            setPadding(dp(6), dp(6), dp(6), dp(6))
        }
        val infoCol = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(16), 0, 0, 0) }
        val statusTxt = txt("", 14f, fgText)
        val rosterCol = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(0, dp(6), 0, 0) }
        val btnRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; setPadding(0, dp(8), 0, 0) }

        fun refreshPad() {
            try {
                val address = PhonePad.open(this)
                val size = 240
                val matrix = com.google.zxing.qrcode.QRCodeWriter().encode(address, com.google.zxing.BarcodeFormat.QR_CODE, size, size)
                val bmp = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888)
                val pixels = IntArray(size * size) { i -> if (matrix[i % size, i / size]) Color.BLACK else Color.WHITE }
                bmp.setPixels(pixels, 0, size, 0, 0, size, size)
                qrImage.setImageBitmap(bmp)
                val players = PhonePad.activePlayers()
                statusTxt.text = "URL: $address\nPairing PIN: ${PhonePad.pin} (valid 2 min, rate-limited)\nConnected players: ${players.size} / 4\nProtocol: Local WebSocket (LAN/Hotspot, zero root)"
                rosterCol.removeAllViews()
                if (players.isEmpty()) {
                    rosterCol.addView(txt("No active PhonePad players paired yet.", 12f, fgMuted))
                } else {
                    for (pl in players) {
                        val pRow = LinearLayout(this).apply {
                            orientation = LinearLayout.HORIZONTAL
                            gravity = Gravity.CENTER_VERTICAL
                            setPadding(0, dp(2), 0, dp(2))
                        }
                        pRow.addView(txt("Player ${pl.port + 1} (${pl.remoteIp})", 12f, fgText).apply { layoutParams = LinearLayout.LayoutParams(0, -2, 1f) })
                        pRow.addView(btn("Kick") {
                            PhonePad.kickPlayer(pl.port)
                            refreshPad()
                        })
                        rosterCol.addView(pRow)
                    }
                }
            } catch (e: Exception) {
                qrImage.setImageBitmap(null)
                rosterCol.removeAllViews()
                statusTxt.text = "PhonePad unavailable: ${e.message}\nConnect to Wi-Fi or enable a mobile hotspot, then tap Refresh."
            }
        }

        btnRow.addView(btn("Open / Refresh PIN", true) { refreshPad() }.apply {
            layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(8) }
        })
        btnRow.addView(btn("Stop Server") {
            PhonePad.close()
            qrImage.setImageBitmap(null)
            rosterCol.removeAllViews()
            statusTxt.text = "PhonePad server stopped."
        })

        infoCol.addView(statusTxt)
        infoCol.addView(rosterCol)
        infoCol.addView(btnRow)
        row.addView(qrImage, LinearLayout.LayoutParams(dp(150), dp(150)))
        row.addView(infoCol, LinearLayout.LayoutParams(0, -2, 1f))
        card.addView(row)
        refreshPad()
        scroll.addView(card)
        return scroll
    }

    private fun buildDeviceView(): View {
        val scroll = ScrollView(this)
        val col = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val p = GameDoctor.profileWithCalibration(this)
        val doc = GameDoctor.run(this)

        val hwCard = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = pillBg(bgCard, border, 10)
            setPadding(dp(18), dp(14), dp(18), dp(14))
        }
        hwCard.addView(txt("Device Center & ThermalGuard", 18f, fgText, true))
        hwCard.addView(txt(
            "Model: ${p.optString("model")} (${p.optString("soc")})  |  Android ${Build.VERSION.RELEASE} (API ${p.optInt("api")})\n" +
                "ABI: ${p.optString("abi")}  |  RAM: ${p.optLong("availableRamMiB")} / ${p.optLong("ramMiB")} MiB free\n" +
                "GPU: GLES ${p.optString("gles")}  |  Vulkan: ${p.optInt("vulkanVersion")}\n" +
                "Display: ${p.optString("displayMode")} (${p.optInt("displays")} display)\n" +
                "Battery: ${String.format("%.1f C", p.optDouble("temperatureC"))}  |  Thermal status: ${p.optInt("thermalStatus")}  |  Grade: ${p.optString("compatibility")}",
            13f, fgText
        ).apply { setPadding(0, dp(8), 0, dp(10)) })

        val btnRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        btnRow.addView(btn("Run 60s Calibration", true) {
            val g = all.firstOrNull { it.getString("platform") == "NES" } ?: all.firstOrNull()
            if (g != null) startActivityForResult(Intent(this, GameActivity::class.java).putExtra("id", g.getString("sha256")).putExtra("calibrate", true), 1)
        }.apply { layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(8) } })
        btnRow.addView(btn("Export Profile JSON") {
            startActivityForResult(Intent(Intent.ACTION_CREATE_DOCUMENT).setType("application/json").putExtra(Intent.EXTRA_TITLE, "compatibility_profiles.json"), 13)
        })
        hwCard.addView(btnRow)
        col.addView(hwCard, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(12) })

        val docCard = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = pillBg(bgCard, border, 10)
            setPadding(dp(18), dp(14), dp(18), dp(14))
        }
        docCard.addView(txt("Game Doctor & Reuse Ledger", 16f, accent, true))
        docCard.addView(txt(doc.lines.joinToString("\n"), 13f, fgText).apply { setPadding(0, dp(6), 0, dp(4)) })
        docCard.addView(txt("Sustainability note: Reuse hours and device count reflect real local telemetry; RetroVault avoids fabricated CO2 multipliers.", 11f, fgMuted))
        col.addView(docCard)

        scroll.addView(col)
        return scroll
    }

    private fun buildSettingsView(): View {
        val scroll = ScrollView(this)
        val col = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        col.addView(txt("Settings & Library Tools", 18f, fgText, true).apply { setPadding(0, 0, 0, dp(10)) })

        fun settingRow(title: String, sub: String, actionLabel: String, action: () -> Unit) {
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                background = pillBg(bgCard, border, 8)
                setPadding(dp(14), dp(10), dp(14), dp(10))
            }
            val textCol = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
            textCol.addView(txt(title, 14f, fgText, true))
            textCol.addView(txt(sub, 12f, fgMuted))
            row.addView(textCol, LinearLayout.LayoutParams(0, -2, 1f))
            row.addView(btn(actionLabel, false, action))
            col.addView(row, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(8) })
        }

        settingRow("Import Game Folder (SAF)", "Scan user-owned NES, SNES, Genesis, SMS, Atari 2600, GB/GBC/GBA, PS1 (.pbp/.chd/.bin), CHIP-8 ROMs; auto-organizes legal Mario, Contra & 999-in-1 titles.", "Select Folder") {
            startActivityForResult(Intent(Intent.ACTION_OPEN_DOCUMENT_TREE), 10)
        }
        settingRow("Export Gaming Passport (.rvpassport)", "Bundle native saves, favorites, play history, and input preferences into a portable ZIP.", "Export") {
            startActivityForResult(Intent(Intent.ACTION_CREATE_DOCUMENT).setType("application/zip").putExtra(Intent.EXTRA_TITLE, "RetroVault.rvpassport"), 11)
        }
        settingRow("Restore Gaming Passport", "Safely merge missing saves and isolate version-specific states.", "Restore") {
            startActivityForResult(Intent(Intent.ACTION_OPEN_DOCUMENT).setType("*/*").addCategory(Intent.CATEGORY_OPENABLE), 12)
        }
        val wasd = prefs.getBoolean("wasd", false)
        settingRow("Keyboard Movement Layout", "Current: ${if (wasd) "WASD" else "Arrow Keys"} (Z=A, X=B, A/S=X/Y, Q/E=L/R, Enter=Start, Shift=Select)", "Switch") {
            prefs.edit().putBoolean("wasd", !wasd).apply()
            renderTab()
        }
        val crt = prefs.getBoolean("crt", false)
        settingRow("CRT Shader Effect", "Current: ${if (crt) "Enabled (auto-disabled if ThermalGuard triggers)" else "Disabled (crisp pixels)"}", "Toggle") {
            prefs.edit().putBoolean("crt", !crt).apply()
            renderTab()
        }
        val touchPad = prefs.getBoolean("touchpad", true)
        settingRow("On-Screen Touch Controller", "Current: ${if (touchPad) "Visible (D-pad, Start/Select, A/B/X/Y, L/R, Menu)" else "Hidden (for hardware keyboard or PhonePad)"}", "Toggle") {
            prefs.edit().putBoolean("touchpad", !touchPad).apply()
            renderTab()
        }

        scroll.addView(col)
        return scroll
    }

    private fun launch(g: JSONObject, resume: Boolean = false) {
        val id = g.getString("sha256")
        if (auditIndex < 0) prefs.edit().putLong("last$id", System.currentTimeMillis()).apply()
        val isAudit = auditIndex >= 0 || ((applicationInfo.flags and android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE) != 0 && intent.getBooleanExtra("singleAudit", false))
        startActivityForResult(
            Intent(this, GameActivity::class.java)
                .putExtra("id", id)
                .putExtra("resume", resume)
                .putExtra("audit", isAudit),
            1
        )
    }

    private fun auditNext() {
        if (auditIndex in all.indices) launch(all[auditIndex]) else {
            auditIndex = -1
            renderTab()
        }
    }

    override fun onDestroy() {
        if (isFinishing) PhonePad.close()
        super.onDestroy()
    }

    override fun onActivityResult(req: Int, code: Int, data: Intent?) {
        super.onActivityResult(req, code, data)
        if (req in 10..13) {
            val uri = data?.data ?: return
            if (code != RESULT_OK) return
            if (req == 10) contentResolver.takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION)
            Thread {
                val result = runCatching {
                    when (req) {
                        10 -> "Added " + Storage.scan(this, uri) + " games"
                        11 -> { Passport.export(this, uri); "Passport exported" }
                        12 -> Passport.restore(this, uri)
                        else -> {
                            val f = File(filesDir, "compatibility_profiles.json")
                            requireNotNull(contentResolver.openOutputStream(uri, "wt")).bufferedWriter().use {
                                it.write(if (f.isFile) f.readText() else Vault.profile(this).toString(2))
                            }
                            "Profile exported"
                        }
                    }
                }.getOrElse { it.message ?: "Storage unavailable" }
                runOnUiThread {
                    all = Vault.games(this)
                    searchEngine.index(all)
                    renderNav()
                    renderTab()
                    Toast.makeText(this, result, Toast.LENGTH_LONG).show()
                }
            }.start()
            return
        }
        if (req == 1 && auditIndex >= 0) {
            auditIndex++
            window.decorView.postDelayed({ auditNext() }, 1200)
        } else {
            all = Vault.games(this)
            renderNav()
            renderTab()
        }
    }
}
