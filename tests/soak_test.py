"""Sustained real-device gameplay soak and thermal stability benchmark for RetroVault."""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from vault import LOCAL, Device, write

PKG = "org.retrovault.console"


def read_battery_temp_c(d: Device) -> float:
    out = d.shell("dumpsys", "battery")
    for line in out.splitlines():
        s = line.strip()
        if s.startswith("temperature:"):
            return int(s.split(":")[1].strip()) / 10.0
    return -1.0


def read_thermal_status(d: Device) -> str:
    out = d.shell("dumpsys", "thermalservice", check=False)
    for line in out.splitlines():
        if "Thermal Status:" in line:
            return line.strip()
    return "unknown"


def read_meminfo(d: Device) -> dict:
    out = d.shell("dumpsys", "meminfo", PKG, check=False)
    res = {}
    for line in out.splitlines():
        s = line.strip()
        if s.startswith("TOTAL PSS:"):
            parts = s.split()
            res["total_pss_kib"] = int(parts[2])
            if "TOTAL RSS:" in s:
                idx = parts.index("RSS:") + 1
                res["total_rss_kib"] = int(parts[idx])
    return res


def run_soak(duration_minutes: int = 10):
    d = Device()
    cat = json.loads((ROOT / "library/native-catalog.json").read_text(encoding="utf-8"))
    # Representative demanding subset across 8-bit, 16-bit, and 3D PS1
    picks = []
    for plat in ["NES", "SNES", "SegaGenesis", "PlayStation1"]:
        g = next((x for x in cat if x["platform"] == plat), None)
        if g:
            picks.append(g)

    samples = []
    slice_sec = (duration_minutes * 60) // max(1, len(picks))
    started = time.time()

    for g in picks:
        ident = g["sha256"]
        d.shell("am", "start", "-S", "-W", "-n", PKG + "/.Shelf", "--es", "game", ident)
        time.sleep(2.0)
        loops = max(1, slice_sec // 60)
        for minute_idx in range(loops):
            # Send periodic controller input to keep gameplay active
            for _ in range(3):
                d.shell("input", "keyevent", "22")
                time.sleep(0.2)
                d.shell("input", "keyevent", "96")
                time.sleep(19.5)
            temp_c = read_battery_temp_c(d)
            thermal = read_thermal_status(d)
            mem = read_meminfo(d)
            pid = d.shell("pidof", PKG, check=False)
            sample = {
                "elapsed_s": round(time.time() - started, 1),
                "platform": g["platform"],
                "game": g["name"],
                "battery_temp_c": temp_c,
                "thermal": thermal,
                "pid_alive": bool(pid),
                **mem,
            }
            samples.append(sample)
            print("SOAK", sample, flush=True)
            if not pid:
                raise RuntimeError(f"App process crashed during {g['name']} soak!")
            if temp_c >= 42.0:
                print(f"STOPPED EARLY at {temp_c} C (>= 42.0 C safety guard)", flush=True)
                d.shell("input", "keyevent", "111")
                report = {"duration_minutes_target": duration_minutes, "aborted_thermal": True, "samples": samples}
                write(LOCAL / "soak-report.json", report)
                return report
        d.shell("input", "keyevent", "111")
        time.sleep(0.8)

    report = {
        "duration_minutes_target": duration_minutes,
        "elapsed_s": round(time.time() - started, 1),
        "aborted_thermal": False,
        "crashes": 0,
        "max_temp_c": max(s["battery_temp_c"] for s in samples),
        "max_pss_mib": round(max(s.get("total_pss_kib", 0) for s in samples) / 1024.0, 1),
        "samples": samples,
    }
    write(LOCAL / "soak-report.json", report)
    print("SOAK COMPLETE:", json.dumps({k: v for k, v in report.items() if k != "samples"}, indent=2))
    return report


if __name__ == "__main__":
    mins = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    run_soak(mins)
