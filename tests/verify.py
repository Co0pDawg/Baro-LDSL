"""Check the "Large Diving Suit Locker" package against the installed game.

Fails if the XML does not parse, the filelist does not list exactly the package's files, the vanilla base item or
the legacy item changed in a way this mod copies from (sprite rectangles, container layout, name texts), an asset
or resource identifier does not resolve, or the catalog entry stops matching the Home & Harbor Device Catalog.

Usage: python -I -B tests/verify.py [<Barotrauma install dir>]
The install folder defaults to BAROTRAUMA_DIR, then the standard Steam folders.
"""

import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent.parent
PACKAGE_DIR = REPO_DIR / "LargeDivingSuitLocker"
ITEM_FILE = PACKAGE_DIR / "Items" / "largedivingsuitlocker.xml"
ITEM_ID = "ldsl_largedivingsuitlocker"
BASE_ID = "divingsuitlocker"
LEGACY_ID = "divingsuitlocker2"
DLC_DIR = Path("DLC") / "Home & Harbor"
COPIED_CONTAINER_ATTRS = ("capacity", "slotsperrow", "itempos", "iteminterval", "itemrotation", "containedspritedepth")
SPRITE_ATTRS = ("depth", "sourcerect", "origin", "offset")

failures = []


def check(condition, message):
    if not condition:
        failures.append(message)


def find_game_dir(argv):
    candidates = [argv[1]] if len(argv) > 1 else []
    if os.environ.get("BAROTRAUMA_DIR"):
        candidates.append(os.environ["BAROTRAUMA_DIR"])
    candidates += [
        "C:/Program Files (x86)/Steam/steamapps/common/Barotrauma",
        "D:/Steam Library/steamapps/common/Barotrauma",
        "D:/SteamLibrary/steamapps/common/Barotrauma",
    ]
    for candidate in candidates:
        if (Path(candidate) / "Content" / "Items" / "Containers" / "containers.xml").is_file():
            return Path(candidate)
    sys.exit("Barotrauma install not found; pass its folder or set BAROTRAUMA_DIR.")


def item_by_id(root, identifier):
    for item in root.iter("Item"):
        if item.get("identifier") == identifier:
            return item
    return None


def sprites(item):
    out = []
    for element in item:
        if element.tag in ("Sprite", "DecorativeSprite"):
            out.append((element.tag,) + tuple(element.get(name) for name in SPRITE_ATTRS))
    return out


