import hashlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import vault
from console import backup, restore


class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        with patch.object(vault,"settings",return_value={"library":self.root/"Vault with spaces"}):
            self.base=vault.library()
        self.data=b"NES\x1a"+bytes([1,0])+bytes(10)+bytes(16384)
        self.rom=self.root/"Démo game.nes"
        self.rom.write_bytes(self.data)

    def test_valid_duplicate(self):
        first=vault.import_game(self.base,self.rom)
        second=vault.import_game(self.base,self.rom)
        self.assertEqual(first,second)
        self.assertEqual(first["name"],"Démo game")
        self.assertEqual(len(vault.read(self.base/"game-library.json")),1)
        self.assertEqual(self.rom.read_bytes(),self.data)

    def test_header_and_bounds(self):
        for bad in [b"",self.data[:-1],self.data+b"x",bytes(len(self.data))]:
            self.assertFalse(vault.valid_nes(bad))

    def test_archives(self):
        for filename,ok in [("folder/Custom Title.nes",True),("../a.nes",False),("/abs.nes",False),("C:/a.nes",False)]:
            path=self.root/"Games.zip"
            with zipfile.ZipFile(path,"w") as z:z.writestr(filename,self.data)
            if ok:self.assertEqual(vault.import_game(self.base,path)["name"],"Custom Title")
            else:
                with self.assertRaises(ValueError):vault.import_game(self.base,path)

    def test_archive_expansion(self):
        path=self.root/"Large.zip"
        with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:z.writestr("large.nes",bytes(vault.LIMIT+1))
        with self.assertRaises(ValueError):vault.import_game(self.base,path)

    def test_backup_conflict(self):
        state=self.base/"SaveStates/test.json"
        state.write_text("version one")
        archive=backup(self.base,phone=False)
        state.write_text("version two")
        restored=restore(self.base,archive)
        self.assertEqual(state.read_text(),"version two")
        self.assertEqual((restored/"host/SaveStates/test.json").read_text(),"version one")

    def test_restore_rejects_traversal(self):
        bad=self.root/"bad.zip"
        with zipfile.ZipFile(bad,"w") as z:z.writestr("host/Saves/../../outside.txt","x")
        with self.assertRaises(ValueError):restore(self.base,bad)

    def test_download_integrity_and_cache(self):
        item={"url":"https://example.invalid/test","sha256":hashlib.sha256(self.data).hexdigest()}
        with patch.object(vault,"CACHE",self.root),patch("urllib.request.urlopen",return_value=io.BytesIO(b"short")):
            with self.assertRaises(ValueError):vault.download(item,"once")
        with patch.object(vault,"CACHE",self.root),patch("urllib.request.urlopen",return_value=io.BytesIO(self.data)) as fetch:
            self.assertEqual(vault.download(item,"once"),vault.download(item,"once"))
            fetch.assert_called_once()

    def test_device_gate(self):
        prefix="List of devices attached\n"
        self.assertEqual(vault.select_device(prefix+"test device product:fake"),"test")
        for rows in ["","test unauthorized","test offline","a device\nb device"]:
            with self.assertRaises(ValueError):vault.select_device(prefix+rows)

    def test_thousand_entry_index(self):
        records={f"{n:064x}":{"name":f"Test cartridge {n:04d}"} for n in range(1000)}
        dest=self.root/"index.json"
        vault.write(dest,records)
        self.assertEqual(vault.read(dest),records)

    def test_multiconsole_imports_and_native_catalog(self):
        gb=b"\x00"*0x104+bytes.fromhex("ceed6666")+b"\x00"*0x100
        gb_path=self.root/"demo.gb"
        gb_path.write_bytes(gb)
        rec=vault.import_game(self.base,gb_path)
        self.assertEqual(rec["platform"],"GameBoy")
        self.assertEqual(rec["core"],"mgba")

        sfc_path=self.root/"demo.sfc"
        sfc_path.write_bytes(b"\x00"*32768)
        rec_snes=vault.import_game(self.base,sfc_path)
        self.assertEqual(rec_snes["platform"],"SNES")
        self.assertEqual(rec_snes["core"],"snes9x2010")

        cat=vault.read(vault.ROOT/"library/native-catalog.json",[])
        self.assertGreaterEqual(len(cat),250)
        shas=[g["sha256"] for g in cat]
        self.assertEqual(len(shas),len(set(shas)))
        for g in cat:
            self.assertIsInstance(g.get("developer"),str)
            self.assertTrue(g.get("license"))
            self.assertTrue(g.get("licenseEvidence"))
            self.assertIsInstance(g.get("collections"),list)

    def test_franchise_auto_match_and_ps1_import(self):
        nes_hdr = b"NES\x1a" + bytes([2, 1]) + b"\x00" * 10
        nes_rom = nes_hdr + b"\x00" * (2 * 16384 + 8192)
        mario = self.root / "Super Mario Bros (USA) [!].nes"
        mario.write_bytes(nes_rom)
        rec = vault.import_game(self.base, mario)
        self.assertEqual(rec["name"], "Super Mario Bros.")
        self.assertEqual(rec.get("franchise"), "Mario Universe")
        self.assertIn("Mario Universe", rec.get("collections", []))
        self.assertTrue(rec.get("legalImportMatched"))

        contra_rom = nes_hdr + b"\x01" * (2 * 16384 + 8192)
        contra = self.root / "Contra (U).nes"
        contra.write_bytes(contra_rom)
        rec_c = vault.import_game(self.base, contra)
        self.assertEqual(rec_c["name"], "Contra")
        self.assertEqual(rec_c.get("franchise"), "Contra Collection")

        cue = self.root / "Homebrew Disc.cue"
        cue.write_bytes(b'FILE "Homebrew Disc.bin" BINARY\n  TRACK 01 MODE2/2352\n')
        rec_ps1 = vault.import_game(self.base, cue)
        self.assertEqual(rec_ps1["platform"], "PlayStation1")
        self.assertEqual(rec_ps1["core"], "pcsx_rearmed")

        fr = vault.read(vault.ROOT / "library/franchise-catalog.json", [])
        self.assertGreaterEqual(len(fr), 150)


if __name__=="__main__":unittest.main()
