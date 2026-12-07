# Product Direction

RetroVault is a **zero-root, hardware-aware, multi-phone retro gaming console** designed to rescue forgotten Android smartphones from drawers without requiring new dedicated gaming hardware.

## Core Differentiators

1. **PhonePad Local Wireless Controller Mesh:** Any spare smartphone on the same Wi-Fi or mobile hotspot scans the host QR code and connects as Player 1–4 in a mobile browser—no extra controller hardware, no second app install, and no root `uinput` hacks.
2. **Hardware Intelligence Engine & ThermalGuard:** Automatically detects SoC, ABI, RAM, GLES/Vulkan, display paths, battery temperature, and `PowerManager.getThermalHeadroom()`. Offers a 60-second frame-time calibration (`P50`/`P95`/`P99`) and drops optional CRT shaders or warns at `>=42°C`.
3. **Turnkey Legal Multi-Console Starter Vault & SAF Staging:** Bundles 200+ license-audited open-source/homebrew games across NES, SNES, Sega Genesis, Sega Master System, Atari 2600, Game Boy, GBC, GBA, and CHIP-8 with authentic framebuffer artwork, offline FTS4 childhood memory search, and SHA-256 POSIX ROM staging.

## Honest Boundaries
- RetroVault never ships unauthorized copyrighted commercial ROMs or proprietary publisher box art. Users import legally owned files via `ImportGames.bat` or Android SAF.
- Software cannot enable wired HDMI on smartphones lacking DisplayPort Alt Mode hardware; USB `scrcpy` bridging to a Windows monitor fills that gap cleanly.
