# Compatibility matrix

| Environment | Result |
| --- | --- |
| Windows 11 x64, Android 13, ARM64 Xiaomi M2101K6I | Initial NES phone engine, USB video, keyboard chord, mouse selection, offline cached start and state restore passed |
| Windows desktop browser, redesigned shelf | Automated play, save, restore, search, favorites, dialogs and narrow/landscape layout checks passed |
| Windows 10 x64 | Intended host, validation pending |
| Old Android browser / low-memory phone | Unknown. Setup rendering test required |
| External dock, DisplayPort Alt Mode, TV or DeX | Hardware-dependent; untested |
| Physical controllers, two-player game, wireless ADB | Untested |
| SNES, GBA, N64, PS1, PSP and other non-NES systems | Unsupported in this edition |

A shared storage folder for a console does not imply a working emulator. Imported NES mapper compatibility depends on JSNES. A successful header check confirms file structure only.
