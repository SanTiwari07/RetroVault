# Dependency Evaluation (v0.3.0)

| Component | License | Role & Rationale | Notes / Constraints |
|---|---|---|---|
| **LibretroDroid 0.13.2** | GPL-3.0 | In-process Android JNI host for Libretro `.so` cores | Patched (`android/patches/libretrodroid-audio.patch`) for OpenSL ES fallback and null `fifoBuffer` guard when AAudio refuses output routes. |
| **fceumm / mgba / jaxe / snes9x2010 / picodrive / stella2014 / pcsx_rearmed** | GPL-2.0 / GPL-3.0 / MPL-2.0 / MIT | 10-console emulation cores (`arm64-v8a` & `armeabi-v7a`) | All 14 binaries SHA-256 pinned in `library/native-cores.json`. `melonds` & `mupen64plus_next_gles3` tested and excluded due to BIOS/GLES3 blank screens. |
| **NanoHTTPD 2.3.1 & Java-WebSocket 1.6.0** | BSD-3-Clause / MIT | Embedded `PhonePad` local HTTP & WebSocket server | Binds strictly to private Wi-Fi/hotspot IPv4 interface with ephemeral 6-digit PIN, per-IP brute-force rate limit (`429`), 4-slot cap (`409`), and `1008` command validation. |
| **ZXing Core 3.5.3** | Apache-2.0 | On-device QR code bitmap generation for `PhonePad` | Zero network dependency. |
| **Android SQLite FTS4** | Public Domain | Offline full-text search in `CatalogSearch.kt` | Compatible across all `minSdk 23+` (Android 6-15) devices without native C++ FTS5 backports; indexes collections and franchise aliases. |
| **scrcpy 5.0.1** | Apache-2.0 | Low-latency USB display & UHID keyboard/mouse bridge | Works cleanly on phones without DP Alt Mode (`M2101K6I`). Tested all audio flags (`playback`, `output`, `mic`) on MIUI Android 13; blocked by OEM policy, so `--no-audio` stays default. |
| **Python 3.12.10 embedded** | PSF License | Host CLI, library indexing, backup/restore, audit scripts | Standard library only in runtime host scripts; Pillow + FFmpeg optional for artwork/media maintenance. |
| **JSNES 3.1.0** | MIT / Apache-2.0 | Preserved browser-based NES fallback engine | Retained for devices without the native APK. |
