# Release Checklist (v0.3.0)

- [x] Curate and audit `250` unique open-licensed playable games across `10` native consoles (`development/GAME_LIBRARY_AUDIT.csv`: `250/250` verified)
- [x] Validate `250 / 250` authentic non-blank artwork files (`development/ARTWORK_AUDIT.csv`: `149` developer title art, `81` PixelCopy captures, `20` covers, `0` duplicate PNGs)
- [x] Evaluate N64/NDS/PS1 on real `M2101K6I` hardware: verify & bundle PlayStation 1 (`pcsx_rearmed`), exclude DS/N64 cleanly
- [x] Build `library/franchise-catalog.json` (`150` entries) and implement legal commercial ROM auto-organization (`Storage.kt` / `vault.py`)
- [x] Harden `PhonePad` with rate limiting (`429`), 4-layout `pad.html`, player roster/Kick, and `ping:<seq>` jitter metrics (`4` concurrent clients verified at `6.42 ms` avg RTT)
- [x] Configure R8 + `shrinkResources` + release signing (`Core-arm64`: `6.50 MiB`, `Complete`: `99.02 MiB`, `apksigner verify` OK)
- [x] Run 60s calibration (`60.11 FPS`, `Excellent`), 10-console gameplay/save E2E, and 8-min soak test (`0` crashes, `<=35.3 °C`)
- [x] Pass `python -m unittest discover -s tests -v` (`11/11`), `python tests/browser_review.py` (`PASS`), `packaging/build.py`, and security grep checks
- [x] Organize repo, update `CONTRIBUTING.md`, `README.md`, `CHANGELOG.md`, `docs/TEST_REPORT.md`, and generate `assets/demo.gif`
- [x] Verify both signed release APKs (`Core-arm64` & `Complete`), in-place `Core -> Complete` save preservation, and 100% offline mode directly on `M2101K6I` hardware
- [x] Push batched commits to `origin/main`, confirm GitHub Actions CI passes, and publish GitHub Release `v0.3.0`
