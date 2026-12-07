# Verification Record (v0.2.0)

All hardware tests below ran directly on the connected **Xiaomi M2101K6I** (Redmi Note 10 Pro Max, Android 13 SDK 33, Snapdragon `SM7150`, Adreno 618 OpenGL ES 3.2, Vulkan 4198400, 5,569 MiB RAM, `displays=1`) paired with the Windows 11 64-bit host toolchain.

| Result | Check | Measured Evidence |
|---|---|---|
| PASS | Full 205-game native launch audit (`device_audit.py`) | **205 / 205** titles rendered >200 frames across 9 consoles (`CHIP-8` 78, `GB` 41, `GBC` 33, `GBA` 27, `NES` 14, `Genesis` 6, `Atari2600` 3, `SMS` 2, `SNES` 1); overall median P50 `16.69 ms`, median P99 `18.31 ms` (range `17.32–20.96 ms`), battery `34.8–37.6 °C`, `Thermal Status: 0` |
| PASS | 100% authentic game artwork (`generate_audits.py`) | **205 / 205** active-viewport `PixelCopy` PNG captures validated via Pillow, `0` blank or duplicate PNGs, all `205` bundled inside APK `assets/art/` |
| PASS | 60-second calibration benchmark (`device_e2e.py --calibrate`) | `Super Tilt Bro.` (`NES`, `fceumm`): `3599` samples, **60.10 FPS**, P50 `16.64 ms`, P95 `16.82 ms`, P99 `17.44 ms`, grade **`Excellent`**, battery `36.6 °C` |
| PASS | Live `PhonePad` Wi-Fi WebSocket pairing (`device_e2e.py`) | Paired `http://192.168.1.3:<port>/pair` + PIN -> `HTTP/1.1 101 Web Socket Protocol Handshake` (`TooTallNate Java-WebSocket`), assigned `player 1`, 10-round ping RTT **7.59 ms avg** (`5.03 ms` min, `16.71 ms` max), simultaneous D-pad Right + Button A chord sent cleanly |
| PASS | Multi-console gameplay + `F5`/`F8` + `F11` HUD (`device_e2e.py`) | Verified live input injection and save/restore (`state-v1`, plus `battery.sav` on GB/GBC/GBA/CHIP-8) across all 9 consoles; `KEYCODE_F11` toggled gameplay HUD (`phone-gameplay-nes.png`) |
| PASS | Redesigned console UI & offline FTS4 search | Captured real device screenshots (`phone-{home,library,classics,phonepad,device,settings,details,search,gameplay-nes}.png`); SQLite `FTS4` query `space` returned 6 description/title matches including `Galaxy Patrol` and `Europa rescue!` |
| PASS | Windows tooling & packaging | `console.py doctor`, `profile`, `sync`, `backup --games`, `packaging/build.py`, `windows.ps1` AST parse (`0` errors) |
| PASS | Automated desktop & browser suites | `python -m unittest discover -s tests -v` (`10/10`), `python tests/browser_review.py` (`PASS`) |
| LIMITATION | PC audio forwarding via `scrcpy` | Disabled by Android 13 / MIUI capture policy on `M2101K6I`; phone speakers remain the reliable audio output |
| LIMITATION | Native DisplayPort Alt Mode | Hardware absent on `M2101K6I` (`displays=1`); `scrcpy` USB monitor mirroring is used instead |
| NOT TESTED | Interactive Android SAF picker / physical Bluetooth controller / sustained thermal soak | Requires manual user SAF folder dialog interaction, physical gamepad hardware, and multi-hour session profiling |

## Running Verification Locally

- Unit tests: `python -m unittest discover -s tests -v`
- Desktop browser UI review: `python tests/browser_review.py`
- Full-device E2E + PhonePad + screenshot refresh (requires connected unlocked phone): `python tests/device_e2e.py` (add `--calibrate` for 60s frame-time calibration)
- Per-game audit & artwork CSV regeneration: `python scripts/device_audit.py` then `python scripts/generate_audits.py`
