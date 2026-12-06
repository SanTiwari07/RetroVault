# Installation

Use a writable Windows x64 directory. Extract the complete archive before running its batch files. A data-capable USB cable, Android Chrome, USB debugging authorization and initial internet access are required. The current package uses Windows PowerShell 5.1 and downloads its own Python runtime.

1. Unlock the target phone, enable USB debugging in Developer options, and accept the computer's RSA prompt. Disconnect other ADB targets.
2. Run Setup.bat. It verifies pinned downloads, creates the local and phone libraries, profiles the handset and checks the starter game renderer. Keep Chrome visible during the rendering test.
3. Start Play.bat or the RetroVault — Play desktop shortcut. Enter fullscreen by starting a cartridge. Use Settings.bat to select a different Windows monitor.
4. Open RetroVault — Games to inspect the actual files. The default is the RetroVault-Library folder under your Windows user profile.

Setup supports repeated runs. After a dropped download, rerun Setup. A mismatching upstream hash stops installation. Windows security and script execution policies remain under your control.

The USB bridge uses port 18743 on loopback. Close a previous session before starting a new one. Wireless sessions, if manually paired through Android's authenticated wireless debugging, require exactly one connected ADB target. Disconnect and turn off wireless debugging afterward.
