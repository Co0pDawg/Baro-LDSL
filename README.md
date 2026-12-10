# Large Diving Suit Locker

A Barotrauma mod that brings back the five-suit diving suit locker as a working, placeable device.

The base game still contains the old five-suit locker, but only as a legacy item: it isn't in the build list, has no power connection and doesn't refill oxygen tanks. This mod adds a new item that uses the same art and leaves the legacy item alone, so old submarines and wrecks don't change.

## What it does

- **Holds five diving suits** (anything the normal diving suit locker takes; not exosuits).
- **Refills the oxygen tanks** in stored suits while powered, like the normal locker. It draws 30 power (the normal locker draws 10).
- **Links to the oxygen generator** the same way the normal locker does.
- **Device Catalog (Home & Harbor).** It's in the Storage category: 400 marks, 10 iron and 6 rubber, at most 5 per outpost. The normal one-suit locker is 100 marks, 3 iron and 2 rubber.
- **Submarine editor.** It's listed under Diving as "Large Diving Suit Locker".

## Requirements

- Barotrauma 1.15.38.1 or later.
- **Home & Harbor** is needed only for the Device Catalog entry. Without the expansion the item still loads and can be placed in the submarine editor.
- No Lua, no other mods.

## Compatibility

- It adds one new item (`ldsl_largedivingsuitlocker`) and overrides nothing.
- It is a variant of the vanilla diving suit locker, so a mod that overrides that locker also changes this one's power, wiring and refill behaviour.
- With [Assigned Suits](https://github.com/Co0pDawg/Baro-Assigned-Suits) it counts as a home locker, and holds one slot for each assigned suit that is out.

## Descendant add-on

`LargeDivingSuitLockerDescendant/` is a second package, **Large Diving Suit Locker - Descendant**, with its own Workshop page. It adds "Large Diving Suit Locker (Descendants)" (`ldsl_descendantlargedivingsuitlocker`): the same five-suit locker, layout, power, refill, oxygen generator link and Device Catalog entry as the base item, drawn in the Home & Harbor Descendant style. Its art is pieced together from the expansion's own `DescendantContainers.png` (panel wall, crate-shelf posts and rails, the Descendant locker's header plate) and read from the expansion's folder, so this repo holds none of it.

- **Needs the Home & Harbor DLC.** Its files sit in a group that loads only when Home & Harbor is enabled; without the expansion the package loads nothing and reports no errors.
- It does not need the base package, and the two can be enabled together. It is listed under Diving, in the Descendants subcategory.

## Credits

The locker art, name and description are Barotrauma's own (FakeFish / Undertow Games), used from the installed game; this repo contains no game art. The MIT license covers this mod's XML and scripts.

## Steam Workshop

The Workshop page text is `docs/workshop/description.bbcode`, and `docs/workshop/PUBLISHING.md` has the publish steps. `python -I -B tools/make_preview.py "<Barotrauma install dir>"` draws the 512x512 preview from the installed game's art (needs Pillow). The image is git-ignored, since this repo holds no game art.

## Development

`python -I -B tests/verify.py` checks the package against the installed game: the vanilla items it builds on, the art rectangles, the texts and the Device Catalog. `python -I -B tests/verify_descendant.py` checks the Descendant add-on: the Home & Harbor load group, the `%ModDir:Home & Harbor Expansion%` texture paths, every rectangle against the expansion's sheet, a unique identifier, and the layout, power and catalog entry against the base item. Run both after each game update. In-game checks are in `TESTING.md`.
