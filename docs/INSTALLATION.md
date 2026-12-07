# Installation (v0.3.0)

## Requirements
- **Windows Host:** 64-bit Windows 10 or 11 (uses embedded Python 3.12.10 + `scrcpy 5.0.1` fetched & SHA-256 verified automatically by Setup).
- **Android Device:** Any Android 6.0+ (`minSdk 23`, `armeabi-v7a` or `arm64-v8a`) smartphone with **USB debugging** enabled (and **Install via USB** enabled on MIUI/Xiaomi devices).
- **USB Cable:** Data-capable USB cable connecting the phone to the Windows PC (only needed for Windows USB orchestration; standalone APKs install directly on-device too).

## Choosing Your Android Edition
- **`RetroVault-v0.3.0-Core-arm64-release.apk` (`6.50 MiB`):** Lightweight `arm64-v8a` host with 9 starter games, full 10-console native cores, `PhonePad`, `ThermalGuard`, and Android SAF / Windows ROM import support (ideal if you already maintain your own legal ROM folder).
- **`RetroVault-v0.3.0-Complete-release.apk` (`99.02 MiB`):** Standalone edition bundling all **250 open-licensed starter games** across 10 consoles with offline WebP cover/title art and `150` franchise/999-in-1 reference entries.

## First-Time Windows USB Setup
1. Unlock your Android phone, enable **Developer options -> USB debugging**, and approve this computer's RSA prompt. Disconnect extra ADB devices or emulators.
2. Double-click **`Setup.bat`**:
   - Downloads & SHA-256 verifies pinned `scrcpy 5.0.1` + ADB binaries.
   - Initializes `RetroVault-Library/` and Windows desktop shortcuts (`RetroVault — Play`, `Games`, `Import Games`, `Game Doctor`, `Backup`, `Settings`).
   - Installs/updates `org.retrovault.console` on the phone (approve MIUI's **Install via USB** dialog on-screen if prompted), syncs local imports & permitted covers, and checks device capabilities.
3. Double-click **`RetroVault — Play`** (`Play.bat`) to launch RetroVault on your monitor.

## Standalone / Offline Use
Once installed, RetroVault runs **100% offline** on the phone—including all bundled open-licensed games, offline FTS4 childhood search, Mario/Contra/999-in-1 auto-organization, `.rvpassport` backups, and `PhonePad` local Wi-Fi controller pairing.
