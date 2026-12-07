"""Run each bundled cartridge on one authorized Android debug build. Read app-owned data only."""
import argparse
import json
import subprocess
import time
from vault import Device, ROOT, LOCAL, read, write
PKG="org.retrovault.console"

def collect(fresh=False):
    d=Device()
    games=read(ROOT/"library/native-catalog.json")
    folder=LOCAL/"native-results"
    folder.mkdir(parents=True,exist_ok=True)
    for n,g in enumerate(games):
        ident=g["sha256"]
        output=folder/(ident+".json")
        if output.exists() and not fresh and read(output,{}).get("frames",0)>0:continue
        battery=d.shell("dumpsys","battery")
        temp=next(int(s.split(":")[1]) for s in battery.splitlines() if s.strip().startswith("temperature:"))
        if temp>=420:raise RuntimeError("Paused at battery warning threshold.")
        remote="files/audit/"+ident+".json"
        d.shell("run-as",PKG,"rm","-f",remote,"files/art/"+ident+".png",check=False)
        d.shell("am","start","-S","-W","-n",PKG+"/.Shelf","--es","game",ident,"--ez","singleAudit","true")
        result=None
        for _ in range(24):
            time.sleep(.45)
            raw=d.shell("run-as",PKG,"cat",remote,check=False)
            if raw.startswith("{"):
                result=json.loads(raw)
                break
        if result is None:result={"id":ident,"frames":0,"captured":False,"failure":"No report before timeout"}
        if result["captured"]:
            data=subprocess.check_output([d.adb,"-s",d.serial,"exec-out","run-as",PKG,"cat","files/art/"+ident+".png"])
            if not data.startswith(b"\x89PNG"):raise RuntimeError("Invalid framebuffer capture")
            (folder/(ident+".png")).write_bytes(data)
        result["temperatureC"]=temp/10
        write(output,result)
        print(n+1,g["name"].encode("ascii","replace").decode(),result["frames"],result["captured"],flush=True)
    d.shell("am","start","-S","-n",PKG+"/.Shelf")
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--fresh",action="store_true")
    collect(parser.parse_args().fresh)
