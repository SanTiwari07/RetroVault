# Contributing to RetroVault

Thank you for helping grow RetroVault! Every contribution keeps retro gaming offline-first, legally verifiable, transparent, and hardware-tested.

---

## Ways to Contribute (Accepted Variations)

Contributors can extend RetroVault across **six independent areas**:

| Contribution Area | Target Files | What Is Accepted |
|---|---|---|
| **1. Open-Licensed Starter Games** | `library/native-catalog.json`, `scripts/curate_catalog.py` | Playable homebrew / open-source games with an explicit redistributable license (`MIT`, `GPL-2.0`, `GPL-3.0`, `LGPL-3.0`, `CC0-1.0`, `CC-BY-4.0`, `CC-BY-SA-4.0`, `Zlib`, `WTFPL-2.0`, `Unlicense`). |
| **2. Franchise & Classic Reference Entries** | `library/franchise-catalog.json`, `scripts/build_franchise_catalog.py` | Metadata, title aliases, genre tags, and collection mappings so legally owned user ROMs auto-organize into hubs (`Mario Universe`, `Contra Collection`, `Childhood 999-in-1`, etc.) without bundling commercial files. |
| **3. Official & Developer Artwork** | `library/artwork-sources.json`, `scripts/curate_artwork.py` | Official developer title screens, box covers, or logos accompanied by explicit license, author credit, and non-blank verification. Never submit copyrighted third-party scrape dumps or AI-generated placeholder art. |
| **4. Libretro Cores & Device Benchmarks** | `library/native-cores.json`, `docs/COMMUNITY_PROFILES.md` | New SHA-256 pinned Libretro `.so` cores (`arm64-v8a` / `armeabi-v7a`) proven stable on Android `LibretroDroid`, or anonymized `compatibility_profiles.json` benchmarks from additional phone models. |
| **5. Android Console UI & `PhonePad` Presets** | `android/src/main/java/org/retrovault/console/*.kt`, `android/src/main/assets/pad.html` | Focus/D-pad accessibility improvements, controller button presets, search refinements, or HUD/usability fixes built without third-party proprietary SDKs. |
| **6. Windows Host Tooling & Automated Tests** | `scripts/*.py`, `packaging/build.py`, `tests/*.py` | Host CLI features (`console.py`, `vault.py`), monitor scaling flags, ZIP/backup validation tests, and device QA automation. |

---

## Step-by-Step Contribution Workflows

### A. Adding a Legal Game to the Starter Catalog
1. Verify the upstream repository provides a clear license (**never submit `CC-BY-NC`, unverified freeware, BIOS files, commercial ROMs, tech demos, or regional duplicates**).
2. Download the exact ROM binary, confirm it boots and renders active gameplay on Android (`pcsx_rearmed`, `fceumm`, `snes9x2010`, `picodrive`, `stella2014`, `mgba`, or `jaxe`), and compute its `sha256`, `crc32`, and byte `size`.
3. Add the entry cleanly in `scripts/curate_catalog.py` with:
   - `name`, `id`, `platform`, `genre`, `developer`, `license`, `licenseEvidence` (exact `LICENSE` URL), `source`, immutable commit `url`, `sha256`, `crc32`, `size`, `core`, `players`, and `collections`.
4. Regenerate metadata and run verification:
   ```powershell
   python scripts/curate_catalog.py
   python -m unittest discover -s tests -v
   ```
5. If adding on an Android device, run `python scripts/device_audit.py` followed by `python scripts/generate_audits.py` to confirm `LaunchVerified` and `0 DuplicatePNGs`.

### B. Contributing Device Benchmarks (`compatibility_profiles.json`)
1. On your Android device, open **Device Center -> Run 60s Calibration** and tap **Export Profile JSON**.
2. Strip any local custom identifiers if desired (RetroVault already omits device serials and account data).
3. Submit a pull request referencing [Community Device Profiles](docs/COMMUNITY_PROFILES.md) so others know expected FPS, RAM, and thermal behavior on your SoC.

### C. Contributing Code (Kotlin, Python, JS/HTML)
1. Keep changes modular and strictly scoped to the module you are improving (`android/` uses GPL-3.0; host `scripts/`/`tests/`/`packaging/` use MIT).
2. Run all local verification checks before opening a pull request:
   ```powershell
   python -m compileall -q scripts tests packaging
   node --check frontend/app.js
   node --check frontend/offline.js
   python -m unittest discover -s tests -v
   python tests/browser_review.py
   python packaging/build.py
   ```
3. To build Android APKs locally, set `ANDROID_HOME`, stage assets via `python scripts/prepare_native.py --edition core` (or `complete`), and run Gradle in `android/`:
   ```powershell
   .\gradlew assembleCoreDebug assembleCompleteDebug
   ```
4. Never commit `.jks` keystores, `keystore.properties`, personal `RetroVault-Library/` ROMs, `.mp4` raw captures, device ADB serial numbers, or `local/` outputs.

---

## Reporting Bugs or Issues
- Open a GitHub Issue including your Android model, Android OS version, RetroVault edition (`Core` vs `Complete` vs debug), and exact command or `Game Doctor` output.
- Never attach private ROM files, keystore passwords, or personal backups to public issue threads.
