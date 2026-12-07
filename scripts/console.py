"""User entry points. The host selects content and mirrors the phone."""
import argparse
import datetime
import msvcrt
import os
import subprocess
import sys
import time
import zipfile
from pathlib import Path

from vault import (BIN, CACHE, LOCAL, PKG, REMOTE, ROOT, Device, bridge, digest,
                   import_game, library, prepare, read, safe_member, settings,
                   starter, sync, write)

DATA = ("Saves","SaveStates","Favorites","Configurations","Playlists","BIOS","Artwork","Screenshots","Licenses")


def stamp():
    return datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")


def backup(base, games=False, phone=True):
    stage = base / "Backups" / ("phone-" + stamp())
    if phone:
        device = Device()
        has_chrome = device.shell(f"[ -f {REMOTE}/.retrovault-v1 ] && echo yes",check=False) == "yes"
        has_native = device.shell("pm","path",NATIVE_PACKAGE,check=False).startswith("package:")
        if not has_chrome and not has_native:
            raise ValueError("Run Setup on the selected phone first.")
        stage.mkdir(parents=True, exist_ok=True)
        if has_chrome:
            for folder in ("Saves","SaveStates","Favorites","Configurations","Playlists"):
                device.call("pull",REMOTE+"/"+folder,stage,check=False)
        if has_native:
            native_stage = stage / "native"
            native_stage.mkdir(parents=True, exist_ok=True)
            out_tar = native_stage / "saves.tar"
            proc = subprocess.run([str(device.adb), "-s", device.serial, "exec-out", "run-as", NATIVE_PACKAGE, "tar", "-cf", "-", "files/saves", "files/compatibility_profiles.json"], capture_output=True)
            if proc.returncode == 0 and proc.stdout:
                out_tar.write_bytes(proc.stdout)
    path = base/"Backups"/("RetroVault-"+stamp()+".zip")
    folders = list(DATA) + (["Games"] if games else [])
    with zipfile.ZipFile(path.with_suffix(".partial"),"x",zipfile.ZIP_DEFLATED) as archive:
        for folder in folders:
            for item in (base/folder).rglob("*"):
                if item.is_file() and not item.is_symlink():
                    archive.write(item,"host/"+item.relative_to(base).as_posix())
        if (base/"game-library.json").exists():
            archive.write(base/"game-library.json","host/game-library.json")
        for item in stage.rglob("*"):
            if item.is_file():
                archive.write(item,"phone/"+item.relative_to(stage).as_posix())
    path.with_suffix(".partial").rename(path)
    print(path)
    return path


def restore(base, path):
    destination = base/"Backups"/("restored-"+stamp())
    with zipfile.ZipFile(path) as archive:
        entries=archive.infolist()
        if len(entries)>25000 or sum(i.file_size for i in entries)>8*1024**3:
            raise ValueError("Backup exceeds restore limits.")
        seen=set()
        for entry in entries:
            parts=entry.filename.split("/")
            if (not safe_member(entry) or len(parts)<2 or parts[0] not in ("host","phone")
                    or parts[1] not in (*DATA,"Games","game-library.json","native") or "\\" in entry.filename
                    or any(not p or p in (".","..") or p.endswith((" ",".")) or Path(p).is_reserved() for p in parts)
                    or entry.filename.casefold() in seen):
                raise ValueError("Unexpected backup path.")
            seen.add(entry.filename.casefold())
        if archive.testzip():
            raise ValueError("Archive integrity check failed.")
        archive.extractall(destination)
    # Merge missing host files only. Keep divergent versions in the recovery folder.
    import shutil
    for source in (destination/"host").rglob("*"):
        if source.is_file():
            target=base/source.relative_to(destination/"host")
            if not target.resolve().is_relative_to(base):
                raise ValueError("Destination leaves library.")
            if not target.exists():
                target.parent.mkdir(parents=True,exist_ok=True)
                with target.open("xb") as out, source.open("rb") as src:
                    shutil.copyfileobj(src,out)
    print("Recovered files and conflicting versions:",destination)
    return destination


NATIVE_PACKAGE="org.retrovault.console"

