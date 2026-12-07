# Installation

## Requirements
- **Windows Host:** 64-bit Windows 10 or 11 (uses embedded Python 3.12.10 + `scrcpy 5.0.1` fetched & SHA-256 verified automatically by Setup).
- **Android Device:** Any Android 6.0+ (`minSdk 23`, `armeabi-v7a` or `arm64-v8a`) smartphone with **USB debugging** enabled (plus **Install via USB** enabled on MIUI/Xiaomi devices if prompted).
- **USB Cable:** Data-capable USB cable connecting the phone to the Windows PC.

## First-Time Setup
1. Unlock your Android phone, enable **Developer options -> USB debugging**, and approve the computer's RSA prompt. Disconnect any extra ADB devices or emulators.
2. Double-click **`Setup.bat`**.
   - Verifies pinned `scrcpy 5.0.1` + ADB binaries.
   - Creates `RetroVault-Library/` and Windows desktop shortcuts (`RetroVault — Play`, `Games`, `Import Games`, `Game Doctor`, `Backup`, `Settings`).
   - Installs/updates `org.retrovault.console` (`RetroVault` native APK) onto the phone, syncs desktop imports, and verifies device capabilities.
3. Double-click **`RetroVault — Play`** (or `Play.bat`) to launch RetroVault fullscreen on your monitor.

## Standalone / Offline Use
Once installed, RetroVault runs **100% offline** on the phone—including all 200+ bundled legal games, offline FTS4 childhood memory search, `ThermalGuard`, `.rvpassport` save export, and `PhonePad` local Wi-Fi/hotspot controller pairing.
