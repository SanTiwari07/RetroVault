"""Rebuild the pinned GPL host with the Android audio-route fix (NDK r27c, CMake and Ninja)."""
import argparse
import shutil
import subprocess
import zipfile
from pathlib import Path
from vault import ROOT, LOCAL, download

REV="0ebd299624bfd51a0a1336dd0a2c56fe7ddbc0e3"
AAR={"url":"https://jitpack.io/com/github/swordfish90/libretrodroid/0.13.2/libretrodroid-0.13.2.aar","sha256":"c470cf559868a55e6ff79f081dda94040048c2bad44ea911135a2711c991def1"}
def run(*args, cwd=ROOT):
    subprocess.run(list(map(str,args)),check=True,cwd=cwd)

def build(ndk):
    src=LOCAL/"libretrodroid"
    if not src.exists():
        run("git","clone","--depth","1","--branch","0.13.2","https://github.com/Swordfish90/LibretroDroid.git",src)
    if subprocess.check_output(["git","-C",src,"rev-parse","HEAD"],text=True).strip()!=REV:
        raise ValueError("Unexpected LibretroDroid checkout.")
    run("git","submodule","update","--init","--depth","1",cwd=src)
    patch=ROOT/"android/patches/libretrodroid-audio.patch"
    if subprocess.run(["git","apply","--reverse","--check",patch],cwd=src,capture_output=True).returncode:
        run("git","apply",patch,cwd=src)
    libs={}
    for abi in ("arm64-v8a","armeabi-v7a"):
        work=LOCAL/("native-"+abi)
        run("cmake","-G","Ninja","-S",src/"libretrodroid/src/main/cpp","-B",work,
            "-DCMAKE_POLICY_VERSION_MINIMUM=3.5","-DCMAKE_TOOLCHAIN_FILE="+str(ndk/"build/cmake/android.toolchain.cmake"),"-DANDROID_ABI="+abi,
            "-DANDROID_PLATFORM=android-23","-DANDROID_STL=c++_static","-DCMAKE_BUILD_TYPE=Release")
        run("cmake","--build",work,"--parallel","6")
        libs["jni/"+abi+"/liblibretrodroid.so"]=work/"liblibretrodroid.so"
    dest=ROOT/"android/build/vault/libretrodroid.aar"
    dest.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(download(AAR,"libretrodroid-0.13.2.aar")) as old, zipfile.ZipFile(dest,"w",zipfile.ZIP_DEFLATED) as new:
        for name in old.namelist():
            if name.startswith("jni/"):
                if name in libs:new.write(libs[name],name)
            else:new.writestr(name,old.read(name))
    print(dest)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("ndk",type=Path);build(p.parse_args().ndk.resolve())
