"""Curate and verify RetroVault's multi-console open-licensed starter catalog."""
import hashlib
import io
import json
import re
import urllib.request
import zipfile
import zlib
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "local"
CATALOG_PATH = ROOT / "library/native-catalog.json"

EXT_BY_PLATFORM = {
    "NES": ".nes",
    "SNES": ".sfc",
    "SegaGenesis": ".bin",
    "SegaMasterSystem": ".sms",
    "Atari2600": ".bin",
    "GameBoy": ".gb",
    "GameBoyColor": ".gbc",
    "GameBoyAdvance": ".gba",
    "CHIP-8": ".ch8",
}

CORE_BY_PLATFORM = {
    "NES": "fceumm",
    "SNES": "snes9x2010",
    "SegaGenesis": "picodrive",
    "SegaMasterSystem": "picodrive",
    "Atari2600": "stella2014",
    "GameBoy": "mgba",
    "GameBoyColor": "mgba",
    "GameBoyAdvance": "mgba",
    "CHIP-8": "jaxe",
}


def norm_dev(val):
    if isinstance(val, str):
        return val
    if isinstance(val, dict):
        return val.get("name", str(val))
    if isinstance(val, list):
        parts = []
        for item in val:
            if isinstance(item, dict):
                parts.append(item.get("name", ""))
            else:
                parts.append(str(item))
        return ", ".join(p for p in parts if p)
    return str(val)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "RetroVault-Curator/1.0"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read()


