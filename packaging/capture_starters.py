"""Generate private, checksum-associated artwork for the original JSNES console."""
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from vault import ROOT,LOCAL,library,digest,read,write
from phone_web import engine

def main():
    base=library()
    js=LOCAL/"capture-engine.cjs"
    js.write_bytes(engine())
    metadata={}
    for game in read(ROOT/"library/catalog.json"):
        ident=game["sha256"]
        rom=base/"Games/NES"/(ident+".nes")
        raw=LOCAL/(ident+".ppm")
        dest=base/"Artwork/TitleScreens"/(ident+".png")
        dest.parent.mkdir(parents=True,exist_ok=True)
        frame=240
        subprocess.run(["node",ROOT/"packaging/capture_nes.cjs",js,rom,str(frame),ident,raw],check=True)
        with Image.open(raw) as im:im.save(dest)
        metadata[ident]={"method":"JSNES framebuffer","frame":frame,"artSHA256":digest(dest),"path":dest.relative_to(base).as_posix(),"source":game["source"]}
    write(base/"Metadata/nes-artwork.json",metadata)
if __name__=="__main__":main()
