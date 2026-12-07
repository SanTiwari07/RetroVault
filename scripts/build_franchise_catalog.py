"""Generate library/franchise-catalog.json covering Mario Universe, Contra Collection, and Childhood 999-in-1 reference entries."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE_BY_PLATFORM = {
    "NES": "fceumm",
    "SNES": "snes9x2010",
    "SegaGenesis": "picodrive",
    "SegaMasterSystem": "picodrive",
    "Atari2600": "stella2014",
    "GameBoy": "mgba",
    "GameBoyColor": "mgba",
    "GameBoyAdvance": "mgba",
    "PlayStation1": "pcsx_rearmed",
    "Nintendo64": "unsupported",
    "NintendoDS": "unsupported",
    "Arcade": "unsupported",
    "GameCube": "unsupported",
    "Wii": "unsupported",
    "Nintendo3DS": "unsupported",
    "PS2": "unsupported",
}


def entry(title, franchise, platform, genre, players=1, aliases=None, collections=None, acq="", desc=""):
    core = CORE_BY_PLATFORM[platform]
    supported = core != "unsupported"
    slug = "".join(ch for ch in f"{platform}-{title}".lower() if ch.isalnum())
    cols = list(collections or [])
    if franchise not in cols:
        cols.insert(0, franchise)
    if "Childhood Classics" not in cols:
        cols.append("Childhood Classics")
    if players >= 2 and "Multiplayer Essentials" not in cols:
        cols.append("Multiplayer Essentials")
    return {
        "id": slug,
        "name": title,
        "franchise": franchise,
        "platform": platform,
        "core": core,
        "supported": supported,
        "status": "awaiting_legal_import" if supported else "unsupported_platform",
        "genre": genre,
        "players": players,
        "collections": cols,
        "aliases": aliases or [title.lower()],
        "acquisition": acq or "Official commercial re-release or user-backed-up original cartridge/disc.",
        "description": desc or f"{title} ({platform}) reference entry for legal user import and auto-organization.",
    }


def build():
    items = [
        # --- MARIO UNIVERSE: NES / Famicom (14) ---
        entry("Super Mario Bros.", "Mario Universe", "NES", "Platformer", 2, ["super mario bros", "smb1", "mario bros (smb)"], ["Platforming Adventures"], "Nintendo Switch Online NES / Game & Watch: Super Mario Bros."),
        entry("Super Mario Bros. 2", "Mario Universe", "NES", "Platformer", 1, ["super mario bros 2", "smb2", "mario madness"], ["Platforming Adventures"], "Nintendo Switch Online NES / Virtual Console"),
        entry("Super Mario Bros. 3", "Mario Universe", "NES", "Platformer", 2, ["super mario bros 3", "smb3"], ["Platforming Adventures"], "Nintendo Switch Online NES / Virtual Console"),
        entry("Super Mario Bros.: The Lost Levels", "Mario Universe", "NES", "Platformer", 2, ["lost levels", "super mario bros 2 japan"], ["Platforming Adventures"], "Nintendo Switch Online NES/SNES / Game & Watch"),
        entry("Mario Bros.", "Mario Universe", "NES", "Arcade", 2, ["mario bros", "mario arcade"], ["Arcade Essentials"], "Nintendo Switch Online NES / Arcade Archives"),
        entry("Dr. Mario", "Mario Universe", "NES", "Puzzle", 2, ["dr mario", "drmario"], ["Puzzle Classics"], "Nintendo Switch Online NES"),
        entry("Wrecking Crew", "Mario Universe", "NES", "Puzzle", 2, ["wrecking crew"], ["Puzzle Classics", "Arcade Essentials"], "Nintendo Switch Online NES"),
        entry("Mario's Time Machine", "Mario Universe", "NES", "Educational", 1, ["marios time machine", "mario time machine"], ["Hidden Gems"], "Original NES cartridge backup"),
        entry("Mario Is Missing!", "Mario Universe", "NES", "Educational", 1, ["mario is missing"], ["Hidden Gems"], "Original NES cartridge backup"),
        entry("Yoshi", "Mario Universe", "NES", "Puzzle", 2, ["yoshi nes", "mario and yoshi"], ["Puzzle Classics"], "Nintendo Switch Online NES"),
        entry("Yoshi's Cookie", "Mario Universe", "NES", "Puzzle", 2, ["yoshis cookie", "yoshi cookie"], ["Puzzle Classics"], "Original NES/SNES cartridge backup"),
        entry("Donkey Kong", "Mario Universe", "NES", "Arcade", 2, ["donkey kong", "dk nes"], ["Arcade Essentials"], "Arcade Archives / Nintendo Switch Online"),
        entry("Donkey Kong Jr.", "Mario Universe", "NES", "Arcade", 2, ["donkey kong jr", "dk jr"], ["Arcade Essentials"], "Arcade Archives / Nintendo Switch Online"),
        entry("Donkey Kong Classics", "Mario Universe", "NES", "Arcade", 2, ["donkey kong classics"], ["Arcade Essentials"], "Original NES cartridge backup"),

        # --- MARIO UNIVERSE: SNES (9) ---
        entry("Super Mario World", "Mario Universe", "SNES", "Platformer", 2, ["super mario world", "smw"], ["Platforming Adventures"], "Nintendo Switch Online SNES / SNES Classic Edition"),
        entry("Super Mario World 2: Yoshi's Island", "Mario Universe", "SNES", "Platformer", 1, ["yoshis island", "super mario world 2"], ["Platforming Adventures"], "Nintendo Switch Online SNES / SNES Classic Edition"),
        entry("Super Mario All-Stars", "Mario Universe", "SNES", "Platformer", 2, ["super mario all-stars", "all stars"], ["Platforming Adventures"], "Nintendo Switch Online SNES"),
        entry("Super Mario Kart", "Mario Universe", "SNES", "Racing", 2, ["super mario kart", "smk"], ["Racing Legends"], "Nintendo Switch Online SNES / SNES Classic Edition"),
        entry("Super Mario RPG: Legend of the Seven Stars", "Mario Universe", "SNES", "RPG", 1, ["super mario rpg", "smrpg"], ["Hidden Gems"], "SNES Classic Edition / Nintendo Switch remake"),
        entry("Mario Paint", "Mario Universe", "SNES", "Creative", 1, ["mario paint"], ["Hidden Gems"], "Original SNES cartridge backup"),
        entry("Mario's Super Picross", "Mario Universe", "SNES", "Puzzle", 1, ["mario super picross", "super picross"], ["Puzzle Classics"], "Nintendo Switch Online SNES"),
        entry("Mario & Wario", "Mario Universe", "SNES", "Puzzle", 1, ["mario and wario", "mario & wario"], ["Puzzle Classics", "Hidden Gems"], "Nintendo Switch Online Super Famicom / Original cart"),
        entry("Super Mario All-Stars + Super Mario World", "Mario Universe", "SNES", "Platformer", 2, ["all-stars + super mario world"], ["Platforming Adventures"], "Original SNES cartridge backup"),

        # --- MARIO UNIVERSE: Game Boy / GBC (11) ---
        entry("Super Mario Land", "Mario Universe", "GameBoy", "Platformer", 1, ["super mario land", "sml1"], ["Platforming Adventures"], "Nintendo Switch Online Game Boy"),
        entry("Super Mario Land 2: 6 Golden Coins", "Mario Universe", "GameBoy", "Platformer", 1, ["super mario land 2", "6 golden coins"], ["Platforming Adventures"], "Nintendo Switch Online Game Boy"),
        entry("Wario Land: Super Mario Land 3", "Mario Universe", "GameBoy", "Platformer", 1, ["wario land", "super mario land 3"], ["Platforming Adventures"], "Original Game Boy cartridge backup"),
        entry("Super Mario Bros. Deluxe", "Mario Universe", "GameBoyColor", "Platformer", 2, ["super mario bros deluxe", "smb deluxe"], ["Platforming Adventures"], "3DS Virtual Console / Original GBC cartridge backup"),
        entry("Dr. Mario (GB)", "Mario Universe", "GameBoy", "Puzzle", 2, ["dr mario gb"], ["Puzzle Classics"], "Nintendo Switch Online Game Boy"),
        entry("Mario's Picross", "Mario Universe", "GameBoy", "Puzzle", 1, ["marios picross", "mario picross"], ["Puzzle Classics"], "Nintendo Switch Online Game Boy"),
        entry("Mario Tennis (GBC)", "Mario Universe", "GameBoyColor", "Sports", 2, ["mario tennis gbc"], ["Arcade Essentials"], "Nintendo Switch Online GBC"),
        entry("Mario Golf (GBC)", "Mario Universe", "GameBoyColor", "Sports", 2, ["mario golf gbc"], ["Arcade Essentials"], "Nintendo Switch Online GBC"),
        entry("Wario Land II", "Mario Universe", "GameBoyColor", "Platformer", 1, ["wario land ii", "wario land 2"], ["Platforming Adventures"], "Original GBC cartridge backup"),
        entry("Wario Land 3", "Mario Universe", "GameBoyColor", "Platformer", 1, ["wario land 3"], ["Platforming Adventures"], "Nintendo Switch Online GBC"),
        entry("Donkey Kong (1994)", "Mario Universe", "GameBoy", "Puzzle", 1, ["donkey kong 94", "donkey kong gb"], ["Puzzle Classics", "Platforming Adventures"], "Nintendo Switch Online Game Boy"),

        # --- MARIO UNIVERSE: GBA (12) ---
        entry("Super Mario Advance", "Mario Universe", "GameBoyAdvance", "Platformer", 1, ["super mario advance"], ["Platforming Adventures"], "Nintendo Switch Online GBA"),
        entry("Super Mario Advance 2: Super Mario World", "Mario Universe", "GameBoyAdvance", "Platformer", 1, ["super mario advance 2"], ["Platforming Adventures"], "Wii U Virtual Console / GBA cartridge backup"),
        entry("Super Mario Advance 3: Yoshi's Island", "Mario Universe", "GameBoyAdvance", "Platformer", 1, ["super mario advance 3"], ["Platforming Adventures"], "Nintendo Switch Online GBA"),
        entry("Super Mario Advance 4: Super Mario Bros. 3", "Mario Universe", "GameBoyAdvance", "Platformer", 1, ["super mario advance 4"], ["Platforming Adventures"], "Nintendo Switch Online GBA"),
        entry("Mario Kart: Super Circuit", "Mario Universe", "GameBoyAdvance", "Racing", 4, ["mario kart super circuit", "super circuit"], ["Racing Legends"], "Nintendo Switch Online GBA"),
        entry("Mario & Luigi: Superstar Saga", "Mario Universe", "GameBoyAdvance", "RPG", 1, ["superstar saga", "mario luigi"], ["Hidden Gems"], "Nintendo Switch Online GBA"),
        entry("Mario vs. Donkey Kong", "Mario Universe", "GameBoyAdvance", "Puzzle", 1, ["mario vs donkey kong"], ["Puzzle Classics"], "Wii U VC / GBA cartridge backup"),
        entry("Mario Golf: Advance Tour", "Mario Universe", "GameBoyAdvance", "Sports", 4, ["mario golf advance tour"], ["Arcade Essentials"], "Nintendo Switch Online GBA"),
        entry("Mario Tennis: Power Tour", "Mario Universe", "GameBoyAdvance", "Sports", 4, ["mario tennis power tour"], ["Arcade Essentials"], "Nintendo Switch Online GBA"),
        entry("Mario Party Advance", "Mario Universe", "GameBoyAdvance", "Party", 1, ["mario party advance"], ["Arcade Essentials"], "Original GBA cartridge backup"),
        entry("Wario Land 4", "Mario Universe", "GameBoyAdvance", "Platformer", 1, ["wario land 4"], ["Platforming Adventures"], "Wii U VC / GBA cartridge backup"),
        entry("WarioWare, Inc.: Mega Microgames!", "Mario Universe", "GameBoyAdvance", "Arcade", 1, ["warioware", "mega microgames"], ["Arcade Essentials"], "Nintendo Switch Online GBA"),

        # --- MARIO UNIVERSE: Evaluated / Unsupported Platforms (N64, NDS, GC, Wii, 3DS) ---
        *[entry(t, "Mario Universe", "Nintendo64", "3D/Party", 4, [], [], "Evaluated N64 hardware core currently unsupported on M2101K6I; listed for compatibility tracking.")
          for t in ["Super Mario 64", "Mario Kart 64", "Mario Party", "Mario Party 2", "Mario Party 3", "Mario Tennis (N64)", "Mario Golf (N64)", "Paper Mario", "Dr. Mario 64", "Super Smash Bros."]],
        *[entry(t, "Mario Universe", "NintendoDS", "Platformer/RPG", 4, [], [], "NDS core requires user ARM7/ARM9/firmware BIOS & dual-screen layout; excluded from default bundle.")
          for t in ["New Super Mario Bros.", "Super Mario 64 DS", "Mario Kart DS", "Mario Party DS", "Mario & Luigi: Partners in Time", "Mario & Luigi: Bowser's Inside Story", "Super Princess Peach", "Yoshi's Island DS", "Mario vs. Donkey Kong 2: March of the Minis"]],
        entry("Super Mario Sunshine", "Mario Universe", "GameCube", "Platformer", 1, [], [], "GameCube emulation outside light ARMv8 2D/PS1 tier on Snapdragon 732G."),
        entry("Mario Kart: Double Dash!!", "Mario Universe", "GameCube", "Racing", 4, [], [], "GameCube emulation outside current LibretroDroid scope."),
        entry("Super Mario Galaxy", "Mario Universe", "Wii", "Platformer", 2, [], [], "Wii emulation unsupported on current device target."),
        entry("New Super Mario Bros. Wii", "Mario Universe", "Wii", "Platformer", 4, [], [], "Wii emulation unsupported on current device target."),
        entry("Super Mario 3D Land", "Mario Universe", "Nintendo3DS", "Platformer", 1, [], [], "3DS emulation unsupported on current device target."),

        # --- CONTRA COLLECTION ---
        entry("Contra", "Contra Collection", "NES", "Run and Gun", 2, ["contra", "gryzor", "probotector nes"], ["Run and Gun"], "Contra Anniversary Collection / Original NES cart"),
        entry("Super C", "Contra Collection", "NES", "Run and Gun", 2, ["super c", "super contra nes", "probotector ii"], ["Run and Gun"], "Contra Anniversary Collection / Original NES cart"),
        entry("Super Contra (Arcade)", "Contra Collection", "Arcade", "Run and Gun", 2, ["super contra arcade"], ["Run and Gun"], "Contra Anniversary Collection (FBNeo excluded from lightweight APK)"),
        entry("Contra Force", "Contra Collection", "NES", "Run and Gun", 2, ["contra force"], ["Run and Gun"], "Original NES cartridge backup"),
        entry("Contra III: The Alien Wars", "Contra Collection", "SNES", "Run and Gun", 2, ["contra iii", "contra 3", "super probotector"], ["Run and Gun"], "Contra Anniversary Collection / SNES Classic"),
        entry("Contra: Hard Corps", "Contra Collection", "SegaGenesis", "Run and Gun", 2, ["contra hard corps", "hard corps", "probotector md"], ["Run and Gun"], "Contra Anniversary Collection / Genesis Mini"),
        entry("Operation C", "Contra Collection", "GameBoy", "Run and Gun", 1, ["operation c", "probotector gb"], ["Run and Gun"], "Contra Anniversary Collection / GB cart"),
        entry("Contra Advance: The Alien Wars EX", "Contra Collection", "GameBoyAdvance", "Run and Gun", 2, ["contra advance", "alien wars ex"], ["Run and Gun"], "Original GBA cartridge backup"),
        entry("Contra: Legacy of War", "Contra Collection", "PlayStation1", "Run and Gun", 2, ["contra legacy of war"], ["Run and Gun"], "Original PS1 disc backup (pcsx_rearmed)"),
        entry("C: The Contra Adventure", "Contra Collection", "PlayStation1", "Run and Gun", 1, ["c the contra adventure"], ["Run and Gun"], "Original PS1 disc backup (pcsx_rearmed)"),
        entry("Contra 4", "Contra Collection", "NintendoDS", "Run and Gun", 2, ["contra 4"], ["Run and Gun"], "NDS dual-screen BIOS gated"),
        entry("Contra: Shattered Soldier", "Contra Collection", "PS2", "Run and Gun", 2, ["contra shattered soldier"], ["Run and Gun"], "PS2 unsupported on target hardware tier"),
        entry("Neo Contra", "Contra Collection", "PS2", "Run and Gun", 2, ["neo contra"], ["Run and Gun"], "PS2 unsupported on target hardware tier"),

        # --- ORIGINAL 999-IN-1 CHILDHOOD COLLECTION ---
        entry("Battle City", "Childhood 999-in-1", "NES", "Tank Action", 2, ["battle city", "battlecity"], ["Tank Battles", "Arcade Essentials"], "Namco Museum / Famicom original cart"),
        entry("Tank 1990", "Childhood 999-in-1", "NES", "Tank Action", 2, ["tank 1990", "tank1990", "battle city 1990"], ["Tank Battles"], "Famicom multicart / original backup"),
        entry("Circus Charlie", "Childhood 999-in-1", "NES", "Arcade", 2, ["circus charlie", "circus"], ["Arcade Essentials"], "Arcade Archives / Konami Famicom cart"),
        entry("Road Fighter", "Childhood 999-in-1", "NES", "Racing", 2, ["road fighter", "roadfighter"], ["Racing Legends", "Arcade Essentials"], "Konami Classics / Famicom cart"),
        entry("Adventure Island", "Childhood 999-in-1", "NES", "Platformer", 1, ["adventure island", "takahashi meijin"], ["Platforming Adventures"], "Hudson Selection / NES cart"),
        entry("Adventure Island II", "Childhood 999-in-1", "NES", "Platformer", 1, ["adventure island ii", "adventure island 2"], ["Platforming Adventures"], "Original NES cart"),
        entry("Adventure Island III", "Childhood 999-in-1", "NES", "Platformer", 1, ["adventure island iii", "adventure island 3"], ["Platforming Adventures"], "Original NES cart"),
        entry("Adventure Island IV", "Childhood 999-in-1", "NES", "Platformer", 1, ["adventure island iv", "adventure island 4"], ["Platforming Adventures", "Hidden Gems"], "Original Famicom cart"),
        entry("Bomberman", "Childhood 999-in-1", "NES", "Arcade", 1, ["bomberman", "eric and the floaters"], ["Puzzle Classics", "Arcade Essentials"], "Original NES cart"),
        entry("Bomberman II", "Childhood 999-in-1", "NES", "Multiplayer", 3, ["bomberman ii", "bomberman 2", "dynablaster"], ["Puzzle Classics", "Arcade Essentials"], "Original NES cart"),
        entry("Duck Hunt", "Childhood 999-in-1", "NES", "Shooter", 1, ["duck hunt"], ["Arcade Essentials"], "Wii U VC / Original NES cart (Zapper/pointer)"),
        entry("Wild Gunman", "Childhood 999-in-1", "NES", "Shooter", 1, ["wild gunman"], ["Arcade Essentials"], "Wii U VC / Original NES cart"),
        entry("Hogan's Alley", "Childhood 999-in-1", "NES", "Shooter", 1, ["hogans alley", "hogan alley"], ["Arcade Essentials"], "Wii U VC / Original NES cart"),
        entry("Excitebike", "Childhood 999-in-1", "NES", "Racing", 1, ["excitebike"], ["Racing Legends"], "Nintendo Switch Online NES"),
        entry("Ice Climber", "Childhood 999-in-1", "NES", "Arcade", 2, ["ice climber"], ["Arcade Essentials", "Platforming Adventures"], "Nintendo Switch Online NES"),
        entry("Balloon Fight", "Childhood 999-in-1", "NES", "Arcade", 2, ["balloon fight"], ["Arcade Essentials"], "Nintendo Switch Online NES"),
        entry("Popeye", "Childhood 999-in-1", "NES", "Arcade", 2, ["popeye"], ["Arcade Essentials"], "Original NES cart"),
        entry("Pac-Man", "Childhood 999-in-1", "NES", "Arcade", 2, ["pac-man", "pacman"], ["Arcade Essentials"], "Namco Museum Archives Vol. 1"),
        entry("Ms. Pac-Man", "Childhood 999-in-1", "NES", "Arcade", 2, ["ms pac-man", "ms pacman"], ["Arcade Essentials"], "Arcade Game Series / Original cart"),
        entry("Galaga", "Childhood 999-in-1", "NES", "Shooter", 2, ["galaga"], ["Arcade Essentials"], "Namco Museum Archives Vol. 1"),
        entry("Galaxian", "Childhood 999-in-1", "NES", "Shooter", 2, ["galaxian"], ["Arcade Essentials"], "Namco Museum / Famicom cart"),
        entry("Dig Dug", "Childhood 999-in-1", "NES", "Arcade", 2, ["dig dug", "digdug"], ["Arcade Essentials"], "Namco Museum Archives"),
        entry("Lode Runner", "Childhood 999-in-1", "NES", "Puzzle", 1, ["lode runner"], ["Puzzle Classics"], "Original NES cart"),
        entry("Spartan X / Kung Fu", "Childhood 999-in-1", "NES", "Fighting", 2, ["kung fu", "spartan x"], ["Arcade Essentials"], "Original NES/Famicom cart"),
        entry("Karateka", "Childhood 999-in-1", "NES", "Fighting", 1, ["karateka"], ["Hidden Gems"], "Original Famicom cart"),
        entry("Ninja Gaiden", "Childhood 999-in-1", "NES", "Platformer", 1, ["ninja gaiden", "shadow warriors"], ["Platforming Adventures"], "Nintendo Switch Online NES"),
        entry("Ninja Gaiden II: The Dark Sword of Chaos", "Childhood 999-in-1", "NES", "Platformer", 1, ["ninja gaiden ii", "ninja gaiden 2"], ["Platforming Adventures"], "Original NES cart"),
        entry("Ninja Gaiden III: The Ancient Ship of Doom", "Childhood 999-in-1", "NES", "Platformer", 1, ["ninja gaiden iii", "ninja gaiden 3"], ["Platforming Adventures"], "Original NES cart"),
        entry("Double Dragon", "Childhood 999-in-1", "NES", "Beat Em Up", 2, ["double dragon"], ["Arcade Essentials"], "Nintendo Switch Online / Double Dragon Collection"),
        entry("Double Dragon II: The Revenge", "Childhood 999-in-1", "NES", "Beat Em Up", 2, ["double dragon ii", "double dragon 2"], ["Arcade Essentials"], "Nintendo Switch Online / Original NES cart"),
        entry("Double Dragon III: The Sacred Stones", "Childhood 999-in-1", "NES", "Beat Em Up", 2, ["double dragon iii", "double dragon 3"], ["Arcade Essentials"], "Original NES cart"),
        entry("Teenage Mutant Ninja Turtles", "Childhood 999-in-1", "NES", "Action", 1, ["teenage mutant ninja turtles", "tmnt nes"], ["Platforming Adventures"], "TMNT: The Cowabunga Collection"),
        entry("TMNT II: The Arcade Game", "Childhood 999-in-1", "NES", "Beat Em Up", 2, ["tmnt ii", "tmnt 2", "arcade game"], ["Arcade Essentials"], "TMNT: The Cowabunga Collection"),
        entry("Chip 'n Dale Rescue Rangers", "Childhood 999-in-1", "NES", "Platformer", 2, ["chip n dale", "rescue rangers"], ["Platforming Adventures"], "The Disney Afternoon Collection"),
        entry("Chip 'n Dale Rescue Rangers 2", "Childhood 999-in-1", "NES", "Platformer", 2, ["chip n dale 2", "rescue rangers 2"], ["Platforming Adventures"], "The Disney Afternoon Collection"),
        entry("Snow Bros.", "Childhood 999-in-1", "NES", "Arcade", 2, ["snow bros", "snow brothers"], ["Arcade Essentials"], "Toaplan Arcade / Original NES cart"),
        entry("Tetris (NES)", "Childhood 999-in-1", "NES", "Puzzle", 1, ["tetris nes"], ["Puzzle Classics"], "Nintendo Switch Online / Tetris Forever"),
        entry("Gradius", "Childhood 999-in-1", "NES", "Shooter", 2, ["gradius", "nemesis nes"], ["Run and Gun", "Arcade Essentials"], "Nintendo Switch Online NES"),
        entry("Life Force", "Childhood 999-in-1", "NES", "Shooter", 2, ["life force", "salamander"], ["Run and Gun"], "Konami Classics / Original NES cart"),
        entry("Mega Man", "Childhood 999-in-1", "NES", "Platformer", 1, ["mega man", "rockman"], ["Platforming Adventures", "Run and Gun"], "Mega Man Legacy Collection"),
        entry("Mega Man 2", "Childhood 999-in-1", "NES", "Platformer", 1, ["mega man 2", "rockman 2"], ["Platforming Adventures", "Run and Gun"], "Mega Man Legacy Collection"),
        entry("Castlevania", "Childhood 999-in-1", "NES", "Platformer", 1, ["castlevania"], ["Platforming Adventures"], "Castlevania Anniversary Collection"),
        entry("Castlevania III: Dracula's Curse", "Childhood 999-in-1", "NES", "Platformer", 1, ["castlevania iii", "castlevania 3"], ["Platforming Adventures"], "Castlevania Anniversary Collection"),
        entry("Metroid", "Childhood 999-in-1", "NES", "Adventure", 1, ["metroid"], ["Platforming Adventures"], "Nintendo Switch Online NES"),
        entry("The Legend of Zelda", "Childhood 999-in-1", "NES", "Adventure", 1, ["legend of zelda", "zelda 1"], ["Hidden Gems"], "Nintendo Switch Online NES"),
        entry("Sonic the Hedgehog", "Childhood 999-in-1", "SegaGenesis", "Platformer", 1, ["sonic the hedgehog", "sonic 1"], ["Platforming Adventures"], "Sonic Origins / Sega Mega Drive Classics"),
        entry("Sonic the Hedgehog 2", "Childhood 999-in-1", "SegaGenesis", "Platformer", 2, ["sonic 2", "sonic the hedgehog 2"], ["Platforming Adventures"], "Sonic Origins / Sega Mega Drive Classics"),
        entry("Street Fighter II Turbo", "Childhood 999-in-1", "SNES", "Fighting", 2, ["street fighter ii", "sf2"], ["Arcade Essentials"], "Street Fighter 30th Anniversary Collection"),
        entry("Mortal Kombat II", "Childhood 999-in-1", "SegaGenesis", "Fighting", 2, ["mortal kombat ii", "mk2"], ["Arcade Essentials"], "Original Genesis cartridge backup"),
        entry("Metal Slug Advance", "Childhood 999-in-1", "GameBoyAdvance", "Run and Gun", 1, ["metal slug advance", "metal slug"], ["Run and Gun"], "Original GBA cartridge backup"),
        entry("Prince of Persia", "Childhood 999-in-1", "SNES", "Platformer", 1, ["prince of persia"], ["Platforming Adventures"], "Original SNES/NES cartridge backup"),
        entry("Disney's Aladdin (Genesis)", "Childhood 999-in-1", "SegaGenesis", "Platformer", 1, ["aladdin genesis", "aladdin md"], ["Platforming Adventures"], "Disney Classic Games Collection"),
        entry("The Lion King", "Childhood 999-in-1", "SNES", "Platformer", 1, ["lion king"], ["Platforming Adventures"], "Disney Classic Games Collection"),
        entry("Jurassic Park", "Childhood 999-in-1", "NES", "Action", 1, ["jurassic park"], ["Hidden Gems"], "Jurassic Park Classic Games Collection"),
        entry("Captain Tsubasa", "Childhood 999-in-1", "NES", "Sports", 1, ["captain tsubasa"], ["Hidden Gems"], "Original Famicom cartridge backup"),
        entry("Soccer", "Childhood 999-in-1", "NES", "Sports", 2, ["soccer nes"], ["Arcade Essentials"], "Nintendo Switch Online NES"),
        entry("Tennis", "Childhood 999-in-1", "NES", "Sports", 2, ["tennis nes"], ["Arcade Essentials"], "Nintendo Switch Online NES"),
        entry("Baseball", "Childhood 999-in-1", "NES", "Sports", 2, ["baseball nes"], ["Arcade Essentials"], "Nintendo Switch Online NES"),
        entry("Track & Field", "Childhood 999-in-1", "NES", "Sports", 2, ["track and field", "hyper olympic"], ["Arcade Essentials"], "Arcade Archives / Original NES cart"),
        entry("Antarctic Adventure", "Childhood 999-in-1", "NES", "Racing", 1, ["antarctic adventure"], ["Racing Legends"], "Original Famicom cartridge backup"),
        entry("TwinBee", "Childhood 999-in-1", "NES", "Shooter", 2, ["twinbee", "twin bee"], ["Run and Gun", "Arcade Essentials"], "Nintendo Switch Online NES"),
        entry("Mappy", "Childhood 999-in-1", "NES", "Arcade", 2, ["mappy"], ["Arcade Essentials"], "Namco Museum Archives Vol. 1"),
        entry("Binary Land", "Childhood 999-in-1", "NES", "Puzzle", 1, ["binary land"], ["Puzzle Classics"], "Original Famicom multicart backup"),
        entry("Pooyan", "Childhood 999-in-1", "NES", "Arcade", 2, ["pooyan"], ["Arcade Essentials"], "Original Famicom cart"),
        entry("Yie Ar Kung-Fu", "Childhood 999-in-1", "NES", "Fighting", 2, ["yie ar kung-fu", "yie ar kung fu"], ["Arcade Essentials"], "Konami Classics / Famicom cart"),
        entry("Star Force", "Childhood 999-in-1", "NES", "Shooter", 2, ["star force"], ["Run and Gun", "Arcade Essentials"], "Nintendo Switch Online / Tecmo Arcade"),
        entry("Arkanoid", "Childhood 999-in-1", "NES", "Arcade", 2, ["arkanoid"], ["Arcade Essentials", "Puzzle Classics"], "Original NES cart"),
    ]
    out = ROOT / "library/franchise-catalog.json"
    out.write_text(json.dumps(items, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(items)} franchise/999-in-1 entries to {out}")


if __name__ == "__main__":
    build()
