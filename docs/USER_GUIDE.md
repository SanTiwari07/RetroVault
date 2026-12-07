# User Guide (v0.3.0)

## Navigating Your RetroVault Console
- **Home:** Continue Playing hero card, **Curated Collections & Childhood Hubs** (`Mario Universe`, `Contra Collection`, `Childhood 999-in-1`, `Childhood Classics`, `Arcade Essentials`, `Tank Battles`, `Racing Legends`, `Multiplayer Essentials`, `CHIP-8 Collection`), console filters, Favorites, and **Surprise Me**.
- **Library:** Browse by curated collection, console, genre, or sort order (`A-Z`, `Recent`, `Console`, `Favorites`) with instant offline SQLite `FTS4` search.
- **Classics (`999-in-1` Menu):** Numbered retro cartridge launcher (`001..N`) prioritizing childhood console genres cleanly away from CHIP-8.
- **PhonePad:** Pair up to 4 spare phones over local Wi-Fi/hotspot via QR + 6-digit PIN, inspect active player slots, or **Kick** individual slots.
- **Device Center:** View real SoC/RAM/GPU/Display telemetry, run 60-second FPS calibration, inspect `Game Doctor` playable vs awaiting-import counts, and monitor `ThermalGuard`.

## Importing Legal Commercial Classics (Mario, Contra, 999-in-1) & PS1 Games
1. **On Android (SAF):** Open **Settings -> Import Game Folder (SAF)** and grant read access to your legally owned folder (`.nes`, `.sfc`, `.smc`, `.md`, `.gen`, `.bin`, `.sms`, `.a26`, `.gb`, `.gbc`, `.gba`, `.ch8`, and single-file `.pbp`/`.chd` PS1 discs up to 64 MiB).
2. **From Windows:** Run `ImportGames.bat` and pick any ROM file or single-ROM `.zip`.
3. **Auto-Organization:** Recognized filenames/aliases (e.g., `Super Mario Bros (USA).nes`, `Contra.nes`, `Battle City.nes`) automatically attach genre, player count, description, and collection hub tags.

## Playing on Your Monitor (`Play.bat`)
Double-click **RetroVault — Play** (`Play.bat`) to open `scrcpy` with `--keyboard=uhid`, `--mouse=uhid`, and `--shortcut-mod=lalt,lsuper`. Customize optional `local/settings.json` keys: `fullscreen` (`true`/`false`), `max_size` (`1280`), `bit_rate` (`8M`), `max_fps` (`60`), `orientation`, `x`/`y`, and `screen_off` (`true`/`false`).

| Key | Action |
|---|---|
| Arrow keys (or WASD toggle) | D-Pad Movement |
| `Z` / `X` / `A` / `S` | Face buttons A / B / X / Y |
| `Q` / `E` | Shoulder L / R |
| `Enter` / `Shift` | Start / Select |
| `F5` / `F8` | Quick Save State / Load State |
| `F11` / `Esc` | Toggle HUD Overlay / Exit Game |

> **Audio Note:** Some Android 13 ROMs (e.g. MIUI on `M2101K6I`) restrict USB `scrcpy` playback capture; use phone speakers, a 3.5mm cable, or Bluetooth audio.

## `PhonePad` Wireless Controllers
Open **PhonePad** on your host phone, connect controller phones to the same Wi-Fi/hotspot, scan the QR code, and enter the 6-digit PIN. Each controller phone chooses between **NES / Arcade**, **SNES / GBA (L/R)**, **Left-Handed**, and **Full 16-Key** layouts while displaying live RTT latency & connection quality.
