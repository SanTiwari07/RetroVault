# User Guide

## Playing on Your Monitor (`Play.bat`)
Double-click **RetroVault — Play** (or `Play.bat`). RetroVault automatically launches on the phone and opens a fullscreen `scrcpy` window on your selected Windows monitor with keyboard and mouse forwarding (`--keyboard=uhid`, `--mouse=uhid`).

### Default Controls
| Key | Action |
|---|---|
| Arrow keys (or WASD in Settings) | D-Pad Movement |
| `Z` / `X` | Action A / Action B |
| `A` / `S` | X / Y (SNES / Gamepad) |
| `Q` / `E` | L / R Shoulder Buttons (SNES / GBA) |
| `Enter` | Start |
| `Shift` | Select |
| `F5` / `F8` | Save State / Load State |
| `F11` | Toggle In-Game HUD / Fullscreen |
| `Esc` | Exit Game / Return to Console |

> **Tip:** Press `Left Alt` or `Win` if `scrcpy` mouse capture is active and you want to release the Windows cursor.

## PhonePad Wireless Controllers
1. Open the **PhonePad** tab in RetroVault on your phone or monitor.
2. Make sure the host phone is connected to Wi-Fi or has a local mobile hotspot active.
3. Scan the displayed **QR code** with up to four spare smartphones (no app installation needed on controller phones) and enter the **6-digit PIN**.
4. Each phone automatically binds to Player 1–4 with tactile vibration (`navigator.vibrate`), layout presets (`Standard`, `Left-handed`, `Full keypad`), and live RTT latency telemetry.

## Importing Games & Managing Saves
- **From Windows:** Run `ImportGames.bat` and select `.nes`, `.sfc`, `.smc`, `.md`, `.gen`, `.sms`, `.a26`, `.gb`, `.gbc`, `.gba`, `.ch8`, or single-ROM `.zip` archives. Originals remain untouched; files are SHA-256 indexed under `RetroVault-Library/Games/<System>/` and synced on next launch.
- **From Phone (SAF):** Open **Settings -> Import a game folder** and pick any folder on internal storage or SD card. Active ROMs stage automatically into RetroVault's verified POSIX cache.
- **Backups & Gaming Passport:** Use `Backup.bat` / `Restore.bat` on Windows, or **Settings -> Export / Restore Gaming Passport (`.rvpassport`)** on Android to move saves, favorites, and settings between devices safely.
