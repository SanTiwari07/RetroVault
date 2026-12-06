![RetroVault — Reconnect. Replay. Relive.](assets/banner.svg)

# RetroVault

Turn a spare Android phone into a USB-connected NES console. Pick a cartridge on the shelf, play on your monitor with a keyboard, and return to your saved game. Windows organizes the library and mirrors the display. Android runs the emulator.

![The RetroVault cartridge shelf with Nova the Squirrel selected, captured in the Windows browser review](screenshots/shelf-desktop.png)

## Why keep a phone for this?

A retired phone already has a processor, screen, speakers and controller support. RetroVault gives that hardware a specific job. Plug it into a Windows PC for the big screen, then keep the games and recovery files in an ordinary folder you control.

- **A shelf you can account for.** Every cartridge has an identity derived from its contents. Cartridge info shows the engine, size, origin and checksum. The two homebrew starters include developer and license information. Imports keep their original files.
- **A console built around the cable.** The launcher ties device selection, library sync, a phone-side dashboard, USB video and physical-keyboard forwarding into one action.
- **A way back into the game.** The shelf offers Resume for a compatible local state. Connected sessions also write versioned state copies to Windows. Recovery preserves conflicting versions.
- **A small, honest collection.** The starter shelf contains Super Tilt Bro. and Nova the Squirrel. Classic list numbers the cartridges actually present. Commercial childhood favorites belong in the library only when you supply a legally obtained copy.

## Start playing

1. On 64-bit Windows, extract the project to a writable folder. Connect an unlocked Android phone with Chrome and USB debugging enabled. Approve the computer on the phone.
2. Double-click **Setup.bat**. The first run fetches hash-pinned dependencies, builds the library and requests a short NES rendering test in Android Chrome.
3. Open **RetroVault — Play**. Select a game with the mouse, or press Tab and Enter. **Esc** returns to the shelf. **Alt+F4** closes the mirror.

Arrow keys move, **Z / X** are A / B, **Enter / Shift** are Start / Select, and **F5 / F8** save and restore. Controls includes a WASD preset. The game view has touch buttons. Gamepad hardware support needs device testing.

**ImportGames.bat** accepts an iNES cartridge or a ZIP containing one supported cartridge. **RetroVault — Games** opens the library. **Settings.bat** selects the library directory, monitor, screen-off preference and sound output.

## How a session runs

```mermaid
flowchart LR
  L[Windows cartridge library] --> S[Loopback file service]
  S -->|Authorized ADB USB reverse| D[Android Chrome dashboard]
  D --> E[JSNES on phone]
  E -->|Video via scrcpy| M[Windows monitor]
  K[Keyboard and mouse] -->|scrcpy UHID| D
  D -->|Versioned save copies| L
```

## Compatibility and verification

The first phone trial ran both starters on a Xiaomi M2101K6I with Android 13. USB fullscreen video and keyboard chords worked. Android rejected scrcpy audio capture on this device, so the default keeps audio on the phone. The redesigned shelf has separate desktop review evidence. Retesting that revision on hardware is pending.

| Mode | Evidence |
| --- | --- |
| Windows USB console | Earlier phone trial passed game launch, switching, input and save-state tests |
| Offline handheld | Earlier trial reloaded the cached dashboard and launched a game with the USB file tunnel removed |
| Direct HDMI, wireless, multiplayer | Hardware validation pending |
| Other console families | Outside the current NES implementation |

## Documentation

[Installation](docs/INSTALLATION.md) · [User guide](docs/USER_GUIDE.md) · [Recovery and troubleshooting](docs/TROUBLESHOOTING.md) · [Test report](docs/TEST_REPORT.md) · [Device compatibility](docs/COMPATIBILITY_MATRIX.md)

[Product direction](docs/PRODUCT.md) · [Architecture](docs/ARCHITECTURE.md) · [Dependency evaluation](docs/DEPENDENCY_EVALUATION.md) · [Research](docs/RESEARCH.md) · [Legal game sourcing](docs/LEGAL.md)

The next milestone is a fresh-device install and a hardware pass on this shelf, followed by controller and audio coverage. Additional consoles require a compatible engine, a licensed test cartridge and save-state evidence.

## Contributing and license

Use temporary libraries for tests and keep device reports private. See [Contributing](CONTRIBUTING.md) and [Security](SECURITY.md). The project code uses the [MIT license](LICENSE). Upstream software and games retain their [own licenses](THIRD_PARTY_NOTICES.md).
