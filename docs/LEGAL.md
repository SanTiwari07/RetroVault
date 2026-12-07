# Legal Game Sourcing & Provenance

RetroVault strictly separates its **Legal Starter Vault** from user-supplied local imports:

1. **Starter Vault Provenance (`library/native-catalog.json`):**
   - Every bundled title is sourced from an explicitly open-licensed or author-authorized repository (`MIT`, `GPL-2.0`, `GPL-3.0`, `CC0-1.0`, `Zlib`, `MPL-2.0`, `CC-BY-4.0`, `CC-BY-SA-4.0`, `CC-BY-NC-SA-4.0`, `WTFPL-2.0`).
   - Every entry records `developer`, `license`, `licenseEvidence`, `source`, `url`, `sha256`, `crc32`, and `size`.
   - Non-game demos, test ROMs, regional duplicates, and titles without verifiable redistribution terms are excluded.
2. **Authentic Artwork Compliance:**
   - RetroVault avoids bundling copyrighted commercial box art (`libretro-thumbnails`).
   - Starter thumbnails are genuine title/gameplay screenshots captured directly from real emulator execution (`PixelCopy` / `JSNES`) with non-blank verification.
3. **User-Provided Commercial ROMs:**
   - Commercial childhood classics (e.g., *Mario*, *Contra*, *Battle City*, *Circus Charlie*) are **never bundled or downloaded automatically**.
   - Offline Childhood Memory Search (`CatalogSearch.kt`) surfaces clearly labeled *Historical Reference* cards instructing users how to import their own legally obtained files via Android SAF or `ImportGames.bat`.
