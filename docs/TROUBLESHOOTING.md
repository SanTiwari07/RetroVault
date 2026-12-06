# Troubleshooting

| Symptom | Recovery |
| --- | --- |
| Unauthorized or missing phone | Unlock normally, connect a data cable and approve the RSA prompt. Run GameDoctor.bat |
| Multiple targets | Disconnect the other device or emulator. Retry |
| APK install rejected | The current phone-browser edition uses Chrome and needs no RetroArch installation |
| Audio forwarding fails | Select phone output in Settings. The Xiaomi test device rejected Android audio capture |
| Mirror window closes | Check the USB connection and the private mirror report, then rerun Play |
| No local server connection | Close the previous RetroVault session. If a crash left the project's reverse rule active, confirm ownership with ADB reverse --list and remove only tcp:18743 |
| Checksum mismatch | Keep the old verified cache. Investigate upstream before updating the pin |
| Missing save | Check the correct game hash and JSNES version. Inspect SaveStates and the recovery directory |
| Control focus is lost | Click the mirror window. UHID captures the mouse for the phone. Use scrcpy's left Alt or Windows key to toggle capture |
| Android blocks fullscreen or audio | Click Play game inside the dashboard. Browser fullscreen and audio can require a user gesture |
| A local cartridge fails to run | Check header integrity, mapper support and your source. Keep the original. Game Doctor verifies hashes |
