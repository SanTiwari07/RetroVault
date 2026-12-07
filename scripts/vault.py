"""RetroVault's local library and USB console manager (Python standard library)."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "local"
CACHE = ROOT / "downloads"
BIN = ROOT / "runtime/scrcpy-win64-v5.0.1"
REMOTE = "/sdcard/RetroVault"
PKG = "com.retroarch.aarch64"
FOLDERS = "Saves SaveStates Artwork BIOS Favorites Screenshots Configurations Backups Imports Quarantine Licenses Playlists".split()
SYSTEMS = "NES SNES GameBoy GameBoyColor GameBoyAdvance SegaMasterSystem SegaGenesis Atari2600 Atari7800 Arcade PlayStation1 Nintendo64 NintendoDS PSP Homebrew".split()
LIMIT = 64 * 1024 * 1024
NES_LIMIT = 8 * 1024 * 1024


def read(path, default=None):
    return json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else default


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf8") as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
    os.replace(out.name, path)


def digest(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def download(item, name):
    CACHE.mkdir(exist_ok=True)
    dest = CACHE / name
    if dest.exists() and digest(dest) == item["sha256"]:
        return dest
    with urllib.request.urlopen(item["url"], timeout=90) as src, tempfile.NamedTemporaryFile(dir=CACHE, delete=False) as out:
        shutil.copyfileobj(src, out)
    tmp = Path(out.name)
    try:
        if digest(tmp) != item["sha256"]:
            raise ValueError("Upstream file changed. Update the reviewed dependency pin before installing.")
        tmp.replace(dest)
    finally:
        tmp.unlink(missing_ok=True)
    return dest


def settings():
    return read(LOCAL / "settings.json", {})


def library():
    base = Path(settings().get("library", Path.home() / "RetroVault-Library")).resolve()
    for sub in FOLDERS + ["Games/" + s for s in SYSTEMS]:
        (base / sub).mkdir(parents=True, exist_ok=True)
    return base


def valid_nes(data):
    if len(data) < 16 or data[:4] != b"NES\x1a":
        return False
    prg, chr_units = data[4], data[5]
    if data[7] & 12 == 8:
        prg |= (data[9] & 15) << 8
        chr_units |= (data[9] >> 4) << 8
    expected = 16 + (512 if data[6] & 4 else 0) + prg * 16384 + chr_units * 8192
    return data[4] > 0 and expected == len(data) <= NES_LIMIT


def safe_member(info):
    name = info.filename.replace("\\", "/")
    parts = PurePosixPath(name).parts
    return bool(parts) and not name.startswith("/") and ".." not in parts and ":" not in name and not info.flag_bits & 1


SYSTEM_EXTS = {
    ".nes": ("NES", "fceumm"),
    ".sfc": ("SNES", "snes9x2010"),
    ".smc": ("SNES", "snes9x2010"),
    ".md": ("SegaGenesis", "picodrive"),
    ".gen": ("SegaGenesis", "picodrive"),
    ".sms": ("SegaMasterSystem", "picodrive"),
    ".a26": ("Atari2600", "stella2014"),
    ".gb": ("GameBoy", "mgba"),
    ".gbc": ("GameBoyColor", "mgba"),
    ".gba": ("GameBoyAdvance", "mgba"),
    ".ch8": ("CHIP-8", "jaxe"),
    ".cue": ("PlayStation1", "pcsx_rearmed"),
    ".pbp": ("PlayStation1", "pcsx_rearmed"),
    ".chd": ("PlayStation1", "pcsx_rearmed"),
}


def normalize_title(raw):
    clean = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", Path(str(raw)).stem)
    return re.sub(r"[^a-z0-9]+", " ", clean.lower()).strip()


def match_franchise(raw_name, platform):
    norm = normalize_title(raw_name)
    if not norm:
        return None
    for entry in read(ROOT / "library/franchise-catalog.json", []) or []:
        if not entry.get("supported") or entry.get("platform") != platform:
            continue
        if normalize_title(entry.get("name", "")) == norm:
            return entry
        if any(normalize_title(a) == norm for a in entry.get("aliases", [])):
            return entry
    return None


def valid_rom_for_ext(ext, data):
    if ext == ".nes":
        return valid_nes(data)
    if ext in (".gb", ".gbc"):
        return len(data) >= 0x150 and data[0x104:0x108] == bytes.fromhex("ceed6666")
    if ext == ".gba":
        return len(data) >= 192 and data[0xB2] == 0x96
    if ext in (".sfc", ".smc"):
        return 32768 <= len(data) <= LIMIT
    if ext in (".md", ".gen"):
        return 2048 <= len(data) <= LIMIT
    if ext == ".sms":
        return 8192 <= len(data) <= LIMIT
    if ext == ".a26":
        return len(data) in (2048, 4096, 8192, 16384, 32768, 65536)
    if ext in (".cue", ".pbp", ".chd"):
        return 32 <= len(data) <= LIMIT
    if ext == ".ch8":
        return 2 <= len(data) <= 65024
    return False


def import_game(base, path, meta=None):
    ext = path.suffix.lower()
    if ext == ".zip":
        with zipfile.ZipFile(path) as archive:
            entries = archive.infolist()
            roms = [i for i in entries if PurePosixPath(i.filename).suffix.lower() in SYSTEM_EXTS]
            if len(entries) > 128 or len(roms) != 1 or not all(safe_member(i) for i in entries) or sum(i.file_size for i in entries) > LIMIT:
                raise ValueError("Use a safe ZIP containing one supported ROM cartridge, under 64 MiB.")
            data = archive.read(roms[0])
            rom_path = PurePosixPath(roms[0].filename)
            ext = rom_path.suffix.lower()
            title = rom_path.stem
    elif ext in SYSTEM_EXTS and path.stat().st_size <= LIMIT:
        data, title = path.read_bytes(), path.stem
    else:
        raise ValueError("Supported imports: .nes, .sfc, .smc, .md, .gen, .sms, .a26, .gb, .gbc, .gba, .ch8, .cue, .pbp, .chd, or single-ROM ZIP.")
    if not valid_rom_for_ext(ext, data):
        raise ValueError("Invalid or unsupported cartridge header or size.")
    platform, core = SYSTEM_EXTS[ext]
    matched = match_franchise(title, platform)
    auto_meta = {}
    if matched and not meta:
        auto_meta = {
            "name": matched["name"],
            "franchise": matched.get("franchise", ""),
            "franchiseId": matched["id"],
            "genre": matched.get("genre", "Imported"),
            "players": matched.get("players", 1),
            "collections": matched.get("collections", ["Childhood Classics"]),
            "description": matched.get("description", ""),
            "legalImportMatched": True,
        }
    ident = hashlib.sha256(data).hexdigest()
    rel = f"Games/{platform}/{ident}{ext}"
    dest = base / rel
    if dest.exists() and digest(dest) != ident:
        raise ValueError("Library copy differs from its hash. Run Game Doctor.")
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as out:
            out.write(data)
    index = read(base / "game-library.json", {})
    index[ident] = {**index.get(ident, {"name": title.replace("_", " "), "origin": "local import"}), **auto_meta, **(meta or {}), "path": rel, "platform": platform, "core": core, "size": len(data), "sha256": ident}
    write(base / "game-library.json", index)
    return index[ident]


def run(*args, check=True):
    result = subprocess.run(list(map(str, args)), capture_output=True, encoding="utf8", errors="replace")
    if check and result.returncode:
        raise ValueError((result.stderr or result.stdout or "Command failed").strip())
    return result.stdout.strip()


def select_device(output):
    rows = [line.split()[:2] for line in output.splitlines()[1:] if line.strip() and not line.startswith("*")]
    if len(rows) != 1:
        raise ValueError("Connect exactly one phone and disconnect other ADB devices or emulators.")
    serial, state = rows[0]
    if state != "device":
        raise ValueError("Unlock the phone and approve this computer's USB debugging RSA prompt. Device state is " + state)
    return serial


class Device:
    def __init__(self):
        self.adb = BIN / "adb.exe"
        self.serial = select_device(run(self.adb, "devices", "-l"))

    def call(self, *args, check=True):
        return run(self.adb, "-s", self.serial, *args, check=check)

    def shell(self, *args, check=True):
        return self.call("shell", *args, check=check)

    def profile(self):
        props = {"manufacturer":"ro.product.manufacturer", "model":"ro.product.model", "android":"ro.build.version.release", "sdk":"ro.build.version.sdk", "abis":"ro.product.cpu.abilist", "soc":"ro.soc.model", "gles":"ro.opengles.version"}
        p = {key: self.shell("getprop", name) for key, name in props.items()}
        def lines(command, pattern):
            return [s.strip() for s in self.shell(*command, check=False).splitlines() if re.search(pattern, s)]
        p.update(memory=lines(["cat","/proc/meminfo"], "^Mem(Total|Available)"), storage=self.shell("df","-k","/sdcard"), display=self.shell("wm","size"), density=self.shell("wm","density"), battery=lines(["dumpsys","battery"], r"^\s*(level|temperature):"), thermal=lines(["dumpsys","thermalservice"], "Thermal Status:"), features=lines(["pm","list","features"], "android.hardware.(bluetooth|usb.host|vulkan)"), gpu=lines(["dumpsys","SurfaceFlinger"], "^GLES:"), refresh=lines(["dumpsys","display"], "mActiveModeId=")[:1], removable=lines(["sm","list-volumes","public"], "^public") != [], keyboard=lines(["dumpsys","input"], "KeyboardType: 2") != [], retroarch=bool(self.shell("pm","path",PKG,check=False)), profile="NES baseline; higher tiers unbenchmarked")
        write(LOCAL / "device-profile.json", p)
        (LOCAL / "device-report.md").write_text("# RetroVault device report\n\n" + "\n\n".join(f"**{k}**  {v}" for k,v in p.items()), encoding="utf8")
        return p


def dependencies():
    return read(ROOT / "library/dependencies.json")


def bridge():
    spec = dependencies()["bridge"]
    archive = download(spec, spec["file"])
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            if not safe_member(info):
                raise ValueError("Invalid bridge archive.")
            dest = ROOT / "runtime" / info.filename
            if not info.is_dir() and (not dest.exists() or hashlib.sha256(z.read(info)).hexdigest() != digest(dest)):
                z.extract(info, ROOT / "runtime")


def starter(base):
    for game in read(ROOT / "library/catalog.json"):
        import_game(base, download(game, game["id"] + ".nes"), {**game, "origin":"licensed download"})
    shutil.copy2(ROOT / "THIRD_PARTY_NOTICES.md", base / "Licenses")


def prepare(base, device):

    # Android shell status is needed because test produces no output.
    marker = REMOTE + "/.retrovault-v1"
    state = device.shell(f"if [ -f {marker} ]; then echo managed; elif [ -e {REMOTE} ]; then echo occupied; else echo new; fi")
    if state == "occupied":
        raise ValueError("The phone already has an unmanaged RetroVault directory. Choose a different location before setup.")
    device.shell("mkdir","-p",REMOTE)
    device.shell("touch",marker)
    for folder in FOLDERS + ["Games/NES"]:
        device.shell("mkdir","-p",REMOTE + "/" + folder)


def sync(base, device):
    index = read(base / "game-library.json", {})

    for ident, game in sorted(index.items(), key=lambda pair: pair[1]["name"].casefold()):
        if not re.fullmatch("[0-9a-f]{64}", ident):
            raise ValueError("Malformed library ID.")
        rel = "Games/NES/" + ident + ".nes"
        source = base / rel
        if digest(source) != ident:
            raise ValueError("Damaged library copy of " + game["name"])
        target = REMOTE + "/" + rel
        device.call("push","--sync",source,target)

    device.call("push",base/"game-library.json",REMOTE+"/game-library.json")
