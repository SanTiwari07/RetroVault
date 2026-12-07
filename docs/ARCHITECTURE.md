# Architecture

RetroVault converts a spare Android smartphone into a zero-root, offline-first retro gaming console orchestrated over USB or standalone on-device:

```text
+-----------------------------------------------------------------------+
|  ANDROID CONSOLE HOST (org.retrovault.console, GPL-3.0)               |
|  - Shelf.kt: Console UI (Home, Library, Classics, PhonePad, Device)   |
|  - CatalogSearch.kt: Offline SQLite FTS4 memory & metadata search     |
|  - Storage.kt: SAF folder scanner + SHA-256 POSIX LRU staging cache   |
|  - GameActivity.kt: LibretroDroid (JNI) + ThermalGuard + PixelCopy    |
|  - PhonePad.kt: Embedded NanoHTTPD + WebSocket LAN controller server  |
|  - Passport.kt: .rvpassport save & preference backup/restore          |
|  - GameDoctor.kt & Vault.kt: SoC probe, calibration, reuse ledger     |
+-------------------+-----------------------------------+---------------+
                    | USB-C / ADB (scrcpy --keyboard=uhid) | Local Wi-Fi
                    v                                     v
+-----------------------------------+   +-------------------------------+
| WINDOWS LAUNCHER & USB BRIDGE     |   | SPARE PHONES (PhonePad)       |
| - Setup.bat / Play.bat / Import   |   | - Scan QR -> zero-install     |
| - scrcpy 5.0.1 fullscreen mirror  |   |   browser gamepad (pad.html)  |
| - Multi-console desktop sync      |   | - 6-digit PIN + 4 player slots|
+-----------------------------------+   +-------------------------------+
```

## Key Architectural Decisions
1. **In-Process Emulation (`LibretroDroid` 0.13.2 + OpenSL ES patch):** Hosts Libretro cores (`fceumm`, `mgba`, `jaxe`, `snes9x2010`, `picodrive`, `stella2014`) inside `RetroVault` rather than shelling out to external APKs, enabling rootless multi-player `PhonePad` input routing, atomic `.sav`/state saves, and real-time shader stepping.
2. **Tiered Display Bridging:** Honors hardware reality (`M2101K6I` Redmi Note 10 Pro Max lacks DisplayPort Alt Mode). Secondary HDMI displays are supported where hardware provides them, while non-DP devices mirror reliably over USB via `scrcpy 5.0.1` (`--keyboard=uhid`, `--mouse=uhid`, `--shortcut-mod=lalt,lsuper`).
3. **SAF-to-POSIX Staging Cache (`Storage.kt`):** Android 11+ `content://` URIs are scanned once and active ROMs are verified by SHA-256 and staged into app-private `cacheDir/roms` under a 160 MiB LRU budget.
4. **Browser Fallback Preserved:** `scripts/phone_web.py` and `frontend/` retain the JSNES 3.1.0 Chrome loopback workflow for devices without the native APK installed.
