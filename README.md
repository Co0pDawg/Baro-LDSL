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

## Credits

The locker art, name and description are Barotrauma's own (FakeFish / Undertow Games), used from the installed game; this repo contains no game art. The MIT license covers this mod's XML and scripts.

## Steam Workshop

The Workshop page text is `docs/workshop/description.bbcode`, and `docs/workshop/PUBLISHING.md` has the publish steps. `python -I -B tools/make_preview.py "<Barotrauma install dir>"` draws the 512x512 preview from the installed game's art (needs Pillow). The image is git-ignored, since this repo holds no game art.

## Development

`python -I -B tests/verify.py` checks the package against the installed game: the vanilla items it builds on, the art rectangles, the texts and the Device Catalog. Run it after each game update. In-game checks are in `TESTING.md`.
