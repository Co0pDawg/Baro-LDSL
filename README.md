# Large Diving Suit Locker

A Barotrauma mod that brings back the five-suit diving suit locker and the tall ten-tank oxygen tank shelf as working, placeable devices.

The base game still contains the old five-suit locker and the old tall tank shelf, but only as legacy items: they aren't in the build list, and the locker has no power connection and doesn't refill oxygen tanks. This mod adds new items that use the same art and leaves the legacy items alone, so old submarines and wrecks don't change.

## What it does

- **Holds five diving suits** (anything the normal diving suit locker takes; not exosuits).
- **Refills the oxygen tanks** in stored suits while powered, like the normal locker. It draws 30 power (the normal locker draws 10).
- **Links to the oxygen generator** the same way the normal locker does.
- **Device Catalog (Home & Harbor).** It's in the Storage category: 400 marks, 10 iron and 6 rubber, at most 5 per outpost. The normal one-suit locker is 100 marks, 3 iron and 2 rubber.
- **Submarine editor.** It's listed under Diving as "Large Diving Suit Locker".

**Large Oxygen Tank Shelf** (`ldsl_largeoxygentankshelf`), the legacy tall shelf's art and layout:

- **Holds ten oxygen tanks** in two columns (anything the normal oxygen tank shelf takes, including welding fuel tanks).
- **Refills them while powered** and links to the oxygen generator, both inherited from the normal three-tank shelf. It draws 50 power, the legacy tall shelf's draw (the three-tank shelf draws 30).
- **Device Catalog (Home & Harbor).** Storage category: 150 marks, 3 iron and 3 rubber, at most 5 per outpost. The three-tank shelf is 50 marks, 1 iron and 1 rubber.
- **Submarine editor.** It's listed under Diving as "Large Oxygen Tank Shelf".

## Requirements

- Barotrauma 1.15.38.1 or later.
- **Home & Harbor** is needed only for the Device Catalog entries. Without the expansion both items still load and can be placed in the submarine editor.
- No Lua, no other mods.

## Compatibility

- It adds two new items (`ldsl_largedivingsuitlocker`, `ldsl_largeoxygentankshelf`) and overrides nothing.
- The locker is a variant of the vanilla diving suit locker and the shelf of the vanilla three-tank shelf (`oxygentankshelf2`), so a mod that overrides those also changes these items' power, wiring and refill behaviour.
- With [Assigned Suits](https://github.com/Co0pDawg/Baro-Assigned-Suits) it counts as a home locker, and holds one slot for each assigned suit that is out.

## Descendant add-on

`LargeDivingSuitLockerDescendant/` is a second package, **Large Diving Suit Locker - Descendant**, with its own Workshop page. It adds "Large Diving Suit Locker (Descendants)" (`ldsl_descendantlargedivingsuitlocker`) and "Large Oxygen Tank Shelf (Descendants)" (`ldsl_descendantlargeoxygentankshelf`): the same layout, power, refill, oxygen generator link and Device Catalog entry as the base items, drawn in the Home & Harbor Descendant style. Like the expansion's own Descendant three-tank shelf, the Descendant large shelf refills tanks 1.5 times as fast as the normal shelf (its draw, 50, is the same as the base large shelf's). Its art is pieced together from the expansion's own `DescendantContainers.png` (panel wall, crate-shelf posts and rails, the Descendant locker's header plate; the crate shelf and the Descendant three-tank shelf as their editor and catalog icons) and read from the expansion's folder, so this repo holds none of it.

- **Needs the Home & Harbor DLC.** Its files sit in a group that loads only when Home & Harbor is enabled; without the expansion the package loads nothing and reports no errors.
- It does not need the base package, and the two can be enabled together. Both items are listed under Diving, in the Descendants subcategory.

## Credits

The locker and shelf art, the locker's name and both descriptions are Barotrauma's own (FakeFish / Undertow Games), used from the installed game. The Descendant add-on's art is Home & Harbor's own (FakeFish / Undertow Games), read from the installed expansion. This repo contains no game or expansion art. The MIT license covers this mod's XML and scripts.

## Steam Workshop

The Workshop page texts are `docs/workshop/description.bbcode` (base package) and `docs/workshop/descendant-description.bbcode` (Descendant add-on), and `docs/workshop/PUBLISHING.md` has the publish steps for both. `python -I -B tools/make_preview.py "<Barotrauma install dir>"` draws the base package's 512x512 preview from the installed game's art (needs Pillow). The image is git-ignored, since this repo holds no game art. The add-on's preview is an in-game screenshot (512x512, under 1 MB), also not committed.

## Development

`python -I -B tests/verify.py` checks the package against the installed game: the vanilla items it builds on (for the shelf also that the refill stays the inherited Vent's, so tanks aren't refilled twice), the art rectangles, the texts and the Device Catalog. `python -I -B tests/verify_descendant.py` checks the Descendant add-on: the Home & Harbor load group, the `%ModDir:Home & Harbor Expansion%` texture paths, every rectangle against the expansion's sheet, unique identifiers, each item's layout, power and catalog entry against its base-package counterpart, and that the Descendant shelf's refill override equals the expansion's Descendant three-tank shelf's. Run both after each game update. In-game checks are in `TESTING.md`.
