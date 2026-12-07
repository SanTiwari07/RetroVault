# Troubleshooting

| Symptom | Recovery |
|---|---|
| `INSTALL_FAILED_USER_RESTRICTED` on Xiaomi/MIUI | Unlock the phone, enable **Developer options -> Install via USB**, and tap **Install** on the MIUI prompt when `Setup.bat` runs. |
| Unauthorized or missing phone | Unlock the phone, connect a data-capable USB cable, approve the RSA prompt, and run `GameDoctor.bat`. |
| Multiple ADB targets error | Disconnect other physical Android phones or running emulators and retry. |
| No HDMI video over USB-C cable | Budget and mid-range phones (including `M2101K6I` Redmi Note 10 Pro Max) lack DisplayPort Alt Mode hardware. Use `Play.bat` (`scrcpy` USB bridge) to display fullscreen on your monitor. |
| No audio on Windows PC during `scrcpy` | Android 13 / MIUI on `M2101K6I` restricts internal `AudioRecord` capture. Audio plays directly from the phone speaker or headphones; keep `audio: phone` in `Settings.bat`. |
| PhonePad shows "Connect to Wi-Fi or enable a local hotspot" | Turn on Wi-Fi or enable the phone's portable Wi-Fi hotspot (internet access is not required), then tap **Open / Refresh PIN**. |
| `ThermalGuard` warm banner appears (`>=42°C`) | Pause gameplay to let the battery cool. Enabling `--turn-screen-off` in `Settings.bat` while using `Play.bat` reduces heat significantly. |
| Cursor captured by mirror window | Press `Left Alt` or `Win` to toggle UHID mouse capture in `scrcpy`. |
| A local import fails validation | Confirm the file extension and ROM header integrity (`NES\x1a`, GB Nintendo logo bytes, GBA header byte, etc.) and run `GameDoctor.bat`. |