def main():
    game = find_game_dir(sys.argv)

    filelist = ET.parse(PACKAGE_DIR / "filelist.xml").getroot()
    check(filelist.tag == "contentpackage", "filelist root is not <contentpackage>")
    check(filelist.get("corepackage") == "false", "filelist corepackage is not false")
    listed = sorted(e.get("file", "").replace("%ModDir%/", "") for e in filelist)
    on_disk = sorted(
        p.relative_to(PACKAGE_DIR).as_posix() for p in PACKAGE_DIR.rglob("*") if p.is_file() and p.name != "filelist.xml"
    )
    check(listed == on_disk, f"filelist lists {listed}, package holds {on_disk}")
    vanilla_package = ET.parse(game / "Content" / "ContentPackages" / "Vanilla.xml").getroot()
    check(
        filelist.get("gameversion") == vanilla_package.get("gameversion"),
        f"filelist gameversion {filelist.get('gameversion')} is not the game's {vanilla_package.get('gameversion')}",
    )

    mod_root = ET.parse(ITEM_FILE).getroot()
    mod_items = list(mod_root.iter("Item"))
    check(len(mod_items) == 1, "the package must define exactly one item")
    item = item_by_id(mod_root, ITEM_ID)
    if item is None:
        sys.exit(f"{ITEM_ID} not found in {ITEM_FILE}")
    check(item.get("variantof") == BASE_ID, f"{ITEM_ID} is not a variant of {BASE_ID}")

    containers = ET.parse(game / "Content" / "Items" / "Containers" / "containers.xml").getroot()
    base = item_by_id(containers, BASE_ID)
    legacy = item_by_id(containers, LEGACY_ID)
    if base is None or legacy is None:
        sys.exit(f"vanilla {BASE_ID} or {LEGACY_ID} is gone from containers.xml")
    for component in ("Powered", "ConnectionPanel", "Vent", "ItemContainer"):
        check(base.find(component) is not None, f"vanilla {BASE_ID} lost its <{component}>, which the variant inherits")
    check(base.find("ItemContainer/Containable") is not None, f"vanilla {BASE_ID} lost its <Containable>")
    check(base.find("ItemContainer/GuiFrame") is not None, f"vanilla {BASE_ID} lost its container <GuiFrame>")
    check(base.find("CatalogItem") is None, f"vanilla {BASE_ID} now defines its own <CatalogItem>; the variant would inherit it")
    check(legacy.get("category") == "Legacy", f"vanilla {LEGACY_ID} is no longer a Legacy item; this mod may be redundant")

    check(sprites(item) == sprites(legacy), f"sprites differ from vanilla {LEGACY_ID}: {sprites(item)} vs {sprites(legacy)}")
    check(item.get("scale") == legacy.get("scale"), "scale differs from the legacy item")
    mod_container, legacy_container = item.find("ItemContainer"), legacy.find("ItemContainer")
    for name in COPIED_CONTAINER_ATTRS:
        check(
            mod_container.get(name) == legacy_container.get(name),
            f"ItemContainer {name}: {mod_container.get(name)} vs legacy {legacy_container.get(name)}",
        )
    check(
        legacy_container.find("Containable").attrib == base.find("ItemContainer/Containable").attrib,
        "the legacy and current lockers no longer accept the same items",
    )
    tags = item.get("tags", "").split(",")
    check("divingsuitcontainer" in tags and "container" in tags, "missing the container tags")
    check("oxygentankrefiller" in base.get("tags", "").split(",") and "oxygentankrefiller" in tags, "oxygentankrefiller tag")
    check("divingsuitcontainerwindow" not in tags, "the window tag belongs to the one-suit locker's art")

    for element in item.iter():
        texture = element.get("texture")
        if texture is not None:
            check((game / texture).is_file(), f"texture {texture} not found in the game folder")

    materials = ET.parse(game / "Content" / "Items" / "Materials" / "materials.xml").getroot()
    catalog_item = item.find("CatalogItem")
    check(catalog_item is not None, "no <CatalogItem>")
    for cost in catalog_item.findall("ResourceCost"):
        check(item_by_id(materials, cost.get("item")) is not None, f"ResourceCost item {cost.get('item')} is not a vanilla material")

    texts = (game / "Content" / "Texts" / "English" / "EnglishVanilla.xml").read_text(encoding="utf-8")
    for key in (f"entityname.{LEGACY_ID}", f"entitydescription.{LEGACY_ID}"):
        check(f"<{key}>" in texts, f"vanilla text {key} is gone")

    catalogs_file = game / DLC_DIR / "Content" / "Items" / "Tools" / "catalogs.xml"
    if catalogs_file.is_file():
        catalogs = ET.parse(catalogs_file).getroot()
        device_catalog = item_by_id(catalogs, catalog_item.get("catalog"))
        check(device_catalog is not None, f"catalog {catalog_item.get('catalog')} not found in the expansion")
        if device_catalog is not None:
            categories = [c.get("identifier") for c in device_catalog.iter("Category")]
            check(catalog_item.get("category") in categories, f"catalog category {catalog_item.get('category')} not found")
            one_suit = [c for c in device_catalog.iter("CatalogItem") if c.get("identifier") == BASE_ID]
            check(len(one_suit) == 1, f"the catalog no longer lists {BASE_ID}")
            if one_suit:
                check(
                    int(catalog_item.get("cost")) < 5 * int(one_suit[0].get("cost")),
                    "the five-suit locker should cost less than five one-suit lockers",
                )
                check(
                    int(catalog_item.get("cost")) > int(one_suit[0].get("cost")),
                    "the five-suit locker should cost more than one one-suit locker",
                )
        known = {a.lower() for c in device_catalog.iter("CatalogItem") for a in c.attrib} | {"catalog", "category"}
        for name in catalog_item.attrib:
            check(name.lower() in known, f"CatalogItem attribute {name} is not used anywhere in the expansion's catalogs")
    else:
        print("note: Home & Harbor is not installed; catalog checks skipped")

    if failures:
        print("FAILED")
        for failure in failures:
            print(" -", failure)
        return 1
    print("OK: package verified against", game)
    return 0


if __name__ == "__main__":
    sys.exit(main())
