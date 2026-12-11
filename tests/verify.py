"""Check the "Large Diving Suit Locker" package against the installed game.

Fails if the XML does not parse, the filelist does not list exactly the package's files, the vanilla base items or
the legacy items changed in a way this mod copies from (sprite rectangles, container layout, name texts), an asset
or resource identifier does not resolve, or a catalog entry stops matching the Home & Harbor Device Catalog.
Covers both items: the large diving suit locker and the large oxygen tank shelf.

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
SHELF_FILE = PACKAGE_DIR / "Items" / "largeoxygentankshelf.xml"
SHELF_ID = "ldsl_largeoxygentankshelf"
SHELF_BASE_ID = "oxygentankshelf2"
SHELF_LEGACY_ID = "oxygentankshelf"
TEXT_FILE = PACKAGE_DIR / "Texts" / "English.xml"
COPIED_CONTAINER_ATTRS = ("capacity", "slotsperrow", "itempos", "iteminterval", "itemrotation", "containedspritedepth")
SHELF_CONTAINER_ATTRS = COPIED_CONTAINER_ATTRS + ("itemsperrow", "itemsuseinventoryplacement", "maxstacksize")
SPRITE_ATTRS = ("depth", "sourcerect", "origin", "offset")
VANILLA_CONTAINERS_DIR = "Content/Items/Containers"

failures = []


def check(condition, message):
    if not condition:
        failures.append(message)


def is_game_dir(path):
    return (Path(path) / "Content" / "Items" / "Containers" / "containers.xml").is_file()


def find_game_dir(argv):
    if len(argv) > 1:
        if not is_game_dir(argv[1]):
            sys.exit(f"{argv[1]} is not a Barotrauma install folder (no Content/Items/Containers/containers.xml).")
        return Path(argv[1])
    candidates = []
    if os.environ.get("BAROTRAUMA_DIR"):
        candidates.append(os.environ["BAROTRAUMA_DIR"])
    candidates += [
        "C:/Program Files (x86)/Steam/steamapps/common/Barotrauma",
        "D:/Steam Library/steamapps/common/Barotrauma",
        "D:/SteamLibrary/steamapps/common/Barotrauma",
    ]
    for candidate in candidates:
        if is_game_dir(candidate):
            return Path(candidate)
    sys.exit("Barotrauma install not found; pass its folder or set BAROTRAUMA_DIR.")


def item_by_id(root, identifier):
    for item in root.iter("Item"):
        if item.get("identifier") == identifier:
            return item
    return None


def resolve_texture(texture, xml_dir):
    """Return a texture's path from the game folder: a bare file name is relative to its XML file's folder."""
    path = texture if "/" in texture else f"{xml_dir}/{texture}"
    return path.lower()  # The game folder is on a case-insensitive file system.


def sprites(item, xml_dir):
    """Return each Sprite and DecorativeSprite as (tag, resolved texture, depth, sourcerect, origin, offset)."""
    out = []
    for element in item:
        if element.tag in ("Sprite", "DecorativeSprite"):
            texture = resolve_texture(element.get("texture", ""), xml_dir)
            out.append((element.tag, texture) + tuple(element.get(name) for name in SPRITE_ATTRS))
    return out


def check_catalog_entry(catalog_item, catalogs, label):
    """Check a CatalogItem's catalog, category and attribute names against the expansion; return the catalog."""
    device_catalog = item_by_id(catalogs, catalog_item.get("catalog"))
    check(device_catalog is not None, f"{label}: catalog {catalog_item.get('catalog')} not found in the expansion")
    if device_catalog is None:
        return None
    categories = [c.get("identifier") for c in device_catalog.iter("Category")]
    check(catalog_item.get("category") in categories, f"{label}: catalog category {catalog_item.get('category')} not found")
    known = {a.lower() for c in device_catalog.iter("CatalogItem") for a in c.attrib} | {"catalog", "category"}
    for name in catalog_item.attrib:
        check(name.lower() in known, f"{label}: CatalogItem attribute {name} is not used anywhere in the expansion's catalogs")
    return device_catalog


def attr(element, name):
    """Return an attribute by case-insensitive name, as the game reads them."""
    for key, value in element.attrib.items():
        if key.lower() == name:
            return value
    return None


def name_key(item, vanilla_base):
    """Return the text key the game names an item by: its nameidentifier, else the one it inherits, else its identifier.

    A variant keeps every attribute of its base that it does not set, nameidentifier included.
    """
    for source in (item, vanilla_base):
        if source is not None and source.get("nameidentifier"):
            return source.get("nameidentifier")
    return item.get("identifier")


