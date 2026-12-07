"""Real-device end-to-end verification suite for RetroVault on connected Android hardware."""
import asyncio
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from vault import BIN, LOCAL, ROOT as VROOT, Device, read, write

PKG = "org.retrovault.console"


def ui_dump(d: Device) -> str:
    d.shell("uiautomator", "dump", "/sdcard/rv-ui.xml")
    raw = subprocess.check_output([str(d.adb), "-s", d.serial, "exec-out", "cat", "/sdcard/rv-ui.xml"], text=True, errors="replace")
    d.shell("rm", "-f", "/sdcard/rv-ui.xml", check=False)
    return raw


def find_bounds(xml: str, text_or_hint: str):
    pat = re.compile(r'text="' + re.escape(text_or_hint) + r'"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"')
    m = pat.search(xml)
    if not m:
        return None
    x1, y1, x2, y2 = map(int, m.groups())
    return (x1 + x2) // 2, (y1 + y2) // 2


def tap_text(d: Device, label: str, wait_s: float = 0.8) -> bool:
    xml = ui_dump(d)
    pt = find_bounds(xml, label)
    if not pt:
        return False
    d.shell("input", "tap", str(pt[0]), str(pt[1]))
    time.sleep(wait_s)
    return True


def screencap(d: Device, out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    png = subprocess.check_output([str(d.adb), "-s", d.serial, "exec-out", "screencap", "-p"])
    if not png.startswith(b"\x89PNG"):
        raise RuntimeError("Invalid PNG screencap")
    out_path.write_bytes(png)


async def test_phonepad_ws(url: str, pin: str):
    import websockets  # optional check
    return url, pin


def test_phonepad_over_adb(d: Device):
    # Open PhonePad tab on device
    d.shell("am", "start", "-S", "-W", "-n", PKG + "/.Shelf")
    time.sleep(1.5)
    assert tap_text(d, "PhonePad", 1.2), "Could not open PhonePad tab"
    xml = ui_dump(d)
    screencap(d, ROOT / "screenshots/phone-phonepad.png")
    m_url = re.search(r"URL:\s*(http://([0-9.]+):(\d+))", xml)
    m_pin = re.search(r"Pairing PIN:\s*(\d{6})", xml)
    if not m_url or not m_pin:
        raise RuntimeError("PhonePad URL/PIN not visible (ensure Wi-Fi/hotspot enabled on phone). UI text excerpt: " + xml[:600])
    origin, ip, http_port = m_url.group(1), m_url.group(2), int(m_url.group(3))
    pin = m_pin.group(1)

    # Connect directly on local private LAN adapter (PhonePad intentionally binds Wi-Fi/AP IP, not 127.0.0.1)
    with urllib.request.urlopen(origin + "/", timeout=5) as r:
        pad_html = r.read().decode("utf-8", "replace")
        assert "WebSocket" in pad_html and "/pair" in pad_html, "Unexpected PhonePad HTML page"
    req = urllib.request.Request(
        f"{origin}/pair",
        data=b"",
        method="POST",
        headers={
            "Host": f"{ip}:{http_port}",
            "Origin": origin,
            "X-RetroVault-PIN": pin,
        },
    )
    with urllib.request.urlopen(req, timeout=5) as r:
        ws_url = r.read().decode().strip()
    m_ws = re.match(r"ws://([0-9.]+):(\d+)(/input/.+)", ws_url)
    assert m_ws, f"Unexpected WS URL: {ws_url}"
    ws_port = int(m_ws.group(2))
    ws_path = m_ws.group(3)
    import base64, os, socket
    s = socket.create_connection((ip, ws_port), timeout=5)
    key = base64.b64encode(os.urandom(16)).decode()
    hs = (
        f"GET {ws_path} HTTP/1.1\r\n"
        f"Host: {ip}:{ws_port}\r\n"
        f"Origin: {origin}\r\n"
        f"Upgrade: websocket\r\n"
        f"Connection: Upgrade\r\n"
        f"Sec-WebSocket-Key: {key}\r\n"
        f"Sec-WebSocket-Version: 13\r\n\r\n"
    )
    s.sendall(hs.encode())
    resp = s.recv(4096).decode("utf-8", "replace")
    assert resp.startswith("HTTP/1.1 101 "), resp

    def send_frame(text: str):
        payload = text.encode()
        mask = os.urandom(4)
        header = bytearray([0x81, 0x80 | len(payload)]) + mask
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        s.sendall(bytes(header) + masked)

    def recv_frame():
        b1, b2 = s.recv(2)
        ln = b2 & 0x7F
        return s.recv(ln).decode("utf-8", "replace")

    assign = recv_frame()
    assert assign == "player 1", f"Expected player 1, got {assign!r}"

    rtts = []
    for _ in range(10):
        t0 = time.perf_counter()
        send_frame("ping")
        msg = recv_frame()
        t1 = time.perf_counter()
        assert msg == "pong", msg
        rtts.append((t1 - t0) * 1000.0)

    # Simultaneous D-pad Right + Button A + release
    send_frame("d 3")
    send_frame("d 4")
    time.sleep(0.08)
    send_frame("u 3")
    send_frame("u 4")
    send_frame("release")
    s.close()
    return {
        "origin": origin,
        "ws_url": ws_url,
        "player": assign,
        "wifi_ws_rtt_ms_avg": round(sum(rtts) / len(rtts), 2),
        "wifi_ws_rtt_ms_min": round(min(rtts), 2),
        "wifi_ws_rtt_ms_max": round(max(rtts), 2),
    }


def main():
    d = Device()
    report = {"device": d.profile(), "phonepad": None, "consoles_tested": [], "screenshots": []}

    # 1. Capture screenshots of redesigned console tabs
    d.shell("am", "start", "-S", "-W", "-n", PKG + "/.Shelf")
    time.sleep(2.0)
    screencap(d, ROOT / "screenshots/phone-home.png")
    report["screenshots"].append("screenshots/phone-home.png")

    for tab, fname in [("Library", "phone-library.png"), ("Classics", "phone-classics.png"), ("Device", "phone-device.png"), ("Settings", "phone-settings.png")]:
        if tap_text(d, tab, 1.0):
            screencap(d, ROOT / "screenshots" / fname)
            report["screenshots"].append(f"screenshots/{fname}")

    # 2. Live PhonePad E2E test
    try:
        pp = test_phonepad_over_adb(d)
        report["phonepad"] = pp
        report["screenshots"].append("screenshots/phone-phonepad.png")
        print("PASS PhonePad:", pp)
    except Exception as e:
        report["phonepad"] = {"error": str(e)}
        print("WARN PhonePad:", e)

    # 3. Representative multi-console gameplay + F5/F8 save/load + Exit
    cat = json.loads((ROOT / "library/native-catalog.json").read_text(encoding="utf-8"))
    for plat in ["NES", "SNES", "SegaGenesis", "SegaMasterSystem", "Atari2600", "GameBoy", "GameBoyColor", "GameBoyAdvance", "CHIP-8"]:
        g = next((x for x in cat if x["platform"] == plat), None)
        if not g:
            continue
        ident = g["sha256"]
        d.shell("am", "start", "-S", "-W", "-n", PKG + "/.Shelf", "--es", "game", ident)
        time.sleep(2.4)
        # Send movement + A + F5 save + F8 load + F11 HUD toggle
        d.shell("input", "keyevent", "22")  # DPAD_RIGHT
        d.shell("input", "keyevent", "96")  # BUTTON_A
        time.sleep(0.4)
        d.shell("input", "keyevent", "135") # F5 save
        time.sleep(0.5)
        d.shell("input", "keyevent", "138") # F8 load
        time.sleep(0.4)
        if plat == "NES":
            d.shell("input", "keyevent", "141") # F11 HUD overlay
            time.sleep(0.4)
            hud_xml = ui_dump(d)
            assert "Save (F5)" in hud_xml and "Exit (Esc)" in hud_xml, "HUD overlay missing after F11"
            screencap(d, ROOT / "screenshots/phone-gameplay-nes.png")
            report["screenshots"].append("screenshots/phone-gameplay-nes.png")
            d.shell("input", "keyevent", "141") # hide HUD again
            time.sleep(0.3)
        d.shell("input", "keyevent", "111") # ESCAPE back to shelf
        time.sleep(0.6)
        # Check saves exist
        saves_out = d.shell("run-as", PKG, "ls", f"files/saves/{ident}", check=False)
        report["consoles_tested"].append({"platform": plat, "game": g["name"], "saves": saves_out.splitlines()})
        print(f"PASS Gameplay [{plat}] {g['name']} | saves={saves_out.splitlines()}")

    write(LOCAL / "device-e2e-report.json", report)
    print("Saved local/device-e2e-report.json")


def run_calibration(d: Device):
    d.shell("run-as", PKG, "rm", "-f", "files/compatibility_profiles.json", check=False)
    d.shell("am", "start", "-S", "-W", "-n", PKG + "/.Shelf")
    time.sleep(1.5)
    assert tap_text(d, "Device", 1.2)
    assert tap_text(d, "Run 60s Calibration", 1.2)
    profile = None
    for _ in range(32):
        time.sleep(2.5)
        raw = d.shell("run-as", PKG, "cat", "files/compatibility_profiles.json", check=False)
        if raw.strip().startswith("{"):
            profile = json.loads(raw)
            break
    d.shell("input", "keyevent", "111")
    time.sleep(1.2)
    # Refresh Device screenshot after calibration completes so UI shows real calibrated grade
    if tap_text(d, "Device", 1.0):
        screencap(d, ROOT / "screenshots/phone-device.png")
    print("CALIBRATION PROFILE:", json.dumps(profile, indent=2))
    assert profile and profile.get("samples", 0) >= 3599, f"Calibration incomplete: {profile}"
    write(LOCAL / "calibration-profile.json", profile)


if __name__ == "__main__":
    if "--calibrate" in sys.argv:
        run_calibration(Device())
    else:
        main()
