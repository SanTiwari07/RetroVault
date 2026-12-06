# Verification record

The first device session used the original list interface. All subsequent shelf work used Windows browser QA. The new interface still requires the owner's requested later mobile review.

| Result | Check | Evidence |
| --- | --- | --- |
| PASS | Real Android NES emulation | Android Chrome rendered Nova the Squirrel and Super Tilt Bro. The page reported a live emulator and canvas |
| PASS | USB mirroring and fullscreen | scrcpy Direct3D11 renderer, 1280×576 stream. Browser entered landscape fullscreen |
| PASS | Input from Windows | scrcpy UHID forwarded Start, both action buttons and simultaneous Right + A. Emulator controller bits for both keys were active at the same time |
| PASS | Mouse game selection | Pointer-down from the mirrored mouse reached the cartridge title; Nova subsequently became active |
| PASS | Save and restore | Emulated state advanced after a frame and CPU state matched the saved snapshot after restoration. Versioned copies appeared in the Windows SaveStates folder |
| PASS | Switching and offline cache | Returned to shelf, launched the second cartridge, removed the project USB reverse tunnel, reloaded the controlled page and launched a cached game |
| PASS | Windows tooling | Batch setup and doctor ran, six shortcuts resolved, backup with games and restore completed |
| PASS | Desktop redesign | Shelf, source/license dialog, star filter, history infrastructure, compact list, search, launch, save, resume, exit, control preset, 872×392 and 390×844 overflow checks |
| PASS | Unit suite | Mocked ADB device selection, 1,000 generated metadata entries, invalid ROMs, Unicode and spaces, duplicate imports, ZIP expansion and traversal, checksum failures, backup conflicts |
| FAIL | Native RetroArch install | MIUI returned INSTALL_FAILED_VERIFICATION_FAILURE twice and also rejected the manual install. On-device APK hash matched the host copy |
| FAIL | PC audio forwarding | Default AudioRecord capture failed. Playback capture was disabled by Android. Phone Web Audio context reached running |
| NOT TESTED | Audible speaker output, gamepad, party, dock, wireless, sustained load, USB interruption, remapped external monitor | Require dedicated hardware or user observation |
| NOT TESTED | Revised Setup rendering check and redesigned UI on phone | Deferred at the owner's request |
| NOT SUPPORTED | Other console families | Current engine is NES-only |

Two Nova samples were approximately 55.2 and 59.9 emulated frames/s. scrcpy also reported intervals near 60 mirrored frames/s during moving scenes. These measure different stages. Battery readings during the trial ranged from 32.1 to 35.3 °C and Android reported thermal status 0 at the recorded checks. One Windows mirror working-set observation was about 87 MiB. These short observations do not establish sustained performance or input latency.

Run `python -m unittest discover -s tests -v` on Windows. The optional desktop browser review uses Python Playwright and installed Microsoft Edge. Run `python tests/browser_review.py` from the project root. It uses a temporary library and simulated USB transport. No phone is contacted. Add `--capture` to regenerate the redesigned shelf screenshot.
