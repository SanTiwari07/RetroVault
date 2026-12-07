# Implementation Status Tracker (v0.3.0)

Statuses: `Verified`, `Built & Signed (Device Install Blocked)`, `Excluded`, `Not Tested`.

| Component | Status | Notes |
|---|---|---|
| Patched `LibretroDroid` AAR + 7 Cores (10 Consoles) | **Verified** | Added SHA-256 pinned `pcsx_rearmed` (`arm64-v8a`, `armeabi-v7a`) for PlayStation 1 alongside `fceumm`, `mgba`, `jaxe`, `snes9x2010`, `picodrive`, `stella2014` |
| Nintendo DS (`melonds`) & N64 (`mupen64plus_next_gles3`) | **Excluded** | Tested on `M2101K6I`: blank screen without proprietary BIOS (`melonds`) / `0` rendered frames (`mupen64plus_next_gles3`) |
| Curated Starter Catalog (`250` open-licensed games) | **Verified** | Normalized schema, SHA-256 checksums, explicit `licenseEvidence`, collections & player counts; `250/250` launched on `M2101K6I` |
| Authentic Artwork & Caching (`250 / 250`) | **Verified** | `149` developer title art, `81` `PixelCopy` captures, `20` official covers (`0` duplicates); WebP bundled + `LruCache` in `Vault.kt` |
| Franchise & `999-in-1` Catalog (`150` entries) | **Verified** | `library/franchise-catalog.json` + alias auto-recognition in `Storage.kt`/`vault.py` + separated `FTS4` v2 hits in `CatalogSearch.kt` |
| Console UX Polish (`Shelf.kt`) | **Verified** | Curated Collection strip, `Mario`/`Contra`/`999-in-1` hubs, numbered `Classics` menu, focus selectors, separated `GameDoctor` stats (`screenshots/phone-*.png`) |
| Hardened 4-Player `PhonePad` (`PhonePad.kt`, `pad.html`) | **Verified** | Brute-force `429` rate limit, active roster/Kick, 4 layouts, `ping:<seq>` telemetry: `4` concurrent clients at `6.42 ms` avg RTT (`7.82 ms` P95, `0.74 ms` jitter) |
| Signed R8 Release Builds (`Core` vs `Complete`) | **Verified (On-Device)** | `Core-arm64` (`6.50 MiB`, `424 ms` cold start, `60.3 MiB` PSS) & `Complete` (`99.02 MiB`, `482 ms` cold start, `64.8 MiB` PSS) installed cleanly on `M2101K6I`; in-place upgrade preserved saves, PS1/NES gameplay + offline mode verified |
| Sustained 8-Minute Soak (`tests/soak_test.py 8`) | **Verified** | `498.1 s` across NES/SNES/Genesis/PS1: `0` crashes, max `35.3 °C` (`Thermal Status: 0`), max PSS `148.9 MiB` |
| Desktop Tooling, Tests, Media & Docs | **Verified** | `unittest` (`11/11`), `browser_review.py` (`PASS`), `assets/demo.gif`, `CONTRIBUTING.md`, organized `docs/TEST_REPORT.md` & `development/` |
