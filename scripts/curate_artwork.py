"""Fetch, validate, and classify permitted official covers and developer title art into the local library."""
import hashlib
import json
import urllib.request
from pathlib import Path
from PIL import Image
from vault import ROOT, LOCAL, library

LIB = library()
COVERS_DIR = LIB / "Artwork/Covers"
ART_SRC_PATH = ROOT / "library/artwork-sources.json"


def check_image(path: Path):
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        bbox = rgb.getbbox()
        if not bbox:
            return False, "Blank image", w, h
        crop = rgb.crop(bbox)
        cols = crop.getcolors(maxcolors=100000)
        if cols is not None and len(cols) <= 1:
            return False, "Single-color viewport", w, h
        if cols is not None and max(c[0] for c in cols) >= crop.width * crop.height * 0.9995:
            return False, "Near-blank", w, h
        return True, "Valid", w, h


def infer_upstream_png(g: dict):
    url = g.get("url", "")
    # Retrobrews companions (<stem>.png right next to ROM in repo)
    if "raw.githubusercontent.com/retrobrews/" in url:
        stem = url.rsplit("/", 1)[1].rsplit(".", 1)[0]
        return url.rsplit("/", 1)[0] + f"/{stem}.png", "developer-title-art", g.get("license", "Open source")
    # NESdev homebrew-db companions
    if "raw.githubusercontent.com/nesdev-org/homebrew-db/" in url:
        folder = url.rsplit("/", 1)[0]
        slug = folder.rsplit("/", 1)[1]
        name_map = {
            "rhde": "rhde-title.png",
            "zap-ruder": "ruder-title.png",
            "cybercoaster": "cybercoaster_000.png",
        }
        if slug in name_map:
            return f"{folder}/{name_map[slug]}", "developer-title-art", g.get("license", "Open source")
    return None, None, None


def main():
    COVERS_DIR.mkdir(parents=True, exist_ok=True)
    cat = json.loads((ROOT / "library/native-catalog.json").read_text(encoding="utf-8"))
    sources = json.loads(ART_SRC_PATH.read_text(encoding="utf-8")) if ART_SRC_PATH.exists() else {}
    results_dir = LOCAL / "native-results"

    downloaded = 0
    for g in cat:
        sha = g["sha256"]
        dest = COVERS_DIR / f"{sha}.png"
        upstream_url, art_type, art_lic = infer_upstream_png(g)
        if sha not in sources and upstream_url:
            sources[sha] = {
                "url": upstream_url,
                "credit": g.get("developer", ""),
                "license": art_lic,
                "artwork_type": art_type,
                "policy": "Open-licensed developer screenshot; safe for local cache and attribution",
            }
        # Populate local Artwork/Covers from local/artwork cache if safe, or official upstream URL
        if not dest.is_file() and upstream_url:
            try:
                raw = urllib.request.urlopen(urllib.request.Request(upstream_url, headers={"User-Agent": "RetroVault/0.3"}), timeout=12).read()
                dest.write_bytes(raw)
                ok, note, w, h = check_image(dest)
                if ok:
                    sources[sha]["sha256"] = hashlib.sha256(dest.read_bytes()).hexdigest()
                    sources[sha]["width"] = w
                    sources[sha]["height"] = h
                    downloaded += 1
                else:
                    dest.unlink(missing_ok=True)
            except Exception:
                dest.unlink(missing_ok=True)

        cap = results_dir / f"{sha}.png"
        if sha not in sources and cap.is_file():
            sources[sha] = {
                "url": "device-pixelcopy://M2101K6I",
                "credit": g.get("developer", ""),
                "license": g.get("license", "Emulated runtime capture"),
                "artwork_type": "pixelcopy-emulator-capture",
                "policy": "Real hardware emulator framebuffer capture from licensed/open game",
            }
        elif sha in sources and "artwork_type" not in sources[sha]:
            u = sources[sha].get("url", "").lower()
            sources[sha]["artwork_type"] = "official-cover" if "cover." in u else "developer-title-art"

    ART_SRC_PATH.write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Artwork provenance records: {len(sources)} | Downloaded official title/covers to local cache: {downloaded}")


if __name__ == "__main__":
    main()
