"""Add alternative building names for existing atlas rectangles."""

import json
from pathlib import Path

dev = Path(__file__).parent
p = dev.parent / "Ledger.atlas"
aliases = json.loads((dev / "aliases.json").read_text())
atlas = p.read_text().split("BuildingIcons/National Economic Report\n")[0]
for name, src in aliases.items():
    rect = atlas.split("\n" + src + "\n")[1].splitlines()[:6]
    assert rect[-1].strip() == "index: -1"
    atlas += "BuildingIcons/" + name + "\n" + "\n".join(rect) + "\n"
p.write_text(atlas)
