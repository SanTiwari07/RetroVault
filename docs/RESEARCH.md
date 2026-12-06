# Engineering research

- [RetroArch](https://github.com/libretro/RetroArch) and [Libretro](https://docs.libretro.com/) support external cores, unified mappings and playlists. Android builds are architecture-specific. Core files require a supported install or sideload flow.
- [Pegasus](https://pegasus-frontend.org/docs/) supports themed collections, metadata and Android launch commands. A separate frontend would add an APK and storage configuration to this device.
- [Lemuroid](https://github.com/Swordfish90/Lemuroid) provides an integrated Android library. The inspected stable release was 1.17.0. It remains a possible future native route.
- [scrcpy](https://github.com/Genymobile/scrcpy) supplies USB video and UHID input. SDK injection and AOA have different device requirements. The measured phone accepted UHID and rejected audio capture.
- [Android Platform Tools](https://developer.android.com/tools/releases/platform-tools) supply ADB. The verified upstream scrcpy Windows bundle contains its own ADB executable.
- [Android storage access](https://developer.android.com/training/data-storage/shared/documents-files) requires user selection for SAF access. Shared storage through ADB and browser-origin storage serve different roles.
- [Android USB host](https://developer.android.com/develop/connectivity/usb/host), [external displays](https://developer.android.com/reference/android/hardware/display/DisplayManager) and [Samsung DeX](https://developer.samsung.com/samsung-dex/how-it-works.html) depend on the physical device and accessories. A USB-C connector alone does not establish DisplayPort support.
- [Android controller input](https://developer.android.com/games/sdk/game-controller/controller-input) depends on the input device's mappings. [Thermal status](https://developer.android.com/reference/android/os/PowerManager#getCurrentThermalStatus()) indicates throttling risk. Battery temperature is a separate reading.
- [Libretro Content](https://github.com/libretro/libretro-content) is a distribution source. Individual game rights are checked with their developers. Regional variants count as separate binaries and are excluded from the starter count.
- [JSNES](https://github.com/bfirsh/jsnes) provides the NES CPU, video and audio engine, browser input handling and state serialization. Emulator state is version-specific.
- [Libretro Database](https://github.com/libretro/libretro-database) is a candidate for future offline metadata enrichment. The current catalog records only reviewed title-level facts.
