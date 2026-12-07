"""Stage checksum-pinned ROMs and cores for a local Android build."""
import json
import shutil
import zipfile
from pathlib import Path
from vault import ROOT, LOCAL, digest, download, library, read, write

def stage():
    base = library()
    build = ROOT / "android/build/vault"
    assets = build / "assets"
    roms = assets / "roms"
    art_out = assets / "art"
    roms.mkdir(parents=True, exist_ok=True)
    art_out.mkdir(parents=True, exist_ok=True)
    results_dir = LOCAL / "native-results"
    games = read(ROOT / "library/native-catalog.json")
    bundled_art = 0
    for game in games:
        ident = game["sha256"]
        path = base / game["path"]
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(download(game, ident + path.suffix), path)
        if digest(path) != ident:
            raise ValueError("Library integrity failure: " + game["name"])
        shutil.copyfile(path, roms / ident)
        cap_png = results_dir / f"{ident}.png"
        if cap_png.is_file():
            shutil.copyfile(cap_png, art_out / f"{ident}.png")
            bundled_art += 1
    keep={g["sha256"] for g in games}
    for old in roms.iterdir():
        if old.name not in keep and old.is_file():old.unlink()
    write(assets / "catalog.json", games)
    write(base / "Metadata/catalog_provenance.json", games)
    write(base / "Metadata/game-library.json", {g['sha256']:g for g in games})
    for item in read(ROOT / "library/native-cores.json"):
        core, abi = item["core"], item["abi"]
        archive = download(item, abi + "-" + core + ".zip")
        dest = build / "jniLibs" / abi / ("lib" + core + ".so")
        dest.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(archive) as z:
            dest.write_bytes(z.read(core + "_libretro_android.so"))
    print("Prepared",len(games),"cartridges; bundled authentic art:", bundled_art)
if __name__ == "__main__":
    stage()
