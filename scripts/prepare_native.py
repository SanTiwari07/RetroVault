"""Stage checksum-pinned ROMs, WebP artwork, franchise catalog, and cores for Android builds."""
import argparse
import shutil
import zipfile
from pathlib import Path
from PIL import Image
from vault import ROOT, LOCAL, digest, download, library, read, write

CORE_EDITION_NAMES = {
    "Super Tilt Bro.",
    "Nova the Squirrel",
    "31 in 1 Real Game",
    "Witch n Wiz",
    "Horizontal Shooter",
    "Dragon Blaster",
    "Pac-Man CE DX+ MD",
    "Tobu Tobu Girl",
    "Pipes 2600",
}


def stage(edition="complete"):
    base = library()
    build = ROOT / "android/build/vault"
    assets = build / "assets"
    roms = assets / "roms"
    art_out = assets / "art"
    roms.mkdir(parents=True, exist_ok=True)
    art_out.mkdir(parents=True, exist_ok=True)
    results_dir = LOCAL / "native-results"

    all_games = read(ROOT / "library/native-catalog.json")
    games = [g for g in all_games if edition == "complete" or g["name"] in CORE_EDITION_NAMES]
    bundled_art = 0
    keep_roms = set()
    keep_art = set()

    for game in games:
        ident = game["sha256"]
        path = base / game["path"]
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(download(game, ident + path.suffix), path)
        if digest(path) != ident:
            raise ValueError("Library integrity failure: " + game["name"])
        shutil.copyfile(path, roms / ident)
        keep_roms.add(ident)

        # Prefer authentic PixelCopy title/gameplay capture (or developer title PNG) encoded cleanly as WebP
        cap_png = results_dir / f"{ident}.png"
        cover_png = base / "Artwork/Covers" / f"{ident}.png"
        src_art = cap_png if cap_png.is_file() else (cover_png if cover_png.is_file() else None)
        if src_art is not None:
            webp_dest = art_out / f"{ident}.webp"
            with Image.open(src_art) as im:
                im.convert("RGB").save(webp_dest, format="WEBP", quality=88, method=4)
            keep_art.add(webp_dest.name)
            bundled_art += 1

    for old in roms.iterdir():
        if old.name not in keep_roms and old.is_file():
            old.unlink()
    for old in art_out.iterdir():
        if old.name not in keep_art and old.is_file():
            old.unlink()

    write(assets / "catalog.json", games)
    franchise_src = ROOT / "library/franchise-catalog.json"
    if franchise_src.is_file():
        shutil.copyfile(franchise_src, assets / "franchise.json")
    write(base / "Metadata/catalog_provenance.json", all_games)
    write(base / "Metadata/game-library.json", {g["sha256"]: g for g in all_games})

    for item in read(ROOT / "library/native-cores.json"):
        core, abi = item["core"], item["abi"]
        archive = download(item, abi + "-" + core + ".zip")
        dest = build / "jniLibs" / abi / ("lib" + core + ".so")
        dest.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(archive) as z:
            dest.write_bytes(z.read(core + "_libretro_android.so"))

    print(f"Prepared [{edition}] {len(games)} cartridges; bundled WebP art: {bundled_art}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--edition", choices=["complete", "core"], default="complete")
    stage(p.parse_args().edition)
