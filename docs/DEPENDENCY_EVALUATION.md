# Dependency decisions

| Component | Role and decision | Limits and licensing |
| --- | --- | --- |
| JSNES 3.1.0 | Selected NES engine in Android Chrome. USB local service and cache make the dashboard available without a cloud account | Apache 2.0. Browser CPU speed, storage quotas, supported mappers and Web Audio govern compatibility |
| scrcpy 5.0.1 | Selected Windows x64 video and HID bridge; SHA-256 pinned from upstream release | Apache 2.0 with separate bundled components. Audio and capture vary by Android implementation |
| ADB | Supplied in scrcpy distribution. Enforces authorization and single-target selection | USB debugging and a trusted computer are required |
| Python 3.12.10 embedded | Pinned prebuilt Windows host runtime with standard library | PSF license. Windows x64. No Python developer installation required |
| RetroArch 1.22.2 + FCEUmm | Evaluated ARM64 native NES path | GPL-family upstream terms. Target phone's package verifier rejected the APK. Native path excluded from setup |
| Pegasus weekly 2024w38 | Evaluated frontend and QML themes | GPL-licensed separate application. Additional install, launch configuration and storage grants |
| Lemuroid 1.17.0 | Evaluated native multi-system frontend | GPL-family and separate core licenses. Native install remains device-dependent |

Chrome is a pre-existing platform dependency and is never redistributed. Other Chromium browsers require separate integration testing. RAM floors for older Android devices have not been benchmarked. Release inputs and checksums are recorded in the dependency manifest. The engine archive and starter cartridges are downloaded once and reused on matching hashes.
