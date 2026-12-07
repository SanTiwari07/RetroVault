<div align="center">

![RetroVault banner](assets/banner.svg)

# RetroVault

**Give the phone in your drawer a second life as a retro console.**

[Download v0.3.0](https://github.com/SanTiwari07/RetroVault/releases/tag/v0.3.0) · [Pick a game](#pick-your-first-game) · [Connect a controller](#bring-a-second-player) · [Set up with AI](#set-up-with-ai)

[![Verify RetroVault](https://github.com/SanTiwari07/RetroVault/actions/workflows/verify.yml/badge.svg)](https://github.com/SanTiwari07/RetroVault/actions/workflows/verify.yml)

![RetroVault running on a Redmi Note 10 Pro Max](assets/demo.gif)

</div>

The Android phone runs the games. Play on its touchscreen, plug it into a Windows PC to use the monitor and keyboard, or hand a friend a second phone to use as a controller. Once installed, the starter library works offline.

## Pick your first game

Open a cartridge below for a game to try in the Complete edition.

<details>
<summary><b>I want a two-player duel</b></summary>

Search the NES shelf for **Super Tilt Bro.** Pick an arena and try to knock your rival off the platform. Have a spare phone? Pair it before starting the match.

[Connect Player 2](#bring-a-second-player)

</details>

<details>
<summary><b>Give me a puzzle for the bus ride</b></summary>

Open **2048gb** on the Game Boy shelf. Slide the numbered tiles with the D-pad and combine matching pairs. The first few moves are easy. Keeping a corner free takes practice.

[See the handheld controls](screenshots/phone-touchpad-nes.png)

</details>

<details>
<summary><b>Show me what the PlayStation core can do</b></summary>

Try **Tetrade PSX**, a competitive falling-block puzzle game. It is the PlayStation starter in the Complete edition. Use quick save before a tricky board and try a different placement.

[See the PS1 game running on the Redmi](screenshots/phone-gameplay-ps1.png)

</details>

## Choose your setup

| What you have | Where to start |
| --- | --- |
| An Android phone and an empty game shelf | [Complete APK, 99.11 MiB](https://github.com/SanTiwari07/RetroVault/releases/download/v0.3.0/RetroVault-v0.3.0-Complete-release.apk) includes 250 games across 10 platforms. Install it, open the library, pick a title and tap **Play**. |
| A 64-bit ARM Android phone and your own ROM folder | [Core APK, 6.60 MiB](https://github.com/SanTiwari07/RetroVault/releases/download/v0.3.0/RetroVault-v0.3.0-Core-arm64-release.apk) includes nine starters and the same console engines. Use **Settings → Import Game Folder** to add your cartridges. |
| A Windows PC, a monitor and a USB data cable | [Windows portable ZIP](https://github.com/SanTiwari07/RetroVault/releases/download/v0.3.0/RetroVault-v0.3.0-Windows.zip) includes the one-click launchers. Expand the USB walkthrough below. |

<details>
<summary><b>Play on a Windows monitor</b></summary>

1. Extract the ZIP on a 64-bit Windows 10 or 11 PC.
2. Enable **USB debugging** on the phone, connect the cable and approve the computer on the phone.
3. Double-click **Setup.bat**. On a Xiaomi phone, approve **Install via USB** if prompted.
4. Double-click **Play.bat**. Select a cartridge with the mouse or keyboard. Audio stays on the phone by default.

| Action | Keys |
| --- | --- |
| Move | Arrow keys, or enable WASD in settings |
| A / B | Z / X |
| X / Y and L / R | A / S and Q / E |
| Start / Select | Enter / Shift |
| Quick save / load | F5 / F8 |
| In-game HUD / mirror fullscreen | F11 / Left Alt + F |

[USB troubleshooting](docs/TROUBLESHOOTING.md)

</details>

### Bring a second player

1. Put the host and controller phone on the same Wi-Fi network or hotspot.
2. Open **PhonePad** on the host. Scan its QR code with the other phone and enter the six-digit PIN in the browser.
3. Choose a controller layout. Check that the player appears on the host, then launch a multiplayer game. PhonePad accepts up to four controllers. Each game determines how many can play.

[View the pairing screen](screenshots/phone-phonepad.png)

<details>
<summary><b>Where are Mario, Contra and the 999-in-1 classics?</b></summary>

The collections include 150 reference entries for finding childhood favorites. A card marked **AWAITING LEGAL IMPORT** needs your own legally obtained game file. Tap the card to select a folder on Android, or copy the file into `RetroVault-Library/Imports/` on Windows and run **ImportGames.bat**.

[Browse the classics screen](screenshots/phone-classics.png) · [Game sourcing guide](docs/LEGAL.md)

</details>

## Set up with AI

Open Claude Code, Codex, Cursor or another assistant with terminal access on your PC. Copy this prompt into a session where it can use your RetroVault folder.

```text
Help me play my first RetroVault game on my Windows PC using my Android phone.
Use the official SanTiwari07/RetroVault repository and v0.3.0 release.

Ask whether I want the 250-game Complete edition or the smaller arm64 Core
edition for my own ROMs. Check the phone's ABI and available storage.
Verify the download against its matching release SHA-256 file.
Preserve my installed games and saves when updating.

Walk me through any USB approval that must happen on the phone. Run Setup.bat,
then Play.bat. Help me launch one starter game, move, save and reload it.
If I have a second phone, guide me through PhonePad pairing on my local Wi-Fi.
Tell me which checks passed and where my games and backups are stored.
```

## Explore the console

Select a screenshot to open the full-size capture.

| [![Android game shelf](screenshots/phone-home.png)](screenshots/phone-home.png) | [![NES game with touch controls](screenshots/phone-touchpad-nes.png)](screenshots/phone-touchpad-nes.png) |
| --- | --- |
| **Home** · Resume a session or browse a console. | **Handheld** · Use the D-pad and action buttons together. |
| [![PS1 gameplay](screenshots/phone-gameplay-ps1.png)](screenshots/phone-gameplay-ps1.png) | [![PhonePad pairing screen](screenshots/phone-phonepad.png)](screenshots/phone-phonepad.png) |
| **PlayStation** · Open the HUD for save and load. | **PhonePad** · See connected players and round-trip latency. |

<details>
<summary><b>Which consoles and file types can I play?</b></summary>

| Platform | Libretro Core | Starter Games | Verified Containers & Saves |
|---|---|---|---|
| **NES** | `fceumm` | 37 | `.nes` (`state-v1`, `.sav`) |
| **Game Boy** | `mgba` | 41 | `.gb` (`state-v1`, `battery.sav`) |
| **Game Boy Color** | `mgba` | 33 | `.gbc` (`state-v1`, `battery.sav`) |
| **Game Boy Advance** | `mgba` | 35 | `.gba` (`state-v1`, `battery.sav`) |
| **CHIP-8 / XO-CHIP** | `jaxe` | 78 *(separate collection)* | `.ch8` (`state-v1`, `battery.sav`) |
| **Sega Genesis** | `picodrive` | 11 | `.md`, `.gen`, `.bin` (`state-v1`) |
| **Sega Master System** | `picodrive` | 8 | `.sms` (`state-v1`) |
| **Atari 2600** | `stella2014` | 4 | `.a26` (`state-v1`) |
| **SNES** | `snes9x2010` | 2 | `.sfc`, `.smc` (`state-v1`) |
| **PlayStation 1** | `pcsx_rearmed` | 1 | `.pbp`, `.chd`, `.cue` (`state-v1`, `battery.sav`, `pcsx-card2.mcd`) |

</details>

<details>
<summary><b>What was tested on the Redmi Note 10 Pro Max?</b></summary>

On the Android 13 test phone, all **250 cartridges booted and rendered**. The artwork audit found a game-specific image for every title. A separate 60-second calibration measured **60.11 FPS**. The eight-minute soak test rotated through NES, SNES, Genesis and PS1 with zero crashes.

Four simultaneous WebSocket clients measured **4.43 to 6.42 ms** average round-trip latency. Physical four-handset play and Bluetooth/OTG gamepads still need testing. The Redmi uses USB mirroring through Windows for monitor output and keeps audio on the phone.

[Device test report](docs/TEST_REPORT.md) · [Compatibility matrix](docs/COMPATIBILITY_MATRIX.md)

</details>

<details>
<summary><b>What runs on the phone, and what runs on the PC?</b></summary>

```mermaid
flowchart LR
    Pad["PhonePad browser controller"] -->|Local Wi-Fi input| Phone["Android phone: LibretroDroid and game cores"]
    ROM["Selected ROM folder"] -->|Verified staging cache| Phone
    Phone -->|USB video via scrcpy| PC["Windows monitor"]
    PC -->|Keyboard and mouse via USB| Phone
```

[Architecture](docs/ARCHITECTURE.md) · [Installation guide](docs/INSTALLATION.md) · [User guide](docs/USER_GUIDE.md)

</details>

## About the author

I'm **Sanskar Tiwari**, a developer in India. I built RetroVault because I wanted the feeling of browsing a childhood 999-in-1 cartridge again. The console I wanted to build was already in my drawer.

[GitHub](https://github.com/SanTiwari07) · [Personal site](https://santiwari07.qzz.io/)

Tried RetroVault on a different phone? Share its device profile so the next person with that model can see what to expect. [Contribute a device profile](docs/COMMUNITY_PROFILES.md) · [Other ways to contribute](CONTRIBUTING.md)

**Topics** · `retro-gaming` · `android` · `emulator` · `libretro` · `libretrodroid` · `scrcpy` · `nes` · `playstation` · `multiplayer` · `gamepad` · `offline-first` · `kotlin` · `python` · `open-source`

The Windows tools use the MIT license. The native Android host uses GPL-3.0. Individual games, cores and artwork carry their own terms. [MIT license](LICENSE) · [Android license](android/LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Security and privacy](SECURITY.md)
