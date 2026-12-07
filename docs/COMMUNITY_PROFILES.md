# Community Device Compatibility Profiles

RetroVault's Hardware Intelligence Engine exports anonymized benchmark profiles (`compatibility_profiles.json`) from **Device Center -> Export Profile JSON** after running a 60-second on-device frame-pacing calibration.

## Profile JSON Schema

Contributors may submit verified profiles under `library/profiles/<soc>-<model>.json` with strictly anonymized hardware & benchmark fields (never include serial numbers, MAC addresses, or personal paths):

```json
{
  "model": "M2101K6I",
  "soc": "SM7150",
  "api": 33,
  "abi": "arm64-v8a, armeabi-v7a, armeabi",
  "ramMiB": 5569,
  "gles": "3.2",
  "vulkanVersion": 4198400,
  "displayMode": "Built-in display / USB mirror",
  "usbHost": true,
  "observedFPS": 59.98,
  "p50Ms": 16.67,
  "p95Ms": 17.12,
  "p99Ms": 18.10,
  "grade": "Excellent",
  "temperatureC": 36.2,
  "thermalStatus": 0
}
```

## Contribution Guidelines
1. Run **Device Center -> Run 60s Calibration** on a clean session (not immediately after charging or heavy background load).
2. Export `compatibility_profiles.json` and verify no personal information appears anywhere in the JSON.
3. Open a GitHub Pull Request referencing the tested cores and any display/audio notes (e.g., whether DisplayPort Alt Mode or USB `scrcpy` was used).