def unwrap(raw, exts):
    if raw[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for name in z.namelist():
                if any(name.lower().endswith(e) for e in exts):
                    return z.read(name)
        raise ValueError("No matching ROM inside ZIP")
    return raw


def valid_rom(platform, data):
    if not data:
        return False
    if platform == "NES":
        return len(data) >= 16 and data[:4] == b"NES\x1a"
    if platform in ("GameBoy", "GameBoyColor"):
        return len(data) >= 0x150 and data[0x104:0x108] == bytes.fromhex("ceed6666")
    if platform == "GameBoyAdvance":
        return len(data) >= 192 and data[0xB2] == 0x96
    if platform == "SNES":
        return len(data) >= 32768
    if platform == "SegaGenesis":
        return len(data) >= 1024 and (b"SEGA" in data[0x100:0x120] or len(data) >= 32768)
    if platform == "SegaMasterSystem":
        return len(data) >= 8192
    if platform == "Atari2600":
        return len(data) in (2048, 4096, 8192, 16384, 32768, 65536)
    if platform == "CHIP-8":
        return 2 <= len(data) <= 65024
    return False


def make_entry(name, platform, genre, developer, lic, source, url, license_ev, data, desc="", extra=None):
    ext = EXT_BY_PLATFORM[platform]
    sha = hashlib.sha256(data).hexdigest()
    crc = f"{zlib.crc32(data) & 0xffffffff:08x}"
    entry = {
        "name": name,
        "developer": norm_dev(developer),
        "genre": genre,
        "platform": platform,
        "license": lic,
        "licenseEvidence": license_ev,
        "source": source,
        "url": url,
        "core": CORE_BY_PLATFORM[platform],
        "path": f"Games/{platform}/{sha}{ext}",
        "sha256": sha,
        "size": len(data),
        "crc32": crc,
        "description": desc,
        "verification": "source license reviewed; binary hash pinned",
    }
    if extra:
        entry.update(extra)
    return entry


def main():
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    for g in cat:
        g["developer"] = norm_dev(g.get("developer", ""))

    seen_sha = {g["sha256"] for g in cat}
    seen_name = {(g["platform"], g["name"].lower()) for g in cat}

    from vault import library
    base = library()

    def add_rom(name, platform, genre, developer, lic, source, url, license_ev, data, desc="", extra=None):
        if not valid_rom(platform, data):
            print(f"SKIP invalid header/size: {platform} {name}")
            return False
        sha = hashlib.sha256(data).hexdigest()
        if sha in seen_sha or (platform, name.lower()) in seen_name:
            return False
        entry = make_entry(name, platform, genre, developer, lic, source, url, license_ev, data, desc, extra)
        dest = base / entry["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        cat.append(entry)
        seen_sha.add(sha)
        seen_name.add((platform, name.lower()))
        print(f"ADDED [{platform}] {name} ({lic}, {len(data)} B)")
        return True

    # 1. Add verified GitHub SPDX entries from local gbdev & gbadev caches
    import subprocess
    def gh_lic(slug):
        try:
            d = json.loads(subprocess.check_output(["gh", "api", f"repos/{slug}"], text=True, stderr=subprocess.DEVNULL))
            return (d.get("license") or {}).get("spdx_id")
        except Exception:
            return None

    for src_dir, raw_base in [
        ("gbdev", "https://raw.githubusercontent.com/gbdev/database/5a3138f7cb668677411b70e9f6237661bc4c48b9/entries"),
        ("gbadev", "https://raw.githubusercontent.com/gbadev-org/games/fa2a53895c130c37d4a49533f8f28b559b0618a8/entries"),
    ]:
        entries_dir = LOCAL / src_dir / "entries"
        if not entries_dir.exists():
            continue
        for gj in sorted(entries_dir.glob("*/game.json")):
            d = json.loads(gj.read_text(encoding="utf-8"))
            if d.get("license") or d.get("typetag", "game") not in ("game", "", None):
                continue
            slug_dir = gj.parent.name
            if slug_dir == "dd-character-sheet-demade":
                continue
            repo = d.get("repository", "")
            m = re.match(r"https?://github\.com/([^/]+/[^/#?]+)", repo)
            if not m or not d.get("files"):
                continue
            gh_slug = m.group(1).removesuffix(".git")
            lic = gh_lic(gh_slug)
            if not lic or lic in ("NOASSERTION", "NONE"):
                continue
            rom_file = None
            for fobj in d["files"]:
                fn = fobj.get("filename", "")
                if fn.lower().endswith((".gb", ".gbc", ".gba")):
                    rom_file = fn
                    break
            if not rom_file:
                continue
            local_rom = gj.parent / rom_file
            local_files_rom = gj.parent / "files" / rom_file
            if local_rom.is_file():
                url = f"{raw_base}/{quote(slug_dir)}/{quote(rom_file)}"
                data = local_rom.read_bytes()
            elif local_files_rom.is_file():
                url = f"{raw_base}/{quote(slug_dir)}/files/{quote(rom_file)}"
                data = local_files_rom.read_bytes()
            else:
                data = None
                url = ""
                for candidate_url in [
                    f"{raw_base}/{quote(slug_dir)}/files/{quote(rom_file)}",
                    f"{raw_base}/{quote(slug_dir)}/{quote(rom_file)}",
                ]:
                    try:
                        data = fetch(candidate_url)
                        url = candidate_url
                        break
                    except Exception:
                        pass
                if data is None:
                    print(f"SKIP 404 {src_dir}/{slug_dir}/{rom_file}")
                    continue
            ext = Path(rom_file).suffix.lower()
            plat = {".gb": "GameBoy", ".gbc": "GameBoyColor", ".gba": "GameBoyAdvance"}[ext]
            title = d.get("title", slug_dir)
            devs = norm_dev(d.get("developer", "Homebrew contributor"))
            tags = d.get("tags") or []
            genre = tags[0].title() if tags else "Homebrew"
            desc = d.get("description") or f"{title} open-source homebrew for {plat}."
            add_rom(title, plat, genre, devs, lic, repo, url, f"https://github.com/{gh_slug}", data, desc)

    # 2. Direct verified multi-console open-source ROMs
    direct = [
        ("Thwaite", "NES", "Arcade", "Damian Yerrick", "GPL-3.0",
         "https://github.com/pinobatch/thwaite-nes",
         "https://github.com/pinobatch/thwaite-nes/releases/download/v0.04/thwaite.nes",
         "https://github.com/pinobatch/thwaite-nes", (".nes",),
         "Defend two towns from incoming missiles using fast crosshairs and two players."),
        ("Concentration Room", "NES", "Puzzle", "Damian Yerrick", "GPL-3.0",
         "https://github.com/pinobatch/croom-nes",
         "https://github.com/pinobatch/croom-nes/releases/download/v0.02a/croom.nes",
         "https://github.com/pinobatch/croom-nes", (".nes",),
         "Card-matching concentration memory puzzle game for the NES."),
        ("robotfindskitten", "NES", "Adventure", "Damian Yerrick", "Zlib",
         "https://github.com/pinobatch/rfk-nes",
         "https://github.com/pinobatch/rfk-nes/releases/download/v0.10/robotfindskitten.nes",
         "https://github.com/pinobatch/rfk-nes", (".nes",),
         "Two-player Zen simulation where a robot searches non-kitten items to find kitten."),
        ("Falling", "NES", "Action", "xram64", "MIT",
         "https://github.com/xram64/falling-nes",
         "https://raw.githubusercontent.com/xram64/falling-nes/master/assets/falling.zip",
         "https://github.com/xram64/falling-nes", (".nes",),
         "Fast-paced vertical falling-down NES obstacle survival game."),
        ("8-Bit Table Tennis", "NES", "Sports", "Michael Billington", "MIT",
         "https://github.com/mike42/8bit-table-tennis",
         "https://github.com/mike42/8bit-table-tennis/releases/download/v1.0/table_tennis_v1.0.nes",
         "https://github.com/mike42/8bit-table-tennis", (".nes",),
         "Local two-player table tennis sports game built for the NES."),
        ("Galaxy Patrol", "NES", "Shooter", "rlannon", "MIT",
         "https://github.com/rlannon/NES_GalaxyPatrol",
         "https://raw.githubusercontent.com/rlannon/NES_GalaxyPatrol/master/galaxypatrol.nes",
         "https://github.com/rlannon/NES_GalaxyPatrol", (".nes",),
         "Classic arcade space shooter written in 6502 assembly for NES."),
        ("Stallar", "NES", "Action", "Wendel Scardua", "MIT",
         "https://github.com/wendelscardua/stallar",
         "https://github.com/wendelscardua/stallar/releases/download/0.1.0/stallar.nes",
         "https://github.com/wendelscardua/stallar", (".nes",),
         "Ludum Dare 50 survival action game built for NES hardware."),
        ("File Fixers", "NES", "Puzzle", "Wendel Scardua", "MIT",
         "https://github.com/wendelscardua/file-fixers",
         "https://github.com/wendelscardua/file-fixers/releases/download/0.1.0/file-fixers.nes",
         "https://github.com/wendelscardua/file-fixers", (".nes",),
         "Computer-themed puzzle RPG created for the NES."),
        ("RoboRun", "NES", "Platformer", "heaven-hm", "GPL-3.0",
         "https://github.com/heaven-hm/roborun-nes",
         "https://github.com/heaven-hm/roborun-nes/releases/download/1.1/RoboRun-NES_1.1.nes",
         "https://github.com/heaven-hm/roborun-nes", (".nes",),
         "Side-scrolling robot platformer created in C for the NES."),
        ("Codemaster", "NES", "Action", "Daniel Vukelich", "GPL-3.0",
         "https://github.com/DanielVukelich/Codemaster-NES-homebrew",
         "https://raw.githubusercontent.com/DanielVukelich/Codemaster-NES-homebrew/master/Game/ROM/CodeMaster_Main.nes",
         "https://github.com/DanielVukelich/Codemaster-NES-homebrew", (".nes",),
         "Arcade action-puzzle NES homebrew adventure."),
        ("Flappy NES", "NES", "Arcade", "FilipeMD", "GPL-3.0",
         "https://github.com/filipemd/flappy-nes",
         "https://github.com/filipemd/flappy-nes/releases/download/v0.1.0/flappy.nes",
         "https://github.com/filipemd/flappy-nes", (".nes",),
         "One-button pipe-dodging arcade flight game for the NES."),
        ("Coco Battle Royale II", "NES", "Action", "Psywave Games", "GPL-3.0",
         "https://github.com/psywave-games/coco-battle-royale-2",
         "https://github.com/psywave-games/coco-battle-royale-2/releases/download/0.4.0/cocobattleroyale221106.nes",
         "https://github.com/psywave-games/coco-battle-royale-2", (".nes",),
         "Local multiplayer arena survival battle game for NES."),
        ("Libbet and the Magic Floor", "GameBoy", "Puzzle", "Damian Yerrick", "Zlib",
         "https://github.com/pinobatch/libbet",
         "https://github.com/pinobatch/libbet/releases/download/v0.08/libbet.gb",
         "https://github.com/pinobatch/libbet", (".gb",),
         "Logic puzzle adventure navigating shifting maze tiles on Game Boy."),
        ("Tobu Tobu Girl", "GameBoy", "Platformer", "Tangram Games", "MIT (code), CC-BY-4.0 (assets)",
         "https://github.com/SimonLarsen/tobutobugirl",
         "https://raw.githubusercontent.com/libretro/libretro-content/8bd0ddf57bc487edd3e45ddb53dea849a9e8e4a8/Nintendo%20-%20GameBoy/Tobu%20Tobu%20Girl.zip",
         "https://github.com/SimonLarsen/tobutobugirl", (".gb",),
         "Arcade vertical platformer bouncing into the stratosphere to rescue your cat."),
        ("Gothicvania", "SNES", "Platformer", "donth77", "MIT",
         "https://github.com/donth77/snes-homebrew",
         "https://github.com/donth77/snes-homebrew/releases/download/v1.0.0/gothicvania.sfc",
         "https://github.com/donth77/snes-homebrew", (".sfc",),
         "Action platformer built with PVSnesLib for Super Nintendo."),
        ("Hello Human", "SNES", "Adventure", "Eoin Jordan", "MIT",
         "https://github.com/eoinjordan/snes-studio",
         "https://github.com/eoinjordan/snes-studio/releases/download/v1.1.1/hello-human.sfc",
         "https://github.com/eoinjordan/snes-studio", (".sfc",),
         "SNES Studio showcase adventure cartridge running natively on Super Nintendo."),
        ("Paper.io Genesis", "SegaGenesis", "Arcade", "TomAwezome", "GPL-3.0",
         "https://github.com/TomAwezome/paper-io-genesis",
         "https://github.com/TomAwezome/paper-io-genesis/releases/download/1.0/paper-io.bin",
         "https://github.com/TomAwezome/paper-io-genesis", (".bin",),
         "Territory-capture arcade action game built with SGDK for Sega Genesis."),
        ("Gnome Runner", "SegaGenesis", "Platformer", "SpectatorEx", "GPL-3.0",
         "https://github.com/SpectatorEx/Gnome-Runner",
         "https://github.com/SpectatorEx/Gnome-Runner/releases/download/1.0.1/Gnome_Runner.bin",
         "https://github.com/SpectatorEx/Gnome-Runner", (".bin",),
         "Fast-paced endless runner action game for Sega Genesis / Mega Drive."),
        ("Genesis Dungeon", "SegaGenesis", "RPG", "Haroldo-OK", "MIT",
         "https://github.com/haroldo-ok/dungeon-crawler-md",
         "https://github.com/haroldo-ok/dungeon-crawler-md/releases/download/v1.0.0/genesis-dungeon.v1.0.0.bin.zip",
         "https://github.com/haroldo-ok/dungeon-crawler-md", (".bin", ".md"),
         "First-person grid-based dungeon crawler for Sega Genesis."),
        ("Pac-Man CE DX+ MD", "SegaGenesis", "Arcade", "Haroldo-OK", "MIT",
         "https://github.com/haroldo-ok/pacman-ce-dx-md",
         "https://github.com/haroldo-ok/pacman-ce-dx-md/releases/download/v0.0.1/PAC-MAN-CE-DX-plus.v0.0.1.bin.zip",
         "https://github.com/haroldo-ok/pacman-ce-dx-md", (".bin", ".md"),
         "Maze-chase arcade action game written in C with SGDK for Sega Genesis."),
        ("Star Frag 3D MD", "SegaGenesis", "Shooter", "Haroldo-OK", "MIT",
         "https://github.com/haroldo-ok/star-frag-3d-md",
         "https://github.com/haroldo-ok/star-frag-3d-md/releases/download/v0.1.0/star_frag_3d_md.v0.1.0.bin.zip",
         "https://github.com/haroldo-ok/star-frag-3d-md", (".bin", ".md"),
         "First-person 3D space combat game for Sega Genesis."),
        ("Tyrian MD", "SegaGenesis", "Shooter", "Jonathan da Silva Santos", "GPL-2.0",
         "https://github.com/jonathandasilvasantos/2026-tyrian-md",
         "https://github.com/jonathandasilvasantos/2026-tyrian-md/releases/download/v0.1.0-wip/tyrian-md.bin",
         "https://github.com/jonathandasilvasantos/2026-tyrian-md", (".bin",),
         "Vertical scrolling arcade space shooter port for Sega Mega Drive."),
        ("Juno First SMS", "SegaMasterSystem", "Shooter", "Haroldo-OK", "MIT",
         "https://github.com/haroldo-ok/juno-first-sms",
         "https://github.com/haroldo-ok/juno-first-sms/releases/download/v1.4.2/junofirst.v1.4.2.sms.zip",
         "https://github.com/haroldo-ok/juno-first-sms", (".sms",),
         "Horizontal scrolling arcade shooter built for Sega Master System."),
        ("Scorched SMS", "SegaMasterSystem", "Strategy", "Haroldo-OK", "MIT",
         "https://github.com/haroldo-ok/scorched-sms",
         "https://github.com/haroldo-ok/scorched-sms/releases/download/v1.1.0/scorched-sms.v1.1.0.sms",
         "https://github.com/haroldo-ok/scorched-sms", (".sms",),
         "Turn-based tank artillery battle game for Sega Master System."),
        ("2048 (Atari 2600)", "Atari2600", "Puzzle", "Chester", "MIT",
         "https://github.com/chesterbr/2048-2600",
         "https://raw.githubusercontent.com/chesterbr/2048-2600/main/2048.bin",
         "https://github.com/chesterbr/2048-2600", (".bin", ".a26"),
         "Sliding number tile puzzle implemented for Atari 2600 VCS."),
        ("Berta and Butterflies", "Atari2600", "Arcade", "vandalton", "MIT",
         "https://github.com/vandalton/BertaAndButterflies",
         "https://github.com/vandalton/BertaAndButterflies/releases/download/v1.00/berta-and-butterflies.v1.00.ntsc.en.bin",
         "https://github.com/vandalton/BertaAndButterflies", (".bin", ".a26"),
         "Game & Watch inspired handheld-style arcade game for Atari 2600."),
        ("GeneMedic", "Atari2600", "Educational", "Jason H. Moore", "MIT",
         "https://github.com/moorejh28/genemedic",
         "https://raw.githubusercontent.com/moorejh28/genemedic/master/genemedic.bin",
         "https://github.com/moorejh28/genemedic", (".bin", ".a26"),
         "Retro arcade edutainment game about genome medicine for Atari 2600."),
    ]

    for name, plat, genre, dev, lic, src, url, lev, exts, desc in direct:
        try:
            raw = fetch(url)
            rom = unwrap(raw, exts)
            add_rom(name, plat, genre, dev, lic, src, url, lev, rom, desc)
        except Exception as e:
            print(f"ERR fetching {name}: {e}")

    # 3. Add a few extra real playable CC0 games from local/chip8/programs.json if total < 205
    progs_path = LOCAL / "chip8/programs.json"
    if len(cat) < 205 and progs_path.is_file():
        progs = json.loads(progs_path.read_text(encoding="utf-8"))
        for key in ["binding", "octogon", "carbon8", "petdog", "horseWorldOnline", "keshaWasBird", "keshaWasBiird", "keshaWasNiiinja", "jub8-1"]:
            if key not in progs:
                continue
            p = progs[key]
            rom_path = LOCAL / "chip8/roms" / f"{key}.ch8"
            if not rom_path.is_file():
                continue
            add_rom(
                p.get("title", key),
                "CHIP-8",
                "Homebrew",
                ", ".join(p.get("authors", ["Octojam contributor"])),
                "CC0-1.0",
                f"https://github.com/JohnEarnest/chip8Archive/blob/761e3ffc63f43e6a849e80714122feff2afca208/src/{key}",
                f"https://raw.githubusercontent.com/JohnEarnest/chip8Archive/761e3ffc63f43e6a849e80714122feff2afca208/roms/{key}.ch8",
                "https://github.com/JohnEarnest/chip8Archive/blob/761e3ffc63f43e6a849e80714122feff2afca208/Readme.md#licensing",
                rom_path.read_bytes(),
                p.get("desc", ""),
                {"variant": p.get("platform", "chip8"), "options": p.get("options", {})},
            )

    CATALOG_PATH.write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    by_plat = {}
    for g in cat:
        by_plat[g["platform"]] = by_plat.get(g["platform"], 0) + 1
    print("FINAL CATALOG TOTAL:", len(cat), "| BY PLATFORM:", by_plat)


if __name__ == "__main__":
    main()
