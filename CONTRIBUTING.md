# Contributing

Thank you for contributing to RetroVault!

## Development & Verification
1. Run the Windows unit test suite before submitting changes:
   `python -m unittest discover -s tests -v`
2. Verify PowerShell, JavaScript, and packaging hygiene:
   `python packaging/build.py`
3. Test Android changes on a physical device or emulator via `android/` Gradle builds (`assembleDebug`) and document measured results separately from desktop tests.

## Adding Legal Games to the Starter Catalog
For any new entry in `library/native-catalog.json`:
- Verify an explicit redistributable open-source or author-approved license (`MIT`, `GPL-2.0`, `GPL-3.0`, `CC0-1.0`, `Zlib`, `MPL-2.0`, `CC-BY-4.0`, `CC-BY-SA-4.0`, etc.).
- Include `developer`, `license`, `licenseEvidence`, immutable `source`, `url`, `sha256`, `crc32`, `size`, and `description`.
- Never submit commercial copyrighted ROMs, BIOS files, `libretro-thumbnails`, regional duplicates, test ROMs, or non-interactive demos.

## Contributing Device Profiles
See [Community Device Profiles](docs/COMMUNITY_PROFILES.md) to submit anonymized `compatibility_profiles.json` exports via pull request.
