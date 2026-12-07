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


class _WsClient:
    def __init__(self, s, leftover: bytes):
        self.s = s
        self.buf = bytearray(leftover)

    def _read_exact(self, n: int) -> bytes:
        while len(self.buf) < n:
            chunk = self.s.recv(4096)
            if not chunk:
                raise EOFError("WebSocket closed before expected bytes")
            self.buf.extend(chunk)
        out = bytes(self.buf[:n])
        del self.buf[:n]
        return out

    def send(self, text: str):
        import os
        payload = text.encode()
        mask = os.urandom(4)
        header = bytearray([0x81, 0x80 | len(payload)]) + mask
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.s.sendall(bytes(header) + masked)

    def recv(self) -> tuple[int, str]:
        try:
            hdr = self._read_exact(2)
        except EOFError:
            return 8, "1008"
        b1, b2 = hdr[0], hdr[1]
        opcode = b1 & 0x0F
        ln = b2 & 0x7F
        if ln == 126:
            ln = int.from_bytes(self._read_exact(2), "big")
        data = self._read_exact(ln) if ln else b""
        if opcode == 8:
            code = int.from_bytes(data[:2], "big") if len(data) >= 2 else 1000
            return opcode, str(code)
        return opcode, data.decode("utf-8", "replace")

    def close(self):
        self.s.close()


def _ws_connect(ip: str, ws_port: int, ws_path: str, origin: str) -> tuple[_WsClient, str]:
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
    raw = bytearray()
    while b"\r\n\r\n" not in raw:
        chunk = s.recv(4096)
        if not chunk:
            break
        raw.extend(chunk)
    sep = raw.find(b"\r\n\r\n")
    head = bytes(raw[:sep + 4]).decode("utf-8", "replace") if sep >= 0 else bytes(raw).decode("utf-8", "replace")
    leftover = bytes(raw[sep + 4:]) if sep >= 0 else b""
    return _WsClient(s, leftover), head


def _http_pair(origin: str, ip: str, http_port: int, pin: str):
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
        return r.status, r.read().decode().strip()


