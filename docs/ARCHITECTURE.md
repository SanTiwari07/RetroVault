# Architecture

Windows batch entry points call Windows PowerShell and a hash-pinned embeddable Python distribution. Runtime code uses the standard library. The host indexes files by SHA-256 and pins one authorized ADB serial in memory per session.

The Windows library lives under the user's profile by default. Setup creates an ownership marker inside the project's Android shared-storage folder. Imports are copied into content-addressed NES files. A project JSON index holds titles and origin metadata. Only project-owned game paths are synchronized.

A loopback HTTP service exposes a closed list of dashboard assets, indexed cartridges and versioned saves. ADB maps the phone's loopback port to Windows. The Android browser runs JSNES, draws video and mixes audio. scrcpy mirrors that display and forwards physical HID input. The service worker caches the shelf and starter content for offline use. Clearing Android browser storage removes cached play data.

Save keys include the ROM hash and engine version. The phone keeps a local state and posts a separate immutable version to the host during connected sessions. Favorites and history create recoverable host snapshots. Restore extracts to a new directory and merges missing files only. A backup contains the host library settings and data folders selected by the backup routine. Machine-specific monitor options and access keys stay in the checkout's private local directory.

The native RetroArch experiment is recorded in the test report. The current installer uses the phone-browser route for all supported targets. This choice avoids native APK installation on the Xiaomi that rejected it.
