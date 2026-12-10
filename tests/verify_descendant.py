"""Check the "Large Diving Suit Locker - Descendant" add-on package against the installed game and expansion.

Fails if an XML file does not parse, the filelist does not load exactly the package's files inside a group that
needs Home & Harbor, a texture is not the expansion's (or its %ModDir:...% name is not the expansion's package name),
a sprite rectangle lies outside its PNG, an identifier is not unique, an item's footprint, container layout, power or
catalog entry drift from its counterpart in the base package, or a text it names is missing.
Items: the Descendant large diving suit locker and the Descendant large oxygen tank shelf.

Usage: python -I -B tests/verify_descendant.py [<Barotrauma install dir>]
The install folder defaults to BAROTRAUMA_DIR, then the standard Steam folders. Needs Home & Harbor installed.
"""

import os
import struct
import sys
import xml.etree.ElementTree as ET
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import NamedTuple

REPO_DIR = Path(__file__).resolve().parent.parent
PACKAGE_DIR = REPO_DIR / "LargeDivingSuitLockerDescendant"
PACKAGE_NAME = "Large Diving Suit Locker - Descendant"
TEXT_FILE = PACKAGE_DIR / "Texts" / "English.xml"
BASE_PACKAGE_DIR = REPO_DIR / "LargeDivingSuitLocker"
DLC_DIR = Path("DLC") / "Home & Harbor"
DLC_LOCKER_ID = "descendantdivingsuitlocker"


class ItemSpec(NamedTuple):
    """One add-on item and the base-package item it copies its layout, power and catalog entry from."""

    file: Path
    identifier: str
    base_file: Path
    base_identifier: str
    variant_of: str


ITEMS = (
    ItemSpec(
        PACKAGE_DIR / "Items" / "descendantlargedivingsuitlocker.xml",
        "ldsl_descendantlargedivingsuitlocker",
        BASE_PACKAGE_DIR / "Items" / "largedivingsuitlocker.xml",
        "ldsl_largedivingsuitlocker",
        "divingsuitlocker",
    ),
    ItemSpec(
        PACKAGE_DIR / "Items" / "descendantlargeoxygentankshelf.xml",
        "ldsl_descendantlargeoxygentankshelf",
        BASE_PACKAGE_DIR / "Items" / "largeoxygentankshelf.xml",
        "ldsl_largeoxygentankshelf",
        "oxygentankshelf2",
    ),
)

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


