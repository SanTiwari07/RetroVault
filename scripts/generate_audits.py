"""Generate development/GAME_LIBRARY_AUDIT.csv and development/ARTWORK_AUDIT.csv from real device audit outputs."""
import csv
import hashlib
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "library/native-catalog.json").read_text(encoding="utf-8"))
RESULTS = ROOT / "local/native-results"
ART_SRC = json.loads((ROOT / "library/artwork-sources.json").read_text(encoding="utf-8")) if (ROOT / "library/artwork-sources.json").exists() else {}
DEV_DIR = ROOT / "development"
DEV_DIR.mkdir(exist_ok=True)


def check_png(path: Path):
    if not path.is_file():
        return False, "Missing", 0, 0
    try:
        with Image.open(path) as im:
            w, h = im.size
            rgb = im.convert("RGB")
            colors = rgb.getcolors(maxcolors=100000)
            if colors is not None and len(colors) <= 1:
                return False, "Blank single-color", w, h
            bbox = rgb.getbbox()
            if not bbox:
                return False, "Blank black image", w, h
            crop = rgb.crop(bbox)
            inner_cols = crop.getcolors(maxcolors=100000)
            if inner_cols is not None and len(inner_cols) <= 1:
                return False, "Blank active viewport", w, h
            if inner_cols is not None:
                dominant = max(c[0] for c in inner_cols)
                if dominant >= crop.width * crop.height * 0.9995:
                    return False, "Near-blank", w, h
            return True, "Valid", w, h
    except Exception as e:
        return False, f"Corrupt: {e}", 0, 0


def main():
    game_rows = []
    art_rows = []
    png_hashes = {}

    for g in CATALOG:
        sha = g["sha256"]
        res_file = RESULTS / f"{sha}.json"
        png_file = RESULTS / f"{sha}.png"
        res = json.loads(res_file.read_text(encoding="utf-8")) if res_file.is_file() else {}
        frames = res.get("frames", 0)
        p50 = res.get("p50Ms", "")
        p95 = res.get("p95Ms", "")
        p99 = res.get("p99Ms", "")
        temp = res.get("temperatureC", "")
        launch_status = "Verified" if frames > 0 else ("Failed" if res_file.is_file() else "Not tested")

        game_rows.append({
            "sha256": sha,
            "name": g["name"],
            "platform": g["platform"],
            "core": g["core"],
            "genre": g.get("genre", ""),
            "developer": g.get("developer", ""),
            "license": g.get("license", ""),
            "size_bytes": g.get("size", 0),
            "launch_status": launch_status,
            "frames_rendered": frames,
            "p50_ms": p50,
            "p95_ms": p95,
            "p99_ms": p99,
            "battery_temp_c": temp,
        })

        valid_png, png_note, w, h = check_png(png_file)
        if valid_png:
            ph = hashlib.sha256(png_file.read_bytes()).hexdigest()
            png_hashes.setdefault(ph, []).append(g["name"])

        src_info = ART_SRC.get(sha, {})
        art_rows.append({
            "sha256": sha,
            "name": g["name"],
            "platform": g["platform"],
            "capture_method": "PixelCopy framebuffer capture" if png_file.is_file() else "Missing",
            "status": "Authentic" if valid_png else png_note,
            "width": w,
            "height": h,
            "artwork_type": src_info.get("artwork_type", "pixelcopy-emulator-capture" if png_file.is_file() else ""),
            "artwork_license": src_info.get("license", g.get("license", "")),
            "credit": src_info.get("credit", g.get("developer", "")),
            "upstream_gallery_ref": src_info.get("url", ""),
        })

    with (DEV_DIR / "GAME_LIBRARY_AUDIT.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(game_rows[0].keys()))
        w.writeheader()
        w.writerows(game_rows)

    with (DEV_DIR / "ARTWORK_AUDIT.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(art_rows[0].keys()))
        w.writeheader()
        w.writerows(art_rows)

    verified = sum(1 for r in game_rows if r["launch_status"] == "Verified")
    authentic = sum(1 for r in art_rows if r["status"] == "Authentic")
    dups = {k: v for k, v in png_hashes.items() if len(v) > 1}
    print(f"Total={len(game_rows)} | LaunchVerified={verified} | AuthenticArt={authentic} | DuplicatePNGs={len(dups)}")
    for r in art_rows:
        if r["status"] != "Authentic":
            print("  NON-AUTHENTIC ART:", r["platform"], r["name"], r["status"], r["sha256"][:12])
    for k, names in dups.items():
        print("  DUP PNG:", names)


if __name__ == "__main__":
    main()
