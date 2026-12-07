# Architecture

RetroVault converts a spare Android smartphone into a zero-root, offline-first retro gaming console orchestrated standalone on-device or mirrored over USB to Windows:

```text
+-----------------------------------------------------------------------------+
|  ANDROID CONSOLE HOST (org.retrovault.console, GPL-3.0)                     |
|  - Shelf.kt: Console UI (Home, Library, Classics 999-in-1, Collections,     |
|    PhonePad Roster, Device Center, Settings)                                |
|  - CatalogSearch.kt: Offline SQLite FTS4 v2 + 150 Franchise/999-in-1 index  |
|  - Storage.kt: SAF scanner + auto-recognition + SHA-256 160 MiB LRU cache   |
|  - Vault.kt: LruCache WebP/PNG decoder, Hardware probe, Franchise loader    |
|  - GameActivity.kt: LibretroDroid (JNI) + ThermalGuard + PixelCopy          |
|  - PhonePad.kt: Rate-limited NanoHTTPD + 4P WebSocket + ping:<seq> latency  |
|  - Passport.kt: .rvpassport portable save & preference backup/restore       |
|  - GameDoctor.kt: Playable vs awaiting-import vs unsupported audit metrics  |
+-------------------+-----------------------------------------+---------------+
                    | USB-C / ADB (scrcpy --keyboard=uhid)    | Local Wi-Fi
                    v                                         v
+---------------------------------------+   +---------------------------------+
| WINDOWS LAUNCHER & USB BRIDGE (MIT)   |   | SPARE PHONES (PhonePad, pad.html)|
| - Setup.bat / Play.bat / Import       |   | - Scan QR -> zero-install HTML5  |
| - scrcpy 5.0.1 configurable mirror    |   | - 4 layouts + live jitter pill   |
| - Artwork cover sync & backup/restore |   | - 6-digit PIN + rate-limited     |
+---------------------------------------+   +---------------------------------+
```

## Key Architectural Decisions
1. **In-Process Emulation (`LibretroDroid` 0.13.2 + OpenSL ES patch):** Hosts 7 SHA-256 pinned Libretro cores (`fceumm`, `mgba`, `jaxe`, `snes9x2010`, `picodrive`, `stella2014`, `pcsx_rearmed`) covering **10 consoles** inside `RetroVault`, enabling rootless 4-player `PhonePad` input routing, atomic `.sav`/`.mcd`/state saves, and automatic thermal shader scaling.
2. **Modular Editions (`Core` vs `Complete`):** Supports an ultra-compact `Core-arm64` R8 build (starter cartridges + full SAF/PhonePad/10-core engine) alongside the standalone `Complete` release bundling all `250` open-licensed games, WebP artwork, and the `150`-entry Franchise/999-in-1 guide offline.
3. **Strict Legal Boundaries & Auto-Organization (`Storage.kt` / `vault.py`):** Starter cartridges (`250` open-licensed games) and commercial reference entries (`150` titles across `Mario Universe`, `Contra Collection`, `Childhood 999-in-1`) never mix. Legal user ROMs imported via SAF or `ImportGames.bat` automatically match aliases and organize into franchise hubs.
4. **Tiered Display & Audio Reality:** Honest hardware detection (`M2101K6I` has `displays=1` and blocks `scrcpy 5.0.1` audio capture under MIUI Android 13 policy) ensures USB mirroring focuses cleanly on low-latency video + UHID input while phone audio or 3.5mm/BT handles sound reliably.
5. **SAF-to-POSIX Staging Cache (`Storage.kt`):** Android `content://` URIs are streamed under a 64 MiB per-ROM cap, validated by container/header magic bytes, and staged into app-private `cacheDir/roms` under a 160 MiB LRU budget.
6. **Browser Fallback Preserved:** `scripts/phone_web.py` and `frontend/` keep the JSNES 3.1.0 Chrome loopback workflow intact.
