"""Build the source-only portable ZIP from the committed tree."""
import hashlib
import io
import subprocess
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"dist"
NAME="RetroVault-v0.3.0-Windows.zip"
BLOCKED={".nes",".so",".apk",".zip",".sav",".srm",".lnk",".exe",".jks",".keystore",".mp4"}
PRIVATE={"local","downloads","runtime","RetroVault-Library","dist",".git"}


def main():
    tree=subprocess.check_output(["git","archive","--format=zip","HEAD"],cwd=ROOT)
    OUT.mkdir(exist_ok=True)
    target=OUT/NAME
    with zipfile.ZipFile(io.BytesIO(tree)) as src, zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as archive:
        checksums=[]
        for info in src.infolist():
            path=Path(info.filename)
            if path.parts[0] in PRIVATE or path.suffix.lower() in BLOCKED:
                raise ValueError("Private content or binary in source tree: "+info.filename)
            if info.is_dir() or path.parts[0]==".github":
                continue
            raw=src.read(info)
            checksums.append(hashlib.sha256(raw).hexdigest()+"  "+info.filename)
            info.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(info,raw)
        manifest=zipfile.ZipInfo("SHA256SUMS.txt",date_time=src.infolist()[0].date_time)
        archive.writestr(manifest,"\n".join(checksums)+"\n")
    with target.open("rb") as binary:
        checksum=hashlib.file_digest(binary,"sha256").hexdigest()
    (OUT/(NAME+".sha256")).write_text(checksum+"  "+NAME+"\n",encoding="ascii")
    print(target,checksum)


if __name__=="__main__":
    main()
