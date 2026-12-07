# Legal Game Sourcing & Provenance (v0.3.0)

RetroVault enforces strict legal separation between **Bundled Starter Vault Content**, **Official/Developer Artwork**, and **User-Owned Commercial Imports**:

1. **Bundled Open-Licensed Starter Vault (`library/native-catalog.json`):**
   - Contains **250 unique verified playable games** across 10 consoles (`CHIP-8`, `GameBoy`, `NES`, `GameBoyAdvance`, `GameBoyColor`, `SegaGenesis`, `SegaMasterSystem`, `Atari2600`, `SNES`, `PlayStation1`).
   - Every bundled entry requires an explicit open-source or author-approved license (`MIT`, `GPL-2.0`, `GPL-3.0`, `LGPL-3.0`, `CC0-1.0`, `Zlib`, `MPL-2.0`, `CC-BY-4.0`, `CC-BY-SA-4.0`, `WTFPL-2.0`, `Unlicense`, `Artistic-2.0`). Titles carrying non-commercial restrictions (`CC-BY-NC`), missing repository license files, shareware episodes, or ambiguous freeware notices are excluded.
   - Every entry stores `developer`, `license`, `licenseEvidence`, `source`, immutable `url`, `sha256`, `crc32`, `size`, `players`, and curated `collections`.

2. **Franchise & `999-in-1` Reference Index (`library/franchise-catalog.json`):**
   - Ships **150 structured metadata records** (`Mario Universe`, `Contra Collection`, `Childhood 999-in-1`, Nintendo/Arcade classics) with matching filename `aliases`.
   - Zero commercial ROMs or proprietary BIOS binaries are bundled, cached, or downloaded automatically.
   - Unimported supported titles appear cleanly labeled as **`AWAITING LEGAL IMPORT`**, while unsupported platforms appear as **`UNSUPPORTED PLATFORM`**.

3. **Artwork Provenance (`library/artwork-sources.json` & `development/ARTWORK_AUDIT.csv`):**
   - Every thumbnail (`250 / 250`) is either an **official developer title cover/logo** (`149 developer-title-art`, `20 official-cover`) or an **authentic emulator `PixelCopy` framebuffer capture** (`81 pixelcopy-emulator-capture`).
   - Zero AI-generated art, stock photography, or unauthorized copyrighted commercial box-art dumps are used or bundled.
