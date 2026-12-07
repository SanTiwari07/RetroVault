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
    "PlayStation1": ".bin",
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
    "PlayStation1": "pcsx_rearmed",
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
    if platform == "PlayStation1":
        return len(data) >= 32768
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
        # --- v0.3.0 High-Quality Multi-Console Expansion ---
        ("31 in 1 Real Game", "NES", "Arcade", "Mojon Twins", "LGPL-3.0",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/31in1realgame-multicart.nes",
         "https://github.com/retrobrews/nes-games/blob/master/31in1realgame-multicart.txt", (".nes",),
         "Classic Chinese-multicart-inspired 31-in-1 NES anthology tribute with arcade challenges."),
        ("Sgt. Helmet - Training Day", "NES", "Action", "Mojon Twins", "LGPL-3.0",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/sgthelmet.nes",
         "https://github.com/retrobrews/nes-games/blob/master/sgthelmet.txt", (".nes",),
         "Run-and-gun action mission rescue adventure for the NES."),
        ("Jet Paco - Space Agent", "NES", "Platformer", "Mojon Twins", "LGPL-3.0",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/jetpaco.nes",
         "https://github.com/retrobrews/nes-games/blob/master/jetpaco.txt", (".nes",),
         "Jetpack-powered arcade sci-fi platformer for the NES."),
        ("Lala The Magical", "NES", "Platformer", "Mojon Twins", "LGPL-3.0",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/lala.nes",
         "https://github.com/retrobrews/nes-games/blob/master/lala.txt", (".nes",),
         "Charming magic puzzle platformer built natively for NES."),
        ("Sir Ababol Remastered", "NES", "Platformer", "Mojon Twins", "LGPL-3.0",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/sir-ababol-remastered.nes",
         "https://github.com/retrobrews/nes-games/blob/master/sir-ababol-remastered.txt", (".nes",),
         "Sword-wielding medieval side-scrolling platformer for NES."),
        ("Wo Xiang Niao Niao", "NES", "Platformer", "Mojon Twins", "LGPL-3.0",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/wo-xiang-niao-niao.nes",
         "https://github.com/retrobrews/nes-games/blob/master/wo-xiang-niao-niao.txt", (".nes",),
         "Precision platformer adventure across vertical stages on NES."),
        ("Yun", "NES", "Arcade", "Mojon Twins", "LGPL-3.0",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/yun.nes",
         "https://github.com/retrobrews/nes-games/blob/master/yun.txt", (".nes",),
         "Bubble-shooting single-screen arcade action game for NES."),
        ("Double Action Blaster Guys", "NES", "Platformer", "NovaSquirrel", "GPL-3.0",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/dabg.nes",
         "https://github.com/retrobrews/nes-games/blob/master/dabg.txt", (".nes",),
         "Simultaneous 2-player co-op action platformer with 32 levels and boss battles."),
        ("F-FF", "NES", "Racing", "Pubby", "MIT",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/fff.nes",
         "https://github.com/retrobrews/nes-games/blob/master/fff.txt", (".nes",),
         "High-speed arcade NES racer inspired by classic overhead circuits."),
        ("Lunar Limit", "NES", "Shooter", "Pubby", "MIT",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/lunarlimit.nes",
         "https://github.com/retrobrews/nes-games/blob/master/lunarlimit.txt", (".nes",),
         "Rotating orbital satellite shooter built for 60 FPS NES play."),
        ("Star Evil", "NES", "Shooter", "Pubby", "MIT",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/starevil.nes",
         "https://github.com/retrobrews/nes-games/blob/master/starevil.txt", (".nes",),
         "Vertical arcade space shoot-em-up inspired by classic 80s wave shooters."),
        ("Ralph 4", "NES", "Adventure", "Pubby", "MIT",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/ralph4.nes",
         "https://github.com/retrobrews/nes-games/blob/master/ralph4.txt", (".nes",),
         "Top-down NES maze action adventure."),
        ("Spacey McRacey", "NES", "Racing", "Nathan Tolbert", "CC-BY-3.0 / CC0",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/spaceymcracey.nes",
         "https://github.com/retrobrews/nes-games/blob/master/spaceymcracey.txt", (".nes",),
         "4-player chaotic multiplayer space combat racing party game for NES."),
        ("NesertBus", "NES", "Racing", "Fizzer", "CC-BY-SA-4.0",
         "https://github.com/retrobrews/nes-games",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/nesertbus.nes",
         "https://github.com/retrobrews/nes-games/blob/master/nesertbus.txt", (".nes",),
         "Endurance highway driving simulator built natively for NES."),
        ("RHDE: Furniture Fight", "NES", "Strategy", "Damian Yerrick", "FSFAP",
         "https://github.com/pinobatch/rhde-nes",
         "https://raw.githubusercontent.com/nesdev-org/homebrew-db/HEAD/entries/rhde/rhde.nes",
         "https://github.com/pinobatch/rhde-nes/blob/master/LICENSE.txt", (".nes",),
         "2-player simultaneous home-fortification and artillery battle strategy game."),
        ("Zap Ruder", "NES", "Arcade", "Damian Yerrick", "FSFAP",
         "https://github.com/pinobatch/zap-ruder",
         "https://raw.githubusercontent.com/nesdev-org/homebrew-db/HEAD/entries/zap-ruder/ruder.nes",
         "https://github.com/pinobatch/zap-ruder/blob/master/LICENSE.txt", (".nes",),
         "Classic arcade light-gun & fast-reflex minigame collection for NES."),
        ("Cybercoaster", "NES", "Racing", "Fizzer & noby", "CC-BY-4.0",
         "https://github.com/nesdev-org/homebrew-db",
         "https://raw.githubusercontent.com/nesdev-org/homebrew-db/HEAD/entries/cybercoaster/cybercoaster.nes",
         "https://github.com/nesdev-org/homebrew-db/blob/HEAD/entries/cybercoaster/game.json", (".nes",),
         "Neon high-speed track coaster racer running natively on NES."),
        ("Space Shooter NES", "NES", "Shooter", "Ximer612", "MIT",
         "https://github.com/Ximer612/Space-Shooter-NES-Homebrew",
         "https://raw.githubusercontent.com/Ximer612/Space-Shooter-NES-Homebrew/HEAD/SpaceShooter.NES",
         "https://github.com/Ximer612/Space-Shooter-NES-Homebrew", (".nes",),
         "Wave-based NES space shooter homebrew."),
        ("Annalog", "NES", "Platformer", "Matthew Steele", "GPL-3.0",
         "https://github.com/mdsteele/annalog",
         "https://github.com/mdsteele/annalog/releases/download/v1.0.0/annalog-v1.0.0.nes",
         "https://github.com/mdsteele/annalog", (".nes",),
         "Full-length open-source NES Metroidvania adventure with interconnected stages."),
        ("Witch n Wiz", "NES", "Puzzle", "Matt Hughson", "MIT",
         "https://github.com/mhughson/mbh-A53-witchnwiz",
         "https://github.com/mhughson/mbh-A53-witchnwiz/releases/download/v1.0.0-nesdevcompo/witchnwiz_2021_02_22_nes_dev_v_1_0_0.nes",
         "https://github.com/mhughson/mbh-A53-witchnwiz", (".nes",),
         "NESdev Compo 2nd-place grid-pushing puzzle platformer."),
        ("Minekart Madness", "NES", "Racing", "Matt Hughson", "MIT",
         "https://github.com/mhughson/mbh-cart",
         "https://github.com/mhughson/mbh-cart/releases/download/v1.0/minekart_madness.nes",
         "https://github.com/mhughson/mbh-cart", (".nes",),
         "High-speed minecart jump-and-race NES action game."),
        ("MegaMountain", "NES", "Platformer", "AdrianMakesGames & Damian Yerrick", "GPL-3.0",
         "https://github.com/pinobatch/MegaMountainNES",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/megamountain.nes",
         "https://github.com/pinobatch/MegaMountainNES", (".nes",),
         "Side-scrolling action platformer traversing mountain peaks on NES."),
        ("MashyMashy", "NES", "Arcade", "Mitch3b", "MIT",
         "https://github.com/mitch3b/MashyMashy",
         "https://raw.githubusercontent.com/retrobrews/nes-games/master/mashymashy.nes",
         "https://github.com/mitch3b/MashyMashy", (".nes",),
         "Fast-finger multiplayer speed-mashing arcade challenge for NES."),
        ("Horizontal Shooter", "SNES", "Shooter", "The UnDisbeliever", "MIT / CC0",
         "https://github.com/undisbeliever/horizontal-shooter",
         "https://raw.githubusercontent.com/retrobrews/snes-games/master/horizontal-shooter.sfc",
         "https://github.com/retrobrews/snes-games/blob/master/horizontal-shooter.txt", (".sfc", ".smc"),
         "16-bit side-scrolling space shoot-em-up with original MIT code and CC0 pixel art."),
        ("Gold Rush", "SegaGenesis", "Arcade", "Andy Grind", "MIT",
         "https://github.com/andwn/gold-rush",
         "https://raw.githubusercontent.com/retrobrews/md-games/master/goldrush.bin",
         "https://github.com/andwn/gold-rush", (".bin", ".md"),
         "Sega Genesis action arcade treasure chase."),
        ("Griel's Quest for the Sangraal", "SegaGenesis", "Puzzle", "MoonWatcherMD", "Public Domain",
         "https://github.com/retrobrews/md-games",
         "https://raw.githubusercontent.com/retrobrews/md-games/master/grielsquest.bin",
         "https://github.com/retrobrews/md-games/blob/master/grielsquest.txt", (".bin", ".md"),
         "Public-domain dungeon puzzle adventure for Sega Mega Drive / Genesis."),
        ("Scorpion Illuminati", "SegaGenesis", "Arcade", "Haroldo-OK", "Artistic-2.0",
         "https://github.com/retrobrews/md-games",
         "https://raw.githubusercontent.com/retrobrews/md-games/master/scorpionilluminati.bin",
         "https://github.com/retrobrews/md-games/blob/master/scorpionilluminati.txt", (".bin", ".md"),
         "68000 assembly arcade rhythm action game for Sega Genesis."),
        ("Dragon's Castle", "SegaGenesis", "Platformer", "Sik", "Zlib",
         "https://github.com/sikthehedgehog/dragon",
         "https://raw.githubusercontent.com/retrobrews/md-games/master/dragonscastle.bin",
         "https://github.com/sikthehedgehog/dragon", (".bin", ".md"),
         "Side-scrolling Sega Genesis castle platformer by Sik."),
        ("Mini Planets", "SegaGenesis", "Platformer", "Sik", "Zlib",
         "https://github.com/sikthehedgehog/miniplanets",
         "https://raw.githubusercontent.com/retrobrews/md-games/master/miniplanets.bin",
         "https://github.com/sikthehedgehog/miniplanets", (".bin", ".md"),
         "Gravity-hopping planetoid platformer for Sega Genesis."),
        ("Dragon Blaster", "SegaMasterSystem", "Shooter", "Haroldo-OK", "MIT",
         "https://github.com/haroldo-ok/dragon-blaster",
         "https://github.com/haroldo-ok/dragon-blaster/releases/download/v1.0/dragon_blaster.v1.0.sms.zip",
         "https://github.com/haroldo-ok/dragon-blaster", (".sms",),
         "Dragon-themed side-scrolling shoot-em-up for Sega Master System."),
        ("Platform Explorer", "SegaMasterSystem", "Platformer", "Steven Boland", "GPL-2.0",
         "https://github.com/SteveProXNA/PlatformExplorerSMS",
         "https://raw.githubusercontent.com/retrobrews/sms-games/master/platformexplorer.sms",
         "https://github.com/SteveProXNA/PlatformExplorerSMS", (".sms",),
         "Retro 8-bit obstacle platformer for Sega Master System."),
        ("Data Storm", "SegaMasterSystem", "Shooter", "Haroldo-OK", "Unlicense",
         "https://github.com/haroldo-ok/datastorm",
         "https://raw.githubusercontent.com/retrobrews/sms-games/master/datastorm.sms",
         "https://github.com/haroldo-ok/datastorm", (".sms",),
         "Defender-inspired high-speed side-scrolling shooter for Sega Master System."),
        ("Colossal Cave Adventure SMS", "SegaMasterSystem", "Adventure", "Haroldo-OK", "Unlicense",
         "https://github.com/retrobrews/sms-games",
         "https://raw.githubusercontent.com/retrobrews/sms-games/master/colossalcaveadventure.sms",
         "https://github.com/retrobrews/sms-games/blob/master/colossalcaveadventure.txt", (".sms",),
         "Classic interactive fiction adventure adapted for Sega Master System."),
        ("3D City", "SegaMasterSystem", "Shooter", "Steven Boland", "GPL-2.0",
         "https://github.com/SteveProXNA/3Dcity",
         "https://raw.githubusercontent.com/retrobrews/sms-games/master/3dcity.sms",
         "https://github.com/SteveProXNA/3Dcity", (".sms",),
         "Pseudo-3D arcade target shooter on Sega Master System."),
        ("2048 SMS", "SegaMasterSystem", "Puzzle", "Sanqui", "Zlib",
         "https://github.com/Sanqui/2048-gb",
         "https://raw.githubusercontent.com/retrobrews/sms-games/master/2048sanqui.sms",
         "https://github.com/Sanqui/2048-gb", (".sms",),
         "Number-sliding puzzle edition for Sega Master System."),
        ("Blast Arena Advance", "GameBoyAdvance", "Multiplayer", "Mathew Carr", "MIT",
         "https://github.com/retrobrews/gba-games",
         "https://raw.githubusercontent.com/retrobrews/gba-games/master/blastarenaadvance.gba",
         "https://github.com/retrobrews/gba-games/blob/master/blastarenaadvance.txt", (".gba",),
         "Bomberman-inspired multiplayer bomb arena action game for GBA."),
        ("Pnakys", "GameBoyAdvance", "Puzzle", "Torlus", "Public Domain",
         "https://github.com/retrobrews/gba-games",
         "https://raw.githubusercontent.com/retrobrews/gba-games/master/pnakys.bin",
         "https://github.com/retrobrews/gba-games/blob/master/pnakys.txt", (".bin", ".gba"),
         "Color-matching arcade puzzle game for Game Boy Advance."),
        ("Galaxian GBA Demake", "GameBoyAdvance", "Shooter", "angelchips13", "MIT",
         "https://github.com/angelchips13/galaxian-gba-demake",
         "https://raw.githubusercontent.com/angelchips13/galaxian-gba-demake/HEAD/galaxian-gba-homebrew.gba",
         "https://github.com/angelchips13/galaxian-gba-demake", (".gba",),
         "60 FPS fixed arcade alien shooter built natively for GBA."),
        ("Gematrix", "GameBoyAdvance", "Puzzle", "Issung", "GPL-3.0",
         "https://github.com/Issung/Gematrix",
         "https://github.com/Issung/Gematrix/releases/download/v1/GematrixV1.gba",
         "https://github.com/Issung/Gematrix", (".gba",),
         "GBA Jam 2024 fast-paced gem-matching arcade puzzle game."),
        ("Cascade 7", "GameBoyAdvance", "Puzzle", "Mick Schroeder", "MIT",
         "https://github.com/mick-schroeder/gba-cascade7",
         "https://github.com/mick-schroeder/gba-cascade7/releases/download/v1.0.0/CASCADE7.gba",
         "https://github.com/mick-schroeder/gba-cascade7", (".gba",),
         "Chain-reaction number puzzle inspired by Drop7 for Game Boy Advance."),
        ("Flip", "GameBoyAdvance", "Arcade", "a-bpm", "MIT",
         "https://github.com/a-bpm/Flip",
         "https://github.com/a-bpm/Flip/releases/download/v1.0/flip.gba",
         "https://github.com/a-bpm/Flip", (".gba",),
         "Arcade gravity-flipping reflex action game for GBA."),
        ("Dino GBA", "GameBoyAdvance", "Platformer", "mikhvl", "MIT",
         "https://github.com/mikhvl/dino-gba",
         "https://github.com/mikhvl/dino-gba/releases/download/v0.31/dino.gba",
         "https://github.com/mikhvl/dino-gba", (".gba",),
         "Side-scrolling endless dinosaur runner built with Butano for GBA."),
        ("AGB Hack", "GameBoyAdvance", "RPG", "Donnie Russell", "GPL-2.0",
         "https://github.com/retrobrews/gba-games",
         "https://raw.githubusercontent.com/retrobrews/gba-games/master/agbhack.bin",
         "https://github.com/retrobrews/gba-games/blob/master/agbhack.txt", (".bin", ".gba"),
         "Classic ASCII/tile roguelike dungeon adventure ported to GBA."),
        ("Pipes 2600", "Atari2600", "Puzzle", "albf", "MIT",
         "https://github.com/albf/pipes-2600",
         "https://raw.githubusercontent.com/albf/pipes-2600/HEAD/pipe2600.bin",
         "https://github.com/albf/pipes-2600", (".bin", ".a26"),
         "Pipe-connecting arcade puzzle written for Atari 2600."),
        ("Tetrade PSX", "PlayStation1", "Puzzle", "Logan Campbell", "MIT",
         "https://github.com/Logan-Campbell/Tetrade",
         "https://github.com/Logan-Campbell/Tetrade/releases/download/v1.0/TETRADE_PSX.bin",
         "https://github.com/Logan-Campbell/Tetrade", (".bin",),
         "2-player competitive falling-block puzzle game built with PSn00bSDK for PlayStation 1."),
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

    # Enrich collections and multiplayer tags across all curated entries
    def classify_collections(g):
        plat = g["platform"]
        genre = (g.get("genre") or "").lower()
        name = (g.get("name") or "").lower()
        desc = (g.get("description") or "").lower()
        text = f"{name} {genre} {desc}"
        cols = []
        if plat == "CHIP-8":
            cols.append("CHIP-8 Collection")
        else:
            cols.append("Homebrew Showcase")
            if plat in ("NES", "SNES", "SegaGenesis", "Atari2600", "SegaMasterSystem") or any(k in text for k in ("arcade", "table tennis", "pac-man", "galaxian", "battle", "kart", "31 in 1")):
                cols.append("Childhood Classics")
        if any(k in text for k in ("arcade", "pong", "flappy", "pac-man", "galaxian", "tetris", "breakout", "snake", "rhythm", "table tennis")):
            cols.append("Arcade Essentials")
        if any(k in text for k in ("platformer", "jump", "mario", "squirrel", "knight", "runner", "castlevania", "metroidvania", "castle", "dragon")):
            cols.append("Platforming Adventures")
        if any(k in text for k in ("shooter", "shoot-em-up", "blaster", "shmup", "helmet", "galaxian", "tyrian", "galaxy", "star")):
            cols.append("Run and Gun")
        if any(k in text for k in ("racing", "racer", "kart", "driver", "coaster", "bus", "track")):
            cols.append("Racing Legends")
        if any(k in text for k in ("tank", "artillery", "scorched", "battle", "war")):
            cols.append("Tank Battles")
        if any(k in text for k in ("puzzle", "2048", "sudoku", "maze", "bloxorz", "picross", "gematrix", "cascade", "pnakys", "pipes", "memory", "concentration")):
            cols.append("Puzzle Classics")
        if g.get("players", 1) >= 2 or any(k in text for k in ("2-player", "two-player", "multiplayer", "4-player", "2 player", "versus", "battle royale", "co-op")):
            cols.append("Multiplayer Essentials")
            g["players"] = max(2, g.get("players", 2))
        else:
            g.setdefault("players", 1)
        if plat in ("SNES", "SegaGenesis", "SegaMasterSystem", "PlayStation1", "Atari2600"):
            cols.append("Hidden Gems")
        return list(dict.fromkeys(cols))

    for g in cat:
        g["collections"] = classify_collections(g)

    CATALOG_PATH.write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    by_plat = {}
    for g in cat:
        by_plat[g["platform"]] = by_plat.get(g["platform"], 0) + 1
    print("FINAL CATALOG TOTAL:", len(cat), "| BY PLATFORM:", by_plat)


if __name__ == "__main__":
    main()