def check_item(
    spec: ItemSpec,
    game: Path,
    dlc: Path,
    token: str,
    sizes: dict[Path, tuple[int, int]],
    texts: ET.Element,
    vanilla_texts: str,
    dlc_locker: ET.Element | None,
    catalogs: ET.Element,
    materials: ET.Element,
    containers: ET.Element,
) -> None:
    """Check one add-on item: variant, layout, power and catalog against the base package, art, subcategory, texts."""
    raw = spec.file.read_text(encoding="utf-8")
    mod_root = ET.parse(spec.file).getroot()
    check(len(list(mod_root.iter("Item"))) == 1, f"{spec.file.name} must define exactly one item")
    item = item_by_id(mod_root, spec.identifier)
    base_item = item_by_id(ET.parse(spec.base_file).getroot(), spec.base_identifier)
    if item is None or base_item is None:
        failures.append(f"{spec.identifier} or its base {spec.base_identifier} not found")
        return
    check(item.get("variantof") == spec.variant_of, f"{spec.identifier} is not a variant of vanilla {spec.variant_of}")
    check(item.get("variantof") == base_item.get("variantof"), f"{spec.identifier} and its base item have different variantof")
    # Refill and accepted items are inherited from the vanilla item; declaring any here could add a second refill.
    for tag in ("StatusEffect", "Vent", "Containable"):
        check(item.find(f".//{tag}") is None, f"{spec.identifier} declares a <{tag}>; it must inherit the vanilla item's")
    check(item.get("tags") == base_item.get("tags"), f"{spec.identifier} tags differ from the base item")
    check(item.get("scale") == base_item.get("scale"), f"{spec.identifier} scale differs from the base item")
    check(
        item.get("descriptionidentifier") == base_item.get("descriptionidentifier"),
        f"{spec.identifier} description differs from the base item",
    )

    # Layout, power and catalog: the same as the base package's item, attribute for attribute.
    container, base_container = item.find("ItemContainer"), base_item.find("ItemContainer")
    if container is None or base_container is None:
        failures.append(f"{spec.identifier}: an <ItemContainer> is missing")
        return
    check(
        lower_attrs(container) == lower_attrs(base_container),
        f"{spec.identifier} ItemContainer {container.attrib} vs base {base_container.attrib}",
    )
    children = [(e.tag, lower_attrs(e)) for e in container]
    base_children = [(e.tag, lower_attrs(e)) for e in base_container]
    check(children == base_children, f"{spec.identifier} container GuiFrame or slot icons differ from the base item")
    for tag in ("Powered", "CatalogItem"):
        element, base_element = item.find(tag), base_item.find(tag)
        check(
            element is not None
            and base_element is not None
            and ET.tostring(element).split() == ET.tostring(base_element).split(),
            f"{spec.identifier} <{tag}> differs from the base item",
        )
    catalog = item.find("CatalogItem")
    if catalog is not None:
        device_catalog = item_by_id(catalogs, catalog.get("catalog", ""))
        check(device_catalog is not None, f"catalog {catalog.get('catalog')} not found in the expansion")
        if device_catalog is not None:
            categories = [c.get("identifier") for c in device_catalog.iter("Category")]
            check(catalog.get("category") in categories, f"catalog category {catalog.get('category')} not found")
        for cost in catalog.findall("ResourceCost"):
            check(item_by_id(materials, cost.get("item", "")) is not None, f"ResourceCost item {cost.get('item')} is not a vanilla material")

    # Art: only the expansion's sheets, by its package name, rectangles inside each sheet, base footprint.
    body, base_body = item.find("Sprite"), base_item.find("Sprite")
    if body is None or base_body is None:
        failures.append(f"{spec.identifier}: a <Sprite> is missing")
        return
    check(
        body.get("sourcerect", "").split(",")[2:] == base_body.get("sourcerect", "").split(",")[2:],
        f"{spec.identifier} body is not the base item's footprint",
    )
    sprites = [e for e in item if e.tag in ("Sprite", "DecorativeSprite")]
    check(len(sprites) > 1, f"{spec.identifier} has no DecorativeSprites")
    check(
        raw.count(token.replace("&", "&amp;") + "/") == len(sprites),
        f"{spec.identifier}: every sprite texture must start with {token} (written &amp;)",
    )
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
            f"{spec.identifier} {sprite.get('name')} sourcerect {x},{y},{w},{h} is outside {path.name} ({width}x{height})",
        )
        depth = float(sprite.get("depth", "0"))
        check(0 < depth < 1, f"{spec.identifier} {sprite.get('name')} depth {depth} is outside 0..1")
    for element in item.iter():
        texture = element.get("texture")
        if texture is not None and element.tag not in ("Sprite", "DecorativeSprite"):
            check((game / texture).is_file(), f"texture {texture} not found in the game folder")
    if dlc_locker is not None:
        check(item.get("subcategory") == dlc_locker.get("subcategory"), f"{spec.identifier} subcategory differs from the expansion's Descendant locker")

    # Texts: the name is this package's and not a vanilla name, the description is vanilla's. A variant keeps the
    # base's nameidentifier unless it sets its own, so resolve the key the game will actually read.
    vanilla_base = item_by_id(containers, spec.variant_of)
    check(vanilla_base is not None, f"vanilla {spec.variant_of} is gone")
    key = next(
        (s.get("nameidentifier") for s in (item, vanilla_base) if s is not None and s.get("nameidentifier")),
        item.get("identifier"),
    )
    check(key == spec.identifier, f"{spec.identifier} is named by entityname.{key}, not its own text")
    name = texts.find(f"entityname.{spec.identifier}")
    check(name is not None and bool((name.text or "").strip()), f"entityname.{spec.identifier} is missing")
    check(
        name is None or f">{(name.text or '').strip()}<" not in vanilla_texts,
        f"{spec.identifier}'s name repeats a vanilla item's name",
    )
    description_key = f"entitydescription.{item.get('descriptionidentifier')}"
    check(f"<{description_key}>" in vanilla_texts, f"vanilla text {description_key} is gone")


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

    texts = ET.parse(TEXT_FILE).getroot()
    check(texts.tag == "infotexts" and texts.get("language") == "English", "Texts/English.xml is not an English infotexts file")
    vanilla_texts = (game / "Content" / "Texts" / "English" / "EnglishVanilla.xml").read_text(encoding="utf-8")
    dlc_items = ET.parse(dlc / "Content" / "Items" / "Containers" / "DescendantContainers.xml").getroot()
    dlc_locker = item_by_id(dlc_items, DLC_LOCKER_ID)
    check(dlc_locker is not None, f"the expansion's {DLC_LOCKER_ID} is gone")
    catalogs = ET.parse(dlc / "Content" / "Items" / "Tools" / "catalogs.xml").getroot()
    materials = ET.parse(game / "Content" / "Items" / "Materials" / "materials.xml").getroot()
    containers = ET.parse(game / "Content" / "Items" / "Containers" / "containers.xml").getroot()
    owners: dict[str, list[str]] = {spec.identifier: [] for spec in ITEMS}
    for folder in (game / "Content", dlc / "Content", BASE_PACKAGE_DIR, PACKAGE_DIR):
        for path in item_xml_files(folder):
            try:
                root = ET.parse(path).getroot()
            except ET.ParseError:
                continue  # A game file that is not well-formed XML cannot define these items.
            for element in root.iter():
                identifier = (element.get("identifier") or "").lower()
                if identifier in owners:
                    owners[identifier].append(str(path))
    sizes: dict[Path, tuple[int, int]] = {}
    for spec in ITEMS:
        check_item(spec, game, dlc, token, sizes, texts, vanilla_texts, dlc_locker, catalogs, materials, containers)
        check(owners[spec.identifier] == [str(spec.file)], f"{spec.identifier} is defined in {owners[spec.identifier]}")

    if failures:
        print("FAILED")
        for failure in failures:
            print("FAIL", failure)
        return 1
    print("OK: Descendant package verified against", game)
    return 0


if __name__ == "__main__":
    sys.exit(main())
