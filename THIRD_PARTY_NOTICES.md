# Third-Party Notices and Licensing

RetroVault combines MIT-licensed host tooling with a GPL-3.0 Android native console application.

- **Windows host scripts, packaging, tests & web fallback (`scripts/`, `frontend/`, `tests/`, `packaging/`):** [MIT License](LICENSE).
- **Android console host (`android/` & distributed `RetroVault` APKs):** **GNU General Public License v3.0 (GPL-3.0)**, required by linking [LibretroDroid](https://github.com/Swordfish90/LibretroDroid) and Libretro cores. Modifications to LibretroDroid are tracked in `android/patches/libretrodroid-audio.patch`.

## Upstream Dependencies

| Component | License | Upstream Source |
|---|---|---|
| LibretroDroid 0.13.2 (with `libretrodroid-audio.patch`) | GPL-3.0 | https://github.com/Swordfish90/LibretroDroid |
| FCEUmm Libretro Core (NES) | GPL-2.0 | https://github.com/libretro/libretro-fceumm |
| mGBA Libretro Core (GB / GBC / GBA) | MPL-2.0 | https://github.com/mgba-emu/mgba |
| JAXE Libretro Core (CHIP-8 / XO-CHIP) | MIT / GPL-compatible | https://buildbot.libretro.com/ |
| Snes9x 2010 Libretro Core (SNES) | Non-commercial / Snes9x | https://github.com/libretro/snes9x2010 |
| PicoDrive Libretro Core (Genesis / SMS) | MAME-like / GPL | https://github.com/irixxxx/picodrive |
| Stella 2014 Libretro Core (Atari 2600) | GPL-2.0 | https://github.com/libretro/stella2014-libretro |
| PCSX-ReARMed Libretro Core (PlayStation 1) | GPL-2.0 | https://github.com/libretro/pcsx_rearmed |
| NanoHTTPD 2.3.1 | BSD-3-Clause | https://github.com/NanoHTTPD/nanohttpd |
| Java-WebSocket 1.6.0 | MIT | https://github.com/TooTallNate/Java-WebSocket |
| ZXing Core 3.5.3 | Apache-2.0 | https://github.com/zxing/zxing |
| scrcpy 5.0.1 (Windows bundle w/ ADB, SDL, FFmpeg) | Apache-2.0 | https://github.com/Genymobile/scrcpy |
| Embedded Python 3.12.10 | PSF License | https://docs.python.org/3/license.html |
| JSNES 3.1.0 (browser fallback) | MIT / Apache-2.0 | https://github.com/bfirsh/jsnes |

## Curated Open-Source & Homebrew Games and Artwork

All **250 Starter Vault entries** in `library/native-catalog.json` carry per-title developer attribution, verified open-source license identifiers (`MIT`, `GPL-2.0`, `GPL-3.0`, `LGPL-3.0`, `CC0-1.0`, `Zlib`, `MPL-2.0`, `CC-BY-4.0`, `CC-BY-SA-4.0`, `WTFPL-2.0`, `Unlicense`, `Artistic-2.0`), upstream source URLs, and `licenseEvidence` links. Artwork provenance and creator attributions live in `library/artwork-sources.json` and `development/ARTWORK_AUDIT.csv`. Full per-game metadata exports to `RetroVault-Library/Metadata/catalog_provenance.json` and appears in the Android Game Details dialog.
