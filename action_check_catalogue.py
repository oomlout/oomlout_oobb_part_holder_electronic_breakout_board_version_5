"""Verify holder documentation, published meshes and saved Bambu slice reports."""
from hashlib import sha256
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from action_generate_readmes import checked_parts
from working_breakout import settings, read_yaml


def verify_prints(**kwargs):
    root = kwargs["project_root"]
    folder = kwargs["folder"]
    expected = kwargs["expected"]
    index = read_yaml(path=folder / "plates.yaml")
    slices = {s["file"]: s for s in index["slice_validation"]}
    actual = []
    for project in index["files"]:
        file = folder / project["file"]
        report = slices[file.name]
        digest = sha256(file.read_bytes()).hexdigest()
        if digest != project["sha256"] or digest != report["sha256"]:
            raise ValueError(f"Print project or slice report changed for {file}")
        for plate, result in zip(project["plates"], report["plates"], strict=True):
            if (plate["plate"] != result["plate"] or result["objects"] != 1 or
                    result["gcode_bytes"] <= 0 or result["warnings"]):
                raise ValueError(f"Check plate {plate['plate']} in {file}")
            source, = plate["source_stls"]
            if [sha256((root / source).read_bytes()).hexdigest()] != plate["source_sha256"]:
                raise ValueError(f"Mesh changed for {source}")
            actual.append(source)
    if sorted(actual) != sorted(expected) or len(actual) != index["total_plates"]:
        raise ValueError(f"Unexpected plate list for {folder}")
    return len(index["files"])


def check_links(**kwargs):
    page = kwargs["page"]
    count = 0
    for target in re.findall(r'(?:\]\(|(?:src|href)=")([^)"]+)', page.read_text(encoding="utf-8")):
        url = urlsplit(target)
        if url.scheme or not url.path:
            continue
        if not (page.parent / unquote(url.path)).exists():
            raise FileNotFoundError(f"{page} links to {target}")
        count += 1
    return count


def main(**kwargs):
    config = settings(**kwargs)
    root = config["project_root"]
    parts = checked_parts(**config)
    expected = []
    files = 0
    links = 0
    for part in parts:
        folder = root / "parts" / part["id"]
        styles = []
        for style in part["styles"]:
            stem = style["stem"]
            for suffix in (".scad", ".svg", ".stl"):
                path = folder / (stem + suffix)
                if not path.stat().st_size:
                    raise ValueError(f"Empty {path}")
            styles.append(path.relative_to(root).as_posix())
        if styles:
            files += verify_prints(project_root=root, folder=folder, expected=styles)
            expected.extend(styles)
        for name in ("README.md", "README_AI.md"):
            links += check_links(page=folder / name)
    files += verify_prints(project_root=root, folder=root / "output/main", expected=expected)
    for name in ("README.md", "README_AI.md", "BUILD_HOLDERS.md", "output/main/README.md"):
        links += check_links(page=root / name)
    print(f"Checked {len(parts)} boards, {len(expected)} layouts, {files} sliced projects and {links} local links.")


if __name__ == "__main__":
    main()
