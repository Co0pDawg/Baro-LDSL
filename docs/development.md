# Development notes

Moved from the README. The player-facing summary is in [README.md](../README.md). In-game checks are in [TESTING.md](../TESTING.md).

## Descendant add-on

`LargeDivingSuitLockerDescendant/` is a second package, **Large Diving Suit Locker - Descendant**, with its own Workshop page. It adds "Large Diving Suit Locker (Descendants)" (`ldsl_descendantlargedivingsuitlocker`) and "Large Oxygen Tank Shelf (Descendants)" (`ldsl_descendantlargeoxygentankshelf`): the same layout, power, refill, oxygen generator link and Device Catalog entry as the base items, drawn in the Home & Harbor Descendant style. Like the expansion's own Descendant three-tank shelf, the Descendant large shelf refills tanks 1.5 times as fast as the normal shelf (its draw, 50, is the same as the base large shelf's). Its art is pieced together from the expansion's own `DescendantContainers.png` (panel wall, crate-shelf posts and rails, the Descendant locker's header plate; the crate shelf and the Descendant three-tank shelf as their editor and catalog icons) and read from the expansion's folder, so this repo holds none of it.

- **Needs the Home & Harbor DLC.** Its files sit in a group that loads only when Home & Harbor is enabled; without the expansion the package loads nothing and reports no errors.
- It does not need the base package, and the two can be enabled together. Both items are listed under Diving, in the Descendants subcategory.

## Steam Workshop

The Workshop page texts are [`docs/workshop/description.bbcode`](workshop/description.bbcode) (base package) and [`docs/workshop/descendant-description.bbcode`](workshop/descendant-description.bbcode) (Descendant add-on), and [`docs/workshop/PUBLISHING.md`](workshop/PUBLISHING.md) has the publish steps for both. `python -I -B tools/make_preview.py "<Barotrauma install dir>"` draws the base package's 512x512 preview from the installed game's art (needs Pillow). The image is git-ignored, since this repo holds no game art. The add-on's preview is an in-game screenshot (512x512, under 1 MB), also not committed.

## Development

`python -I -B tests/verify.py` checks the package against the installed game: the vanilla items it builds on (for the shelf also that the refill stays the inherited Vent's, so tanks aren't refilled twice), the art rectangles, the texts and the Device Catalog. `python -I -B tests/verify_descendant.py` checks the Descendant add-on: the Home & Harbor load group, the `%ModDir:Home & Harbor Expansion%` texture paths, every rectangle against the expansion's sheet, unique identifiers, each item's layout, power and catalog entry against its base-package counterpart, and that the Descendant shelf's refill override equals the expansion's Descendant three-tank shelf's. Run both after each game update. In-game checks are in `TESTING.md`.