def sync_native_imports(base, device):
    """Keep desktop imports available to the native app in its own external files area."""
    bundled={g["sha256"] for g in read(ROOT/"library/native-catalog.json",[])}
    imported=[]
    dest="/sdcard/Android/data/"+NATIVE_PACKAGE+"/files/desktop"
    device.shell("mkdir","-p",dest)
    for ident,game in read(base/"game-library.json",{}).items():
        if ident in bundled:
            continue
        if len(ident)!=64 or any(ch not in "0123456789abcdef" for ch in ident):
            raise ValueError("Invalid desktop cartridge identity.")
        rel = game.get("path", f"Games/NES/{ident}.nes")
        path = base / rel
        if not path.is_file() or digest(path)!=ident:
            raise ValueError("A desktop import changed or is missing. Run Game Doctor.")
        ext = path.suffix.lower()
        core = game.get("core", "fceumm")
        if core == "JSNES 3.1.0":
            core = "fceumm"
        device.call("push","--sync",path,dest+"/"+ident+ext)
        imported.append({**game,"path":ident+ext,"desktop":True,"core":core,
                         "developer":game.get("developer","Local import"),"genre":game.get("genre","Imported"),
                         "license":game.get("license","User-provided cartridge")})
    index=LOCAL/"desktop-imports.json"
    write(index,imported)
    device.call("push",index,dest+"/catalog.next")
    device.shell("mv",dest+"/catalog.next",dest+"/catalog.json")
    covers_dir = base / "Artwork/Covers"
    if covers_dir.is_dir():
        art_dest = "/sdcard/Android/data/"+NATIVE_PACKAGE+"/files/artwork"
        device.shell("mkdir","-p",art_dest)
        for png in sorted(covers_dir.glob("*.png")):
            device.call("push","--sync",png,art_dest+"/"+png.name)

def mirror(device):
    opts=settings()
    cmd=[str(BIN/"scrcpy.exe"),"-s", device.serial,"--stay-awake","--window-title=RetroVault","--keyboard=uhid","--mouse="+opts.get("mouse","uhid"),"--shortcut-mod=lalt,lsuper","--no-clipboard-autosync",f"--max-size={int(opts.get('max_size',1280))}",f"--video-bit-rate={opts.get('bit_rate','8M')}",f"--max-fps={int(opts.get('max_fps',60))}"]
    if opts.get("fullscreen", True):
        cmd.append("--fullscreen")
    if opts.get("orientation"):
        cmd.append("--orientation="+str(opts["orientation"]))
    audio=opts.get("audio","phone")
    cmd.append("--no-audio" if audio=="phone" else "--audio-source="+audio)
    if "x" in opts:
        cmd.extend(["--window-x="+str(int(opts["x"])),"--window-y="+str(int(opts["y"]))])
    if opts.get("screen_off"):
        cmd.append("--turn-screen-off")
    env=dict(os.environ,ADB=str(BIN/"adb.exe"),SDL_VIDEO_MINIMIZE_ON_FOCUS_LOSS="0")
    # scrcpy output can contain the device serial. Keep the console private.
    with (LOCAL/"mirror-session.tmp").open("w",encoding="utf8") as out:
        rc=subprocess.run(cmd,env=env,stdout=out,stderr=out).returncode
    tmp=LOCAL/"mirror-session.tmp"
    summary=[line.replace(device.serial,"[device]") for line in tmp.read_text(encoding="utf8",errors="replace").splitlines() if any(token in line for token in ("ERROR","WARN","Texture:","Renderer:"))]
    tmp.unlink(missing_ok=True)
    write(LOCAL/"mirror-report.json",{"exit":rc,"messages":summary})
    if rc:
        raise ValueError("Mirror ended. Check the USB cable and local/mirror-report.json.")


