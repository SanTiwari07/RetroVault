# Release Checklist (v0.2.0)

- [x] `library/native-catalog.json` contains >= 200 unique verified playable games (`205` across 9 consoles) with normalized metadata and explicit `licenseEvidence`
- [x] All `205` games pass launch & framebuffer verification on connected `M2101K6I` (`development/GAME_LIBRARY_AUDIT.csv`)
- [x] 100% authentic non-blank game-specific artwork coverage verified (`205 / 205`, 0 duplicate PNGs in `development/ARTWORK_AUDIT.csv`) and bundled in APK `assets/art/`
- [x] Redesigned console dashboard verified on device via real screenshots (`screenshots/phone-*.png`)
- [x] Keyboard (`Arrows`/`WASD`, `Z`/`X`/`A`/`S`, `Q`/`E`, `Enter`/`Shift`, `Esc`, `F5`/`F8`, `F11`) & `PhonePad` controller input verified on device; `scrcpy --shortcut-mod=lalt,lsuper` configured
- [x] `PhonePad` QR pairing, PIN auth, input injection, latency measurement (`7.59 ms` avg Wi-Fi RTT), and disconnect safety verified live against `M2101K6I`
- [x] `ThermalGuard`, 60s calibration benchmark (`60.10 FPS`, P99 `17.44 ms`, `Excellent`), SAF staging cache, and native state save/restore (`F5`/`F8`) verified on `M2101K6I`
- [x] Offline SQLite `FTS4` Childhood Memory Search verified on device (`space` -> 6 matches including description hits)
- [x] `python -m unittest discover -s tests -v` and `python tests/browser_review.py` pass after final doc edits
- [x] `packaging/build.py` produces clean Windows source archive without private data, ROMs, BIOS, or personal logs
- [x] `LICENSE`, `android/LICENSE`, and `THIRD_PARTY_NOTICES.md` accurately reflect GPL-3.0 + MIT + dependency licenses
- [x] `README.md`, `CHANGELOG.md`, and `docs/*` updated with real measured metrics and screenshots
- [ ] GitHub CI passes and v0.2.0 release published with APK + Windows ZIP
