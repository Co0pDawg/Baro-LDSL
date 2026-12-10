"""Check the "Large Diving Suit Locker - Descendant" add-on package against the installed game and expansion.

Fails if an XML file does not parse, the filelist does not load exactly the package's files inside a group that
needs Home & Harbor, a texture is not the expansion's (or its %ModDir:...% name is not the expansion's package name),
a sprite rectangle lies outside its PNG, the item's identifier is not unique, its container layout, power or catalog
entry drift from the base Large Diving Suit Locker, or a text it names is missing.

Usage: python -I -B tests/verify_descendant.py [<Barotrauma install dir>]
The install folder defaults to BAROTRAUMA_DIR, then the standard Steam folders. Needs Home & Harbor installed.
"""

import os
import struct
import sys
import xml.etree.ElementTree as ET
from collections.abc import Iterator, Sequence
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent.parent
PACKAGE_DIR = REPO_DIR / "LargeDivingSuitLockerDescendant"
PACKAGE_NAME = "Large Diving Suit Locker - Descendant"
ITEM_FILE = PACKAGE_DIR / "Items" / "descendantlargedivingsuitlocker.xml"
TEXT_FILE = PACKAGE_DIR / "Texts" / "English.xml"
ITEM_ID = "ldsl_descendantlargedivingsuitlocker"
BASE_PACKAGE_DIR = REPO_DIR / "LargeDivingSuitLocker"
BASE_ITEM_FILE = BASE_PACKAGE_DIR / "Items" / "largedivingsuitlocker.xml"
BASE_ITEM_ID = "ldsl_largedivingsuitlocker"
VANILLA_LOCKER_ID = "divingsuitlocker"
DLC_DIR = Path("DLC") / "Home & Harbor"
DLC_LOCKER_ID = "descendantdivingsuitlocker"
LAYOUT_ATTRS = ("capacity", "slotsperrow", "itempos", "iteminterval", "itemrotation", "containedspritedepth")

failures: list[str] = []


def check(condition: bool, message: str) -> None:
    """Record a failure message when the condition is false."""
    if not condition:
        failures.append(message)


def find_game_dir(argv: Sequence[str]) -> Path:
    """Return the Barotrauma install folder from the command line, BAROTRAUMA_DIR or a Steam default."""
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


def item_by_id(root: ET.Element, identifier: str) -> ET.Element | None:
    """Return the <Item> with this identifier under root, or None."""
    for item in root.iter("Item"):
        if item.get("identifier") == identifier:
            return item
    return None


