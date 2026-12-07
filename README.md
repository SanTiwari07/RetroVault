[![RetroVault. A retro console for the phone in your drawer. Nova the Squirrel running on Android with touch controls.](assets/readme-cover.png)](#quick-start)

<p align="center">
  <strong><a href="https://github.com/SanTiwari07/RetroVault/releases/download/v0.3.0/RetroVault-v0.3.0-Complete-release.apk">Download for Android</a></strong>
  &nbsp; · &nbsp; <a href="https://github.com/SanTiwari07/RetroVault/releases/download/v0.3.0/RetroVault-v0.3.0-Windows.zip">Windows launcher</a>
  &nbsp; · &nbsp; <a href="assets/demo.gif">Watch the demo</a>
  &nbsp; · &nbsp; <a href="docs/INSTALLATION.md">Documentation</a>
</p>

**RetroVault turns a spare Android phone into an offline game console.** Open a cartridge and play on the touchscreen. Plug the phone into a Windows PC and the same game appears on your monitor. For a two-player match, a friend can scan a QR code and use their phone as the second controller.

The Complete edition includes **250 games across 10 platforms**. The phone runs the emulator in all three setups. No root required.

## Quick start

**On Android**, install the [Complete APK](https://github.com/SanTiwari07/RetroVault/releases/download/v0.3.0/RetroVault-v0.3.0-Complete-release.apk) (99.11 MiB). Open the NES shelf, choose **Nova the Squirrel**, tap **Play**, then press **Start** on the touch pad. After installation you can play offline.

**On Windows**, extract the [portable ZIP](https://github.com/SanTiwari07/RetroVault/releases/download/v0.3.0/RetroVault-v0.3.0-Windows.zip). Connect the phone with a USB data cable, enable USB debugging, and approve the computer on the phone. Run **Setup.bat** once, then **Play.bat** whenever you want to play. Use the arrow keys to move, **Z / X** for A / B, and **F5 / F8** to save and load.

<details>
<summary><strong>Already have a ROM library?</strong></summary>

The [Core APK](https://github.com/SanTiwari07/RetroVault/releases/download/v0.3.0/RetroVault-v0.3.0-Core-arm64-release.apk) is 6.60 MiB and includes nine starters for 64-bit ARM phones. Choose **Settings → Import Game Folder** and select your folder. On Windows, put your files in `RetroVault-Library/Imports/` and run **ImportGames.bat**.

Looking for Mario, Contra or Battle City? The childhood collections index those titles. Cards marked **AWAITING LEGAL IMPORT** become playable when you supply a compatible, legally obtained copy.

[Supported formats](#inside-the-vault) · [Game sourcing](docs/LEGAL.md) · [Release checksums](https://github.com/SanTiwari07/RetroVault/releases/tag/v0.3.0)

</details>

<details>
<summary><strong>Set it up with Claude Code, Codex or another AI assistant</strong></summary>

Copy this into a terminal-enabled assistant on your Windows PC.

```text
Set up RetroVault from https://github.com/SanTiwari07/RetroVault.
I want my Android phone to run the games and my PC to display them.

Read the installation guide. Check the connected phone's ABI and storage.
Help me choose Complete (250 games) or Core (arm64, nine starters).
Verify the APK against its release checksum and preserve my saves.
Run Setup.bat and Play.bat. Tell me when the phone needs my approval.
Help me start one game, move, save, and load it. Report what you verified.
```

</details>

## Hand a friend Player 2

| On the host phone | On your friend's phone |
| --- | --- |
| Open **PhonePad** and show the QR code. | Join the same Wi-Fi network or hotspot, scan the code, then enter the six-digit PIN. |
| Look for the new player in the roster. Launch **Super Tilt Bro.** on the NES shelf for a duel. | Keep the browser open. The D-pad and buttons send input directly to the host over the local network. |

PhonePad has four controller slots. The game determines the player count.

[![The host's PhonePad pairing screen on the Redmi](screenshots/phone-phonepad.png)](screenshots/phone-phonepad.png)

## Inside the vault

| [![RetroVault cartridge library](screenshots/phone-library.png)](screenshots/phone-library.png) | [![PlayStation gameplay on the Redmi](screenshots/phone-gameplay-ps1.png)](screenshots/phone-gameplay-ps1.png) |
| --- | --- |
| **Browse the shelf.** Pick a platform, inspect a cartridge, or return to a recent game. | **Try Tetrade PSX.** The PlayStation starter is a competitive falling-block puzzle game. |

<details>
<summary><strong>Explore all 10 platforms, game counts and file formats</strong></summary>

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

[Full game catalog](library/native-catalog.json) · [Artwork provenance](library/artwork-sources.json)

</details>

## Tested on a real phone

On a **Redmi Note 10 Pro Max running Android 13**, all 250 bundled cartridges booted and rendered. A separate eight-minute session switched between NES, SNES, Genesis and PlayStation with zero crashes. USB mirroring on this device keeps audio on the phone.

The PhonePad test connected four simultaneous WebSocket clients and measured average round-trip times of **4.43 to 6.42 ms**. A session with four physical controller phones is still unverified. [Device test report](docs/TEST_REPORT.md) · [Compatibility matrix](docs/COMPATIBILITY_MATRIX.md)

## Behind the project

I'm **Sanskar Tiwari**, a developer in India. I missed flipping through the menus on childhood 999-in-1 cartridges. RetroVault started with a simpler question: could the spare phone in my drawer give me that experience again? [GitHub](https://github.com/SanTiwari07) · [Personal site](https://santiwari07.qzz.io/)

**Have a different phone?** A [device profile](docs/COMMUNITY_PROFILES.md) helps the next person with that model decide what to try. To contribute a game, a fix or a controller layout, start with the [contributor guide](CONTRIBUTING.md). Developers can follow a cartridge from storage to the emulator in the [architecture guide](docs/ARCHITECTURE.md).

[Windows tools (MIT)](LICENSE) · [Android host (GPL-3.0)](android/LICENSE) · [Game and dependency credits](THIRD_PARTY_NOTICES.md) · [Security](SECURITY.md)

Cover game: [Nova the Squirrel by NovaSquirrel](https://github.com/NovaSquirrel/NovaTheSquirrel). Captured in RetroVault on Android.

**Topics** · `retro-gaming` · `android` · `libretro` · `scrcpy` · `multiplayer` · `offline-first` · `kotlin` · `python`
