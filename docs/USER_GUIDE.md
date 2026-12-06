# Everyday use

The shelf opens with the selected game's artwork. Click a cartridge to play. Keyboard focus selects its details. Play game starts fresh; Resume game loads a local state compatible with the current engine. Favorites, history, search and genre filters operate on the real library.

Use Z and X for A and B, arrows for movement, Enter for Start and Shift for Select. Controls also offers WASD. F5 saves, F8 resumes, and Escape saves and returns to the shelf. Alt+F4 closes the Windows mirror. Open Touch controls on the phone for an on-screen pad.

ImportGames.bat opens a file picker. Imports support iNES files and ZIPs with one compatible cartridge. Originals remain in place. The library deduplicates by SHA-256. Cartridge info shows the source and license when the game is from the curated catalog. A local import does not imply redistribution rights.

Settings.bat changes Windows display position, library directory, sound output and optional physical screen-off behavior. Changing the library location selects a different collection. Back up before migrating files.

Backup.bat snapshots project data and phone project folders. Use `Backup.bat --games` to include cartridges. Restore.bat uses the newest matching archive, or accepts a ZIP path. Conflicting versions remain under Backups/restored-* for review. A compatible recovered host state can be loaded using Resume in a connected session. Browser storage has finite capacity; check save confirmations.

Uninstall.bat removes the checkout's owned shortcuts. The library, phone project files, saves, cached browser data and portable runtime remain available. Delete them manually only after checking the backup.
