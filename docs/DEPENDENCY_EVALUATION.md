# Dependency Evaluation

| Component | License | Role & Rationale | Notes / Constraints |
|---|---|---|---|
| **LibretroDroid 0.13.2** | GPL-3.0 | In-process Android JNI host for Libretro `.so` cores | Patched (`android/patches/libretrodroid-audio.patch`) for OpenSL ES fallback and null `fifoBuffer` guard when AAudio refuses output routes. |
| **fceumm / mgba / jaxe / snes9x2010 / picodrive / stella2014** | GPL-2.0 / MPL-2.0 / MIT | Multi-console emulation cores (`arm64-v8a` & `armeabi-v7a`) | SHA-256 pinned in `library/native-cores.json`. |
| **NanoHTTPD 2.3.1 & Java-WebSocket 1.6.0** | BSD-3-Clause / MIT | Embedded `PhonePad` local HTTP & WebSocket server | Binds strictly to private Wi-Fi/hotspot IPv4 interface with ephemeral 6-digit PIN and `Origin`/`Host` validation. |
| **ZXing Core 3.5.3** | Apache-2.0 | On-device QR code bitmap generation for `PhonePad` | Zero network dependency. |
| **Android SQLite FTS4** | Public Domain | Offline full-text search in `CatalogSearch.kt` | Compatible across all `minSdk 23+` (Android 6–15) devices without native C++ FTS5 backports. |
| **scrcpy 5.0.1** | Apache-2.0 | Low-latency USB display & UHID keyboard/mouse bridge | Works on phones without DP Alt Mode (`M2101K6I`). Phone audio remains default on devices blocking `AudioRecord` capture. |
| **Python 3.12.10 embedded** | PSF License | Host CLI, library indexing, backup/restore, audit scripts | Standard library only in runtime host scripts. |
| **JSNES 3.1.0** | MIT / Apache-2.0 | Preserved browser-based NES fallback engine | Retained for fallback if native APK is absent. |