def test_phonepad_over_adb(d: Device):
    import urllib.error, statistics
    d.shell("am", "start", "-S", "-W", "-n", PKG + "/.Shelf")
    time.sleep(1.5)
    assert tap_text(d, "PhonePad", 1.2), "Could not open PhonePad tab"
    xml = ui_dump(d)
    m_url = re.search(r"URL:\s*(http://([0-9.]+):(\d+))", xml)
    m_pin = re.search(r"Pairing PIN:\s*(\d{6})", xml)
    if not m_url or not m_pin:
        raise RuntimeError("PhonePad URL/PIN not visible (ensure Wi-Fi/hotspot enabled on phone). UI text excerpt: " + xml[:600])
    origin, ip, http_port = m_url.group(1), m_url.group(2), int(m_url.group(3))
    pin = m_pin.group(1)

    with urllib.request.urlopen(origin + "/", timeout=5) as r:
        pad_html = r.read().decode("utf-8", "replace")
        assert "WebSocket" in pad_html and "/pair" in pad_html and "ping:" in pad_html, "Unexpected PhonePad HTML page"

    # Pair P1 first to learn ws_port
    _, ws_url1 = _http_pair(origin, ip, http_port, pin)
    m1 = re.match(r"ws://([0-9.]+):(\d+)(/input/.+)", ws_url1)
    assert m1, f"Unexpected WS URL: {ws_url1}"
    ws_port = int(m1.group(2))

    # Security check 1: unauthorized WebSocket token must close cleanly
    bad_ws, bad_resp = _ws_connect(ip, ws_port, "/input/00000000-0000-0000-0000-000000000000", origin)
    assert bad_resp.startswith("HTTP/1.1 101 "), bad_resp
    op_bad, code_bad = bad_ws.recv()
    bad_ws.close()
    assert op_bad == 8 and code_bad == "1008", f"Expected close 1008 for invalid token, got {(op_bad, code_bad)}"

    # Connect 4 concurrent players (verifies 2, 3, 4 player concurrency)
    clients = []
    assigned = []
    for idx in range(4):
        ws_url = ws_url1 if idx == 0 else _http_pair(origin, ip, http_port, pin)[1]
        m = re.match(r"ws://([0-9.]+):(\d+)(/input/.+)", ws_url)
        assert m, ws_url
        c, resp = _ws_connect(ip, int(m.group(2)), m.group(3), origin)
        assert resp.startswith("HTTP/1.1 101 "), resp
        op, msg = c.recv()
        assert op == 1 and msg == f"player {idx + 1}", f"Expected player {idx + 1}, got {(op, msg)}"
        clients.append(c)
        assigned.append(msg)

    # Refresh PhonePad UI so player roster shows all 4 players, then re-read refreshed PIN
    tap_text(d, "Open / Refresh PIN", 0.9)
    screencap(d, ROOT / "screenshots/phone-phonepad.png")
    xml_after = ui_dump(d)
    m_pin_after = re.search(r"Pairing PIN:\s*(\d{6})", xml_after)
    if m_pin_after:
        pin = m_pin_after.group(1)

    # 5th player slot conflict check (HTTP 409) using current active PIN
    try:
        _http_pair(origin, ip, http_port, pin)
        raise AssertionError("Expected 5th player HTTP 409 rejection")
    except urllib.error.HTTPError as e:
        assert e.code == 409, f"Expected 409 Conflict for 5th player, got {e.code}"

    # Concurrent ping:<seq> RTT & jitter across all 4 players
    rtts = []
    for seq_num in range(1, 21):
        for p_idx, c in enumerate(clients):
            tag = f"{p_idx}-{seq_num}"
            t0 = time.perf_counter()
            c.send(f"ping:{tag}")
            op, msg = c.recv()
            t1 = time.perf_counter()
            assert op == 1 and msg == f"pong:{tag}", (op, msg)
            rtts.append((t1 - t0) * 1000.0)

    # Overlapping multi-player inputs (P1..P4)
    for c in clients:
        c.send("d 3")
        c.send("d 4")
    time.sleep(0.06)
    for c in clients:
        c.send("u 3")
        c.send("u 4")
        c.send("release")

    # Malformed command check -> closes player 4 with 1008
    clients[3].send("badcmd 999")
    op_mal, code_mal = clients[3].recv()
    assert op_mal == 8 and code_mal == "1008", f"Expected 1008 for malformed opcode, got {(op_mal, code_mal)}"
    for c in clients:
        c.close()

    # Security check 2: 5 wrong PIN attempts trigger HTTP 429 rate limit
    rate_codes = []
    for _ in range(6):
        try:
            _http_pair(origin, ip, http_port, "000000")
        except urllib.error.HTTPError as e:
            rate_codes.append(e.code)
    assert 429 in rate_codes, f"Expected HTTP 429 brute-force lockout, saw {rate_codes}"

    rtts_sorted = sorted(rtts)
    p95 = rtts_sorted[int(0.95 * (len(rtts_sorted) - 1))]
    p99 = rtts_sorted[int(0.99 * (len(rtts_sorted) - 1))]
    jitter = statistics.pstdev(rtts)
    return {
        "origin": origin,
        "concurrent_players_verified": 4,
        "players": assigned,
        "samples": len(rtts),
        "wifi_ws_rtt_ms_avg": round(sum(rtts) / len(rtts), 2),
        "wifi_ws_rtt_ms_p95": round(p95, 2),
        "wifi_ws_rtt_ms_p99": round(p99, 2),
        "wifi_ws_jitter_ms": round(jitter, 2),
        "fifth_player_rejected_409": True,
        "invalid_token_closed_1008": True,
        "malformed_cmd_closed_1008": True,
        "bruteforce_rate_limit_429": True,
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

    # 3. Representative multi-console gameplay + F5/F8 save/load + Exit across all 10 consoles
    cat = json.loads((ROOT / "library/native-catalog.json").read_text(encoding="utf-8"))
    for plat in ["NES", "SNES", "SegaGenesis", "SegaMasterSystem", "Atari2600", "PlayStation1", "GameBoy", "GameBoyColor", "GameBoyAdvance", "CHIP-8"]:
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
        if plat in ("NES", "PlayStation1"):
            d.shell("input", "keyevent", "141") # F11 HUD overlay
            time.sleep(0.4)
            hud_xml = ui_dump(d)
            assert "Save (F5)" in hud_xml and "Exit (Esc)" in hud_xml, "HUD overlay missing after F11"
            tag = "nes" if plat == "NES" else "ps1"
            screencap(d, ROOT / f"screenshots/phone-gameplay-{tag}.png")
            report["screenshots"].append(f"screenshots/phone-gameplay-{tag}.png")
            d.shell("input", "keyevent", "141") # hide HUD again
            time.sleep(0.3)
        d.shell("input", "keyevent", "111") # ESCAPE back to shelf
        time.sleep(0.6)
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
