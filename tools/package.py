"""Create a reproducible Factorio release ZIP using the Python standard library."""

import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "worm-babah"


def main():
    info = json.loads((MOD / "info.json").read_text(encoding="utf-8"))
    name = f"{info['name']}_{info['version']}"
    output = ROOT / "dist" / f"{name}.zip"
    output.parent.mkdir(exist_ok=True)
    files = [
        "info.json", "data-final-fixes.lua", "thumbnail.png",
        "graphics/crawl.png", "graphics/corpse.png",
        "locale/ru/worm-babah.cfg", "locale/en/worm-babah.cfg",
    ]
    with NamedTemporaryFile(dir=output.parent, delete=False) as tmp:
        temporary = Path(tmp.name)
    try:
        with ZipFile(temporary, "w") as archive:
            for path in sorted(files):
                entry = ZipInfo(f"{name}/{path}")
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, (MOD / path).read_bytes(), ZIP_DEFLATED)
        temporary.replace(output)
    finally:
        if temporary.exists():
            temporary.unlink()
    print(output)


if __name__ == "__main__":
    main()
