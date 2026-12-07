"""Serve a closed set of project files across an authorized ADB reverse tunnel."""
import http.server
import json
import re
import secrets
import tarfile
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from vault import LOCAL, ROOT, Device, download, read, write

PORT=18743
ORIGIN=f"http://127.0.0.1:{PORT}"
SPEC=read(ROOT/"library/dependencies.json")["engine"]


def engine():
    archive=download(SPEC,"jsnes.tgz")
    with tarfile.open(archive) as bundle:
        return bundle.extractfile("package/dist/jsnes.min.js").read()


@contextmanager
def session(base,device,smoke=False):
    finished=threading.Event()
    token_file=LOCAL/"browser-key.json"
    key=read(token_file) or secrets.token_urlsafe(24)
    write(token_file,key)
    prefix="/"+key+"/"
    index=read(base/"game-library.json",{})
    assets={name:((ROOT/"frontend"/name).read_bytes(),mime) for name,mime in {"index.html":"text/html","app.js":"text/javascript","offline.js":"text/javascript","style.css":"text/css","manifest.json":"application/manifest+json"}.items()}
    artwork=read(base/"Metadata/nes-artwork.json",{})
    for ident in index:
        if not re.fullmatch("[a-f0-9]{64}",ident):continue
        capture=base/"Artwork/TitleScreens"/(ident+".png")
        if capture.is_file() and ident in artwork:
            assets["art/"+ident]=(capture.read_bytes(),"image/png")
            index[ident]={**index[ident],"art":"art/"+ident}
    assets[""]=assets["index.html"]
    assets["icon.png"]=((ROOT/"assets/icon.png").read_bytes(),"image/png")
    assets["jsnes.js"]=(engine(),"text/javascript")
    assets["catalog.json"]=(json.dumps(list(index.values())).encode(),"application/json")
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass
        def route(self):
            if self.headers.get("Host")!=f"127.0.0.1:{PORT}" or not self.path.startswith(prefix):
                return None
            return self.path[len(prefix):].split("?",1)[0]
        def reply(self,data,mime):
            self.send_response(200)
            for k,v in {"Content-Type":mime,"Content-Length":str(len(data)),"X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer","Cache-Control":"no-cache"}.items():
                self.send_header(k,v)
            self.end_headers()
            try:
                self.wfile.write(data)
            except ConnectionError:
                pass
        def do_GET(self):
            route=self.route()
            if route in ("preferences/favorites","preferences/recent"):
                versions=sorted((base/"Favorites").glob(route.split("/")[1]+".*.json"))
                return self.reply(versions[-1].read_bytes() if versions else b"[]","application/json")
            if route in assets:
                return self.reply(*assets[route])
            match=re.fullmatch(r"(rom|state)/([a-f0-9]{64})",route or "")
            if match and match[2] in index:
                if match[1]=="rom":
                    return self.reply((base/"Games/NES"/(match[2]+".nes")).read_bytes(),"application/octet-stream")
                versions=sorted((base/"SaveStates").glob(match[2]+".jsnes-3.1.0.*.json"))
                if versions:return self.reply(versions[-1].read_bytes(),"application/json")
            self.send_error(404)
        def do_POST(self):
            route=self.route()
            if self.headers.get("Origin")!=ORIGIN:return self.send_error(403)
            if route=="setup-result" or route in ("preferences/favorites","preferences/recent"):
                try:
                    length=int(self.headers.get("Content-Length","0"))
                    if not 0<length<=100000:return self.send_error(413)
                    obj=json.loads(self.rfile.read(length))
                    if route=="setup-result":
                        if not smoke or obj.get("game") not in index or obj.get("frames")!=120 or not 1<obj.get("colors",0)<=256:return self.send_error(400)
                        write(LOCAL/"setup-test.json",obj)
                        finished.set()
                    else:
                        if not isinstance(obj,list) or not all(isinstance(k,str) and k in index for k in obj):return self.send_error(400)
                        write(base/"Favorites"/(route.split("/")[1]+f".{time.time_ns()}.json"),obj)
                    return self.reply(b"{}","application/json")
                except (ValueError,TypeError,AttributeError):return self.send_error(400)
            ident=(route or "").removeprefix("state/")
            if self.headers.get("Origin")!=ORIGIN or route!="state/"+ident or ident not in index:
                return self.send_error(403)
            try:
                length=int(self.headers.get("Content-Length","0"))
                if not 0<length<=8*1024*1024:return self.send_error(413)
                state=json.loads(self.rfile.read(length))
                if not isinstance(state,dict) or "cpu" not in state:return self.send_error(400)
                write(base/"SaveStates"/f"{ident}.jsnes-3.1.0.{time.time_ns()}.json",state)
                self.reply(b"{}","application/json")
            except (ValueError,OSError):
                self.send_error(400)
    with http.server.ThreadingHTTPServer(("127.0.0.1",PORT),Handler) as server:
        remote=f"tcp:{PORT}"
        device.call("reverse","--no-rebind",remote,remote)
        worker=threading.Thread(target=server.serve_forever,daemon=True)
        worker.start()
        try:
            device.shell("am","start","-a","android.intent.action.VIEW","-d",ORIGIN+prefix+("?test" if smoke else "" ),"-p","com.android.chrome")
            yield finished
        finally:
            server.shutdown()
            device.call("reverse","--remove",remote,check=False)
