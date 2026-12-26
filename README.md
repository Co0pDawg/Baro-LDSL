# Large Diving Suit Locker

Brings back the five-suit diving suit locker and the tall ten-tank oxygen tank shelf as working, placeable devices that refill the oxygen tanks they hold.

The base game still contains the old five-suit locker and the old tall tank shelf, but only as legacy items: they aren't in the build list, and the locker has no power connection and doesn't refill oxygen tanks. This mod adds new items that use the same art and leaves the legacy items alone, so old submarines and wrecks don't change.

<!-- screenshot: docs/images/large-diving-suit-locker.png (in-game, added later) -->

## Get it

- [Large Diving Suit Locker](https://steamcommunity.com/sharedfiles/filedetails/?id=3854508839) on the Steam Workshop.
- [Large Diving Suit Locker - Descendant](https://steamcommunity.com/sharedfiles/filedetails/?id=3854509237): an optional second package with the same items in the Home & Harbor Descendant style (see below).

To install from this repo instead, copy `LargeDivingSuitLocker/` (and, for the add-on, `LargeDivingSuitLockerDescendant/`) into `<Barotrauma>/LocalMods/` and enable it in the Mods menu.

Requirements:

- Barotrauma 1.15.38.1 or later.
- **Home & Harbor** is needed only for the Device Catalog entries. Without the expansion both items still load and can be placed in the submarine editor.
- No Lua, no other mods.

## What it does

**Large Diving Suit Locker:**

- **Holds five diving suits** (anything the normal diving suit locker takes; not exosuits).
- **Refills the oxygen tanks** in stored suits while powered, like the normal locker. It draws 30 power (the normal locker draws 10).
- **Links to the oxygen generator** the same way the normal locker does.
- **Device Catalog (Home & Harbor).** It's in the Storage category: 400 marks, 10 iron and 6 rubber, at most 5 per outpost. The normal one-suit locker is 100 marks, 3 iron and 2 rubber.
- **Submarine editor.** It's listed under Diving as "Large Diving Suit Locker".

**Large Oxygen Tank Shelf**, the legacy tall shelf's art and layout:

- **Holds ten oxygen tanks** in two columns (anything the normal oxygen tank shelf takes, including welding fuel tanks).
- **Refills them while powered** and links to the oxygen generator, both inherited from the normal three-tank shelf. It draws 50 power, the legacy tall shelf's draw (the three-tank shelf draws 30).
- **Device Catalog (Home & Harbor).** Storage category: 150 marks, 3 iron and 3 rubber, at most 5 per outpost. The three-tank shelf is 50 marks, 1 iron and 1 rubber.
- **Submarine editor.** It's listed under Diving as "Large Oxygen Tank Shelf".

### Descendant add-on

**Large Diving Suit Locker - Descendant** is a second package with its own Workshop page. It adds "Large Diving Suit Locker (Descendants)" and "Large Oxygen Tank Shelf (Descendants)": the same layout, power, refill, oxygen generator link and Device Catalog entry as the base items, drawn in the Home & Harbor Descendant style. Like the expansion's own Descendant three-tank shelf, the Descendant large shelf refills tanks 1.5 times as fast as the normal shelf.

- **Needs the Home & Harbor DLC.** Without the expansion the package loads nothing and reports no errors.
- It does not need the base package, and the two can be enabled together. Both items are listed under Diving, in the Descendants subcategory.

## Testing status

- Published on the Workshop after a boot test. It has not been play-tested in game; the in-game checks are in [TESTING.md](TESTING.md).
- Offline scripts (`tests/verify.py`, `tests/verify_descendant.py`) check the packages against the installed game.
- Multiplayer has not been tested.

## Compatibility

- It adds two new items (`ldsl_largedivingsuitlocker`, `ldsl_largeoxygentankshelf`) and overrides nothing.
- The locker is a variant of the vanilla diving suit locker and the shelf of the vanilla three-tank shelf (`oxygentankshelf2`), so a mod that overrides those also changes these items' power, wiring and refill behaviour.
- With [Assigned Suits](https://github.com/Co0pDawg/Baro-Assigned-Suits) it counts as a home locker, and holds one slot for each assigned suit that is out.

## Credits

The locker and shelf art, the locker's name and both descriptions are Barotrauma's own (FakeFish / Undertow Games), used from the installed game. The Descendant add-on's art is Home & Harbor's own (FakeFish / Undertow Games), read from the installed expansion. This repo contains no game or expansion art. The MIT license covers this mod's XML and scripts.

## For developers

The package checks, the Descendant add-on's build notes and the Workshop publishing steps are in [docs/development.md](docs/development.md) and [docs/workshop/PUBLISHING.md](docs/workshop/PUBLISHING.md).

```
python -I -B tests/verify.py
python -I -B tests/verify_descendant.py
```

Run both after each game update.

<sub>🤖 Generated with [Claude Code](https://claude.com/claude-code), built with [Orc-istration](https://github.com/Co0pDawg/Orc-istration) 🧌 in [Orca ADE](https://github.com/stablyai/orca) 🐋</sub>
