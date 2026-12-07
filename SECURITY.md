# Security and privacy

Report security issues privately to the maintainer using GitHub's private security reporting if enabled. Omit device serial numbers, personal identifiers, credentials, BIOS files, and personally owned ROMs from public issues or pull requests.

## Security Architecture
- **Offline-first operation:** RetroVault does not require internet access, user accounts, or cloud telemetry.
- **Authenticated PhonePad LAN transport:** `PhonePad` (`PhonePad.kt`) binds strictly to the selected private Wi-Fi/hotspot IPv4 interface (`wlan`/`ap`/`swlan`/`eth`), enforces a 2-minute ephemeral 6-digit PIN, locks out after 8 failed pairing attempts, validates `Origin`/`Host` headers, assigns short-lived WebSocket tokens for up to 4 seats, and releases all held buttons on disconnect. Never expose PhonePad ports or ADB to the public internet.
- **USB ADB bridge:** `Setup.bat` and `Play.bat` target one explicitly authorized ADB device serial in memory and pass `--no-clipboard-autosync` to `scrcpy`. Revoke USB debugging trust on Android when retiring a setup.
- **Checksum-verified staging:** Every bundled cartridge, Libretro core `.so`, and Windows dependency binary is pinned by SHA-256 checksum. User SAF imports are verified before staging inside app-private storage (`cacheDir/roms`).
- **Thermal & battery safety:** `ThermalGuard` monitors Android `ThermalStatus`, `getThermalHeadroom()`, and `BatteryManager` temperature, dropping shaders and warning at `>=42°C`. Never stress-test a physically damaged or swollen battery.