def png_size(path: Path) -> tuple[int, int]:
    """Read a PNG's width and height from its IHDR chunk."""
    with path.open("rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise ValueError(f"{path} is not a PNG")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def lower_attrs(element: ET.Element) -> dict[str, str]:
    """Return an element's attributes with lower-case names (the game reads them case-insensitively)."""
    return {name.lower(): value for name, value in element.attrib.items()}


def item_xml_files(folder: Path) -> Iterator[Path]:
    """Yield every XML file under folder that may hold items."""
    yield from (p for p in folder.rglob("*.xml") if "Texts" not in p.parts)


def main() -> int:
    """Run every check and print OK or the failures."""
    game = find_game_dir(sys.argv)
    dlc = game / DLC_DIR
    if not (dlc / "filelist.xml").is_file():
        sys.exit(f"Home & Harbor is not installed in {game}; this package needs it.")
    dlc_package = ET.parse(dlc / "filelist.xml").getroot()
    dlc_name = dlc_package.get("name", "")
    token = f"%ModDir:{dlc_name}%"

    # Filelist: everything inside one group that loads only with the expansion.
    filelist = ET.parse(PACKAGE_DIR / "filelist.xml").getroot()
    check(filelist.tag == "contentpackage", "filelist root is not <contentpackage>")
    check(filelist.get("name") == PACKAGE_NAME, f"package name is {filelist.get('name')}")
    check(filelist.get("corepackage") == "false", "filelist corepackage is not false")
    vanilla_package = ET.parse(game / "Content" / "ContentPackages" / "Vanilla.xml").getroot()
    check(
        filelist.get("gameversion") == vanilla_package.get("gameversion"),
        f"filelist gameversion {filelist.get('gameversion')} is not the game's {vanilla_package.get('gameversion')}",
    )
    dependencies = filelist.findall("Dependency")
    groups = filelist.findall("FileGroup")
    loose = [e.tag for e in filelist if e.tag not in ("Dependency", "FileGroup")]
    check(not loose, f"files outside the Home & Harbor group would load without the expansion: {loose}")
    check(len(dependencies) == 1 and len(groups) == 1, "expected one <Dependency> and one <FileGroup>")
    listed: list[str] = []
    if len(dependencies) == 1 and len(groups) == 1:
        dependency = dependencies[0]
        check(
            dependency.get("SteamAppIds") == dlc_package.get("steamappid"),
            f"dependency SteamAppIds {dependency.get('SteamAppIds')} is not Home & Harbor's {dlc_package.get('steamappid')}",
        )
        check(dependency.get("isoptional", "").lower() == "true", "the dependency must be optional, so the package loads without the DLC")
        conditionals = groups[0].findall("Conditional")
        check(
            len(conditionals) == 1 and conditionals[0].get("dependencies") == dependency.get("identifier"),
            "the FileGroup's <Conditional> does not name the Home & Harbor dependency",
        )
        listed = sorted(e.get("file", "").replace("%ModDir%/", "") for e in groups[0] if e.tag != "Conditional")
    check("LargeDivingSuitLocker" not in (PACKAGE_DIR / "filelist.xml").read_text(encoding="utf-8").replace(
        "LargeDivingSuitLockerDescendant", ""), "the filelist must not reference the base package")
    on_disk = sorted(
        p.relative_to(PACKAGE_DIR).as_posix() for p in PACKAGE_DIR.rglob("*") if p.is_file() and p.name != "filelist.xml"
    )
    check(listed == on_disk, f"filelist lists {listed}, package holds {on_disk}")

    # The item: a variant of the vanilla locker with the base large locker's layout.
    raw = ITEM_FILE.read_text(encoding="utf-8")
    mod_root = ET.parse(ITEM_FILE).getroot()
    check(len(list(mod_root.iter("Item"))) == 1, "the package must define exactly one item")
    item = item_by_id(mod_root, ITEM_ID)
    if item is None:
        sys.exit(f"{ITEM_ID} not found in {ITEM_FILE}")
    check(item.get("variantof") == VANILLA_LOCKER_ID, f"{ITEM_ID} is not a variant of vanilla {VANILLA_LOCKER_ID}")
    base_item = item_by_id(ET.parse(BASE_ITEM_FILE).getroot(), BASE_ITEM_ID)
    if base_item is None:
        sys.exit(f"{BASE_ITEM_ID} not found in {BASE_ITEM_FILE}")
    check(item.get("tags") == base_item.get("tags"), "tags differ from the base large locker (suits must lie down)")
    check(item.get("scale") == base_item.get("scale"), "scale differs from the base large locker")
    container, base_container = item.find("ItemContainer"), base_item.find("ItemContainer")
    if container is None or base_container is None:
        sys.exit("an <ItemContainer> is missing")
    for name in LAYOUT_ATTRS:
        check(container.get(name) == base_container.get(name), f"ItemContainer {name}: {container.get(name)} vs base {base_container.get(name)}")
    gui, base_gui = container.find("GuiFrame"), base_container.find("GuiFrame")
    check(gui is not None and base_gui is not None and gui.attrib == base_gui.attrib, "container GuiFrame differs from the base")
    powered, base_powered = item.find("Powered"), base_item.find("Powered")
    check(
        powered is not None and base_powered is not None and powered.attrib == base_powered.attrib,
        "power draw differs from the base large locker",
    )
    catalog, base_catalog = item.find("CatalogItem"), base_item.find("CatalogItem")
    check(
        catalog is not None
        and base_catalog is not None
        and ET.tostring(catalog).split() == ET.tostring(base_catalog).split(),
        "CatalogItem differs from the base large locker",
    )

    # Art: only the expansion's sheets, by its package name, rectangles inside each sheet.
    body = item.find("Sprite")
    base_body = base_item.find("Sprite")
    if body is None or base_body is None:
        sys.exit("a <Sprite> is missing")
    body_size = body.get("sourcerect", "").split(",")[2:]
    check(body_size == base_body.get("sourcerect", "").split(",")[2:], "the body is not the base locker's 248x338 footprint")
    check(raw.count(token.replace("&", "&amp;")) == raw.count("texture="), f"every texture must start with {token} (written &amp;)")
    sprites = [e for e in item if e.tag in ("Sprite", "DecorativeSprite")]
    check(len(sprites) > 1, "no DecorativeSprites")
    sizes: dict[Path, tuple[int, int]] = {}
    for sprite in sprites:
        texture = sprite.get("texture", "")
        check(texture.startswith(token + "/"), f"texture {texture} is not under {token}")
        path = dlc / texture.removeprefix(token + "/")
        if not path.is_file():
            failures.append(f"texture {texture} not found in the expansion")
            continue
        if path not in sizes:
            sizes[path] = png_size(path)
        width, height = sizes[path]
        x, y, w, h = (int(v) for v in sprite.get("sourcerect", "").split(","))
        check(
            x >= 0 and y >= 0 and w > 0 and h > 0 and x + w <= width and y + h <= height,
            f"{sprite.get('name')} sourcerect {x},{y},{w},{h} is outside {path.name} ({width}x{height})",
        )
        depth = float(sprite.get("depth", "0"))
        check(0 < depth < 1, f"{sprite.get('name')} depth {depth} is outside 0..1")

    # The expansion's own Descendant locker still exists and uses the subcategory this item copies.
    dlc_items = ET.parse(dlc / "Content" / "Items" / "Containers" / "DescendantContainers.xml").getroot()
    dlc_locker = item_by_id(dlc_items, DLC_LOCKER_ID)
    check(dlc_locker is not None, f"the expansion's {DLC_LOCKER_ID} is gone")
    if dlc_locker is not None:
        check(item.get("subcategory") == dlc_locker.get("subcategory"), "subcategory differs from the expansion's Descendant locker")

    # Catalog and resources exist in the expansion and vanilla.
    if catalog is not None:
        catalogs = ET.parse(dlc / "Content" / "Items" / "Tools" / "catalogs.xml").getroot()
        device_catalog = item_by_id(catalogs, catalog.get("catalog", ""))
        check(device_catalog is not None, f"catalog {catalog.get('catalog')} not found in the expansion")
        if device_catalog is not None:
            categories = [c.get("identifier") for c in device_catalog.iter("Category")]
            check(catalog.get("category") in categories, f"catalog category {catalog.get('category')} not found")
        materials = ET.parse(game / "Content" / "Items" / "Materials" / "materials.xml").getroot()
        for cost in catalog.findall("ResourceCost"):
            check(item_by_id(materials, cost.get("item", "")) is not None, f"ResourceCost item {cost.get('item')} is not a vanilla material")

    # Identifiers: unique across vanilla, the expansion and both packages in this repo.
    owners: list[str] = []
    for folder in (game / "Content", dlc / "Content", BASE_PACKAGE_DIR, PACKAGE_DIR):
        for path in item_xml_files(folder):
            try:
                root = ET.parse(path).getroot()
            except ET.ParseError:
                continue  # A few game files are not well-formed XML; none of them can define this item.
            owners += [str(path) for e in root.iter() if (e.get("identifier") or "").lower() == ITEM_ID]
    check(owners == [str(ITEM_FILE)], f"{ITEM_ID} is defined in {owners}")

    # Texts: the name is this package's, the description is vanilla's.
    texts = ET.parse(TEXT_FILE).getroot()
    check(texts.tag == "infotexts" and texts.get("language") == "English", "Texts/English.xml is not an English infotexts file")
    name = texts.find(f"entityname.{ITEM_ID}")
    check(name is not None and bool((name.text or "").strip()), f"entityname.{ITEM_ID} is missing")
    vanilla_texts = (game / "Content" / "Texts" / "English" / "EnglishVanilla.xml").read_text(encoding="utf-8")
    description_key = f"entitydescription.{item.get('descriptionidentifier')}"
    check(f"<{description_key}>" in vanilla_texts, f"vanilla text {description_key} is gone")
    check(
        name is None or f">{(name.text or '').strip()}<" not in vanilla_texts,
        "the name repeats a vanilla item's name",
    )

    if failures:
        print("FAILED")
        for failure in failures:
            print("FAIL", failure)
        return 1
    print("OK: Descendant package verified against", game)
    return 0


if __name__ == "__main__":
    sys.exit(main())