def doctor(base):
    failed=[]
    index=read(base/"game-library.json",{})
    for key,game in index.items():
        rel=game.get("path","Games/NES/"+key+".nes")
        path=base/rel
        if not path.resolve().is_relative_to(base) or not path.is_file() or digest(path)!=key:
            failed.append(game["name"])
    native_cat=read(ROOT/"library/native-catalog.json",[])
    print(f"{len(index)} desktop-indexed cartridges; {len(native_cat)} curated native catalog titles; {len(failed)} missing or changed.")
    if failed:
        raise ValueError("Repair from your original copy: "+", ".join(failed))
    p=Device().profile()
    has_native=Device().shell("pm","path",NATIVE_PACKAGE,check=False).startswith("package:")
    print(p["model"],"Android",p["android"],"Thermal status",p["thermal"],"Native host installed:",has_native)
    print("Emulator:", "LibretroDroid (native) + JSNES 3.1.0 (browser fallback)" if has_native else "JSNES 3.1.0 in Android Chrome")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("action")
    parser.add_argument("paths",nargs="*")
    parser.add_argument("--games",action="store_true")
    args=parser.parse_args()
    base=library()
    LOCAL.mkdir(exist_ok=True)
    if args.action=="setup":
        bridge()
        device=Device()
        profile=device.profile()
        apk = next((p for p in [
            ROOT / "dist/RetroVault-v0.3.0-Complete-release.apk",
            ROOT / "dist/RetroVault-v0.3.0-Core-arm64-release.apk",
            ROOT / "android/build/outputs/apk/complete/release/RetroVault-complete-release.apk",
            ROOT / "android/build/outputs/apk/core/release/RetroVault-core-release.apk",
            ROOT / "android/build/outputs/apk/complete/debug/RetroVault-complete-debug.apk",
            ROOT / "android/build/outputs/apk/debug/RetroVault-debug.apk",
        ] if p.is_file()), None)
        if apk is not None:
            device.call("install","-r",apk)
            sync_native_imports(base,device)
            device.shell("am","start","-S","-W","-n",NATIVE_PACKAGE+"/.Shelf")
            write(LOCAL/"installation.json",{"engine":"LibretroDroid 0.13.2 (patched)","bridge":"scrcpy 5.0.1","native_package":NATIVE_PACKAGE,"library":str(base)})
            print("Native RetroVault console APK installed and launched cleanly.")
            return
        if device.shell("pm","path",NATIVE_PACKAGE,check=False).startswith("package:"):
            sync_native_imports(base,device)
            device.shell("am","start","-S","-W","-n",NATIVE_PACKAGE+"/.Shelf")
            write(LOCAL/"installation.json",{"engine":"LibretroDroid 0.13.2 (patched)","bridge":"scrcpy 5.0.1","native_package":NATIVE_PACKAGE,"library":str(base)})
            print("Native RetroVault console verified on device.")
            return
        if not device.shell("pm","path","com.android.chrome",check=False):
            raise ValueError("Android Chrome is required when installing without the native APK.")
        starter(base)
        prepare(base,device)
        sync(base,device)
        from phone_web import engine
        engine()
        write(LOCAL/"installation.json",{"engine":"JSNES 3.1.0","bridge":"scrcpy 5.0.1","phone_folder":REMOTE,"library":str(base)})
        if any(int(v.split(":")[-1])>=3 for v in profile["thermal"]):
            raise ValueError("Android reports high thermal load. Let the phone cool before the setup test.")
        from phone_web import session
        with session(base,device,smoke=True) as done:
            if not done.wait(60):
                raise ValueError("Setup test timed out. Unlock the phone, open Chrome and retry Setup.")
            time.sleep(2)
        print("USB gaming library ready. The phone rendered 120 NES frames.")
    elif args.action=="profile":
        print(Device().profile())
    elif args.action=="starter":
        starter(base)
    elif args.action=="sync":
        device=Device()
        prepare(base,device)
        sync(base,device)
        if device.shell("pm","path",NATIVE_PACKAGE,check=False).startswith("package:"):
            sync_native_imports(base,device)
    elif args.action=="play":
        device=Device()
        if device.shell("pm","path",NATIVE_PACKAGE,check=False).startswith("package:"):
            sync_native_imports(base,device)
            device.shell("am","start","-n",NATIVE_PACKAGE+"/.Shelf")
            mirror(device)
            return
        from phone_web import session
        prepare(base,device)
        sync(base,device)
        with session(base,device):
            mirror(device)
    elif args.action=="import":
        for path in (list(map(Path,args.paths)) or sorted((base/"Imports").iterdir())):
            print("Indexed:",import_game(base,path)["name"])
        device=Device()
        if device.shell("pm","path",NATIVE_PACKAGE,check=False).startswith("package:"):
            sync_native_imports(base,device)
        else:
            prepare(base,device)
            sync(base,device)
    elif args.action=="doctor":
        doctor(base)
    elif args.action=="backup":
        backup(base,args.games)
    elif args.action=="restore":
        archives=sorted((base/"Backups").glob("RetroVault-*.zip"))
        if not args.paths and not archives:
            raise ValueError("Choose a RetroVault backup ZIP.")
        restore(base,Path(args.paths[0]) if args.paths else archives[-1])
    elif args.action=="update":
        bridge()
        starter(base)
        print("Verified pinned bridge and starter games.")
    elif args.action=="library":
        print(base)
    else:
        raise ValueError("Unknown command.")


if __name__=="__main__":
    try:
        LOCAL.mkdir(exist_ok=True)
        with (LOCAL/"command.lock").open("a+b") as lock:
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            main()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        print("RetroVault:",exc,file=sys.stderr)
        sys.exit(1)
