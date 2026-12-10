# Publishing to the Steam Workshop

The in-game steps for Barotrauma 1.15.38.1. Two packages, each its own Workshop item; publish each the same way:

| Package (filelist `name` = Workshop title) | LocalMods folder | Page | Preview |
|---|---|---|---|
| `Large Diving Suit Locker` | `LargeDivingSuitLocker` | `description.bbcode` | `preview.png` (drawn by `tools/make_preview.py`, not committed) |
| `Large Diving Suit Locker - Descendant` | `LargeDivingSuitLockerDescendant` | `descendant-description.bbcode` | none drawn yet; take an in-game screenshot (512x512, under 1 MB) |

The Descendant add-on needs Home & Harbor. Run `tests/verify_descendant.py` before publishing it, and use its own
title, page and change note in place of the base package's below (Tags "Item", "Equipment"; change note: `First
release. A five-suit diving suit locker and a ten-tank oxygen tank shelf in the Home & Harbor Descendant style. Needs
Home & Harbor. For Barotrauma 1.15.38.1.`). Don't list the base package under Required Items: the add-on does not need it.

`modversion` is 1.0.0. UI names in quotes are the game's English texts, cited as `EnglishVanilla.xml:<line>`
(in `<Barotrauma>/Content/Texts/English/`). Names marked *(Steam)* are Steam's own web pages, not game texts.

## Before you start

- [ ] Cooper's in-game checks in `TESTING.md` pass. Don't upload before they do.
- [ ] `python -I -B tests/verify.py "<Barotrauma install dir>"` prints `OK`.
- [ ] Draw the preview (needs Pillow). It is 512x512 and under 1 MB; the game refuses a larger file
  (`EnglishVanilla.xml:230`). It contains the game's own art, so `.gitignore` keeps it out of the repo.

  ```
  python -I -B tools/make_preview.py "<Barotrauma install dir>"
  ```

  This writes `docs/workshop/preview.png`.
- [ ] `<Barotrauma>/LocalMods/LargeDivingSuitLocker` matches the repo's `LargeDivingSuitLocker` folder. If it
  doesn't, copy the folder over it. On 2026-12-09 the two were identical.

### Two things the publish button does to the filelist

- **The Title becomes the package name.** The Title box starts with the package name, and the published copy's
  filelist gets `name` = the Title, without any `:` (the game strips it). Leave the Title as
  `Large Diving Suit Locker`.
- **The LocalMods filelist is rewritten.** After a publish the game saves the LocalMods filelist again with the
  new `steamworkshopid`. The rewrite can drop XML comments and set `gameversion` to the running game.

## 1. Publish as Hidden

1. Main menu: "Mods" (`settingstab.mods`, `EnglishVanilla.xml:177`).
2. The "Publish" tab (`workshopmenutab.publish`, `EnglishVanilla.xml:277`).
3. Under "Not published" (`EnglishVanilla.xml:285`), select **Large Diving Suit Locker**.

## 2. Fill in the form

| Field | Text key | Value |
|---|---|---|
| "Preview Image", "Browse..." | `EnglishVanilla.xml:205-206` | `docs/workshop/preview.png` |
| "Title" | `EnglishVanilla.xml:201` | Leave it: `Large Diving Suit Locker` |
| "Description" | `EnglishVanilla.xml:202` | Paste all of `docs/workshop/description.bbcode` |
| "Mod version" | `EnglishVanilla.xml:283` | Check it reads `1.0.0`, the filelist's `modversion` |
| "Change note" | `EnglishVanilla.xml:211` | `First release. A five-suit diving suit locker and a ten-tank oxygen tank shelf with power, oxygen tank refill and Home & Harbor Device Catalog entries. For Barotrauma 1.15.38.1.` |
| "Tags" | `EnglishVanilla.xml:203`, `240`, `9469` | "Item", "Equipment" |
| "Visibility" | `EnglishVanilla.xml:259`, `263` | "Hidden" |

Tags must come from the game's list (`EnglishVanilla.xml:239-248`, `9464-9477`). Leave "Client-side" off: the
mod adds an item, so the server and every player need it.

Then press "Publish item" (`EnglishVanilla.xml:215`). On success the game says "... is now available in the
Steam Workshop!" (`EnglishVanilla.xml:227`). If the item needs the Workshop legal agreement, the game opens it
in the Steam overlay; accept it.

## 3. Record the Workshop id

Open `<Barotrauma>/LocalMods/LargeDivingSuitLocker/filelist.xml`, check it now has a `steamworkshopid="..."`
attribute, and write the id in the table at the end of this file. Also add the same `steamworkshopid` attribute
to the repo's `LargeDivingSuitLocker/filelist.xml` (it is hand-written, not generated), so copying the folder
over LocalMods later keeps the id: a copy without it would make the game publish a new Workshop item instead of
updating this one. `tests/verify.py` ignores the extra attribute.

## 4. Subscribe test

1. "Mods", then "Installed mods" (`EnglishVanilla.xml:275`). Disable the LocalMods copy first.
2. The game installs the Workshop copy right after the publish, so it should already be listed. Subscribe to the
   Hidden item on Steam only if it is missing (the owner can see Hidden items).
3. Enable it, start a round and open the console (F3): no red or yellow lines mentioning
   `Large Diving Suit Locker` or `ldsl_largedivingsuitlocker`. Open the submarine editor and find "Large Diving
   Suit Locker" under Diving.
4. Disable the Workshop copy and enable the LocalMods copy again for development.

## 5. Switch to Public

Set the item's visibility to Public on its Steam page *(Steam)*, or in the game: "Publish" tab, select the item
under "Published" (`EnglishVanilla.xml:284`), "Visibility" "Public" (`EnglishVanilla.xml:261`), then "Update"
(`EnglishVanilla.xml:314`).

## 6. Mod Support Bot

Give Mod Support Bot the Workshop link.

## 7. When Assigned Suits is published

The page names Assigned Suits as text only, because it was not published when this was written. Once it is,
replace the text `Assigned Suits (https://github.com/Co0pDawg/Baro-Assigned-Suits, Workshop page to come)` in
the Compatibility list of `description.bbcode` with a
`[url=https://steamcommunity.com/sharedfiles/filedetails/?id=<id>]Assigned Suits[/url]` link, and update the
Workshop description.

## 8. Updating later

1. After a game update, run `tests/verify.py`. Fix the item if it fails, then copy the repo's package folder over
   LocalMods (the `steamworkshopid` in the repo filelist keeps the item the same).
2. For a change, bump `modversion` in `LargeDivingSuitLocker/filelist.xml` and add a `CHANGELOG.md` entry.
3. "Mods", "Publish" tab, select the item under "Published". Check "Mod version": the game adds 1 to the last
   number when the version equals the Workshop copy's. Write a change note and press "Update"
   (`EnglishVanilla.xml:314`).

## Workshop ids

| Package | `steamworkshopid` |
|---|---|
| Large Diving Suit Locker | (not published yet) |
| Large Diving Suit Locker - Descendant | (not published yet) |