def check_shelf(game, containers, materials, catalogs, package_texts):
    """Check the large oxygen tank shelf against vanilla's current and legacy shelves."""
    shelf_items = list(ET.parse(SHELF_FILE).getroot().iter("Item"))
    check(len(shelf_items) == 1, f"{SHELF_FILE.name} must define exactly one item")
    shelf = shelf_items[0] if shelf_items else None
    if shelf is None or shelf.get("identifier") != SHELF_ID:
        failures.append(f"{SHELF_ID} not found in {SHELF_FILE}")
        return
    check(shelf.get("variantof") == SHELF_BASE_ID, f"{SHELF_ID} is not a variant of {SHELF_BASE_ID}")
    base = item_by_id(containers, SHELF_BASE_ID)
    legacy = item_by_id(containers, SHELF_LEGACY_ID)
    if base is None or legacy is None:
        failures.append(f"vanilla {SHELF_BASE_ID} or {SHELF_LEGACY_ID} is gone from containers.xml")
        return
    check(legacy.get("category") == "Legacy", f"vanilla {SHELF_LEGACY_ID} is no longer a Legacy item; the shelf may be redundant")
    for component in ("Powered", "ConnectionPanel", "Vent", "ItemContainer"):
        check(base.find(component) is not None, f"vanilla {SHELF_BASE_ID} lost its <{component}>, which the variant inherits")
    check(base.find("CatalogItem") is None, f"vanilla {SHELF_BASE_ID} now defines its own <CatalogItem>")
    check("oxygengenerator" in (base.get("allowedlinks") or ""), f"vanilla {SHELF_BASE_ID} no longer links to the oxygen generator")

    # One refill only: the inherited Vent refills contained tanks, and nothing in the shelf or its inherited
    # Containable adds the legacy OnContaining refill.
    vent_effects = base.findall("Vent/StatusEffect")
    check(
        any(e.get("type") == "OnActive" and e.get("targettype") == "Contained" for e in vent_effects),
        f"vanilla {SHELF_BASE_ID}'s Vent no longer refills contained items",
    )
    check(base.find("ItemContainer/Containable/StatusEffect") is None, f"vanilla {SHELF_BASE_ID} now also refills in its Containable")
    check(shelf.find("ItemContainer/Containable") is None, "the shelf must inherit its Containable, not redeclare it")
    check(shelf.find(".//StatusEffect") is None, "the shelf must not add StatusEffects (the Vent already refills)")
    base_containable = base.find("ItemContainer/Containable")
    legacy_containable = legacy.find("ItemContainer/Containable")
    check(
        base_containable is not None
        and legacy_containable is not None
        and base_containable.get("items") == legacy_containable.get("items"),
        "the legacy and current shelves no longer accept the same items",
    )

    shelf_sprites = sprites(shelf, VANILLA_CONTAINERS_DIR)
    legacy_sprites = sprites(legacy, VANILLA_CONTAINERS_DIR)
    check(shelf_sprites == legacy_sprites, f"shelf sprites differ from vanilla {SHELF_LEGACY_ID}: {shelf_sprites} vs {legacy_sprites}")
    check(shelf.get("scale") == legacy.get("scale"), "shelf scale differs from the legacy shelf")
    for element in shelf.iter():
        texture = element.get("texture")
        if texture is not None:
            check((game / texture).is_file(), f"texture {texture} not found in the game folder")
    container, legacy_container = shelf.find("ItemContainer"), legacy.find("ItemContainer")
    base_container = base.find("ItemContainer")
    if container is None or legacy_container is None or base_container is None:
        failures.append("the shelf, legacy shelf or current shelf has no <ItemContainer>")
        return
    for name in SHELF_CONTAINER_ATTRS:
        check(
            attr(container, name) == attr(legacy_container, name),
            f"shelf ItemContainer {name}: {attr(container, name)} vs legacy {attr(legacy_container, name)}",
        )
    slots = sorted(int(icon.get("slotindex")) for icon in container.findall("SlotIcon"))
    check(slots == list(range(int(container.get("capacity")))), f"shelf slot icons {slots} do not cover every slot")
    powered, legacy_powered = shelf.find("Powered"), legacy.find("Powered")
    check(powered is not None, "the shelf does not set its power draw")
    if powered is not None and legacy_powered is not None:
        check(
            powered.get("powerconsumption") == legacy_powered.get("powerconsumption"),
            "the shelf's draw is not the legacy tall shelf's",
        )

    catalog_item = shelf.find("CatalogItem")
    check(catalog_item is not None, "the shelf has no <CatalogItem>")
    if catalog_item is not None:
        for cost in catalog_item.findall("ResourceCost"):
            check(item_by_id(materials, cost.get("item")) is not None, f"ResourceCost item {cost.get('item')} is not a vanilla material")
        device_catalog = check_catalog_entry(catalog_item, catalogs, "shelf") if catalogs is not None else None
        if device_catalog is not None:
            small = [c for c in device_catalog.iter("CatalogItem") if c.get("identifier") == SHELF_BASE_ID]
            check(len(small) == 1, f"the catalog no longer lists {SHELF_BASE_ID}")
            if small:
                ratio = int(container.get("capacity")) / int(base_container.get("capacity"))
                check(
                    int(small[0].get("cost")) < int(catalog_item.get("cost")) < ratio * int(small[0].get("cost")),
                    "the large shelf should cost more than one small shelf and less than the same number of tanks in small shelves",
                )

    check(name_key(shelf, base) == SHELF_ID, f"the shelf is named by entityname.{name_key(shelf, base)}, not its own text")
    name = package_texts.find(f"entityname.{SHELF_ID}")
    check(name is not None and bool((name.text or "").strip()), f"text entityname.{SHELF_ID} is missing or empty in {TEXT_FILE.name}")
    vanilla_texts = (game / "Content" / "Texts" / "English" / "EnglishVanilla.xml").read_text(encoding="utf-8")
    check(f"<entitydescription.{shelf.get('descriptionidentifier')}>" in vanilla_texts, "the shelf's description text is gone")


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

    package_texts = ET.parse(TEXT_FILE).getroot()
    check(package_texts.tag == "infotexts", f"{TEXT_FILE.name} is not an infotexts file")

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
    check(name_key(item, base) == LEGACY_ID, f"the locker is named by entityname.{name_key(item, base)}, not the legacy {LEGACY_ID}")

    item_sprites = sprites(item, VANILLA_CONTAINERS_DIR)
    legacy_sprites = sprites(legacy, VANILLA_CONTAINERS_DIR)
    check(item_sprites == legacy_sprites, f"sprites differ from vanilla {LEGACY_ID}: {item_sprites} vs {legacy_sprites}")
    check(item.get("scale") == legacy.get("scale"), "scale differs from the legacy item")
    mod_container, legacy_container = item.find("ItemContainer"), legacy.find("ItemContainer")
    if mod_container is None or legacy_container is None:
        failures.append("the locker or the legacy locker has no <ItemContainer>")
    else:
        for name in COPIED_CONTAINER_ATTRS:
            check(
                mod_container.get(name) == legacy_container.get(name),
                f"ItemContainer {name}: {mod_container.get(name)} vs legacy {legacy_container.get(name)}",
            )
        legacy_containable = legacy_container.find("Containable")
        base_containable = base.find("ItemContainer/Containable")
        check(
            legacy_containable is not None
            and base_containable is not None
            and legacy_containable.attrib == base_containable.attrib,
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
    for cost in catalog_item.findall("ResourceCost") if catalog_item is not None else ():
        check(item_by_id(materials, cost.get("item")) is not None, f"ResourceCost item {cost.get('item')} is not a vanilla material")

    texts = (game / "Content" / "Texts" / "English" / "EnglishVanilla.xml").read_text(encoding="utf-8")
    for key in (f"entityname.{LEGACY_ID}", f"entitydescription.{LEGACY_ID}"):
        check(f"<{key}>" in texts, f"vanilla text {key} is gone")

    catalogs_file = game / DLC_DIR / "Content" / "Items" / "Tools" / "catalogs.xml"
    if catalogs_file.is_file():
        catalogs = ET.parse(catalogs_file).getroot()
        device_catalog = check_catalog_entry(catalog_item, catalogs, "locker") if catalog_item is not None else None
        if device_catalog is not None:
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
    else:
        catalogs = None
        print("note: Home & Harbor is not installed; catalog checks skipped")

    check_shelf(game, containers, materials, catalogs, package_texts)

    if failures:
        print("FAILED")
        for failure in failures:
            print(" -", failure)
        return 1
    print("OK: package verified against", game)
    return 0


if __name__ == "__main__":
    sys.exit(main())
