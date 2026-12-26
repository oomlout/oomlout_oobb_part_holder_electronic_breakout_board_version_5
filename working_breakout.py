"""Shared file and configuration operations for the breakout-holder build."""
import os
from pathlib import Path
import tempfile

import yaml


PROJECT = Path(__file__).resolve().parent
HOLDER_PREFIX = "oobb_part_holder_"
GENERATOR = "oobb_holder_electronic_breakout"


def settings(**kwargs):
    project_root = Path(kwargs.get("project_root", PROJECT)).resolve()
    config_file = Path(kwargs.get("config_file", project_root / "config_breakout.yaml")).resolve()
    board_override = kwargs.get("board_repository") or os.environ.get("OOMP_BREAKOUT_REPO")
    config = read_yaml(path=config_file)
    if board_override:
        board_repository = Path(board_override).expanduser().resolve()
    else:
        board_repository = (config_file.parent / config["board_repository"]).resolve()
    if board_repository == project_root:
        raise ValueError("Choose a separate OOMP board repository")
    return {
        "project_root": project_root,
        "board_repository": board_repository,
        "board_parts_url": config["board_parts_url"].rstrip("/"),
        "holder_parts_url": config["holder_parts_url"].rstrip("/"),
        "designer_url": config.get("designer_url"),
    }


def read_yaml(**kwargs):
    path = Path(kwargs["path"])
    with path.open("rb") as stream:
        data = yaml.load(stream, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
    if not isinstance(data, dict):
        raise ValueError(f"Expected a YAML mapping in {path}")
    return data


def write_bytes(**kwargs):
    path = Path(kwargs["path"])
    content = kwargs["content"]
    if path.is_file() and path.read_bytes() == content:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(content)
            stream.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def write_yaml(**kwargs):
    path = Path(kwargs["path"])
    record = kwargs["record"]
    content = yaml.safe_dump(record, sort_keys=False, allow_unicode=True, width=110)
    write_bytes(path=path, content=content.encode("utf-8"))


def update_section(**kwargs):
    path = Path(kwargs["path"])
    section = kwargs["section"]
    body = kwargs.get("body", "").strip()
    remove = kwargs.get("remove", False)
    start = f"<!-- {section}:start -->"
    end = f"<!-- {section}:end -->"
    original = path.read_bytes().decode("utf-8") if path.exists() else ""
    newline = "\r\n" if "\r\n" in original else "\n"
    block = (start + "\n" + body + "\n" + end).replace("\n", newline)
    if start in original or end in original:
        if original.count(start) != 1 or original.count(end) != 1 or original.index(start) > original.index(end):
            raise ValueError(f"Unpaired README markers in {path}")
        before = original[:original.index(start)]
        after = original[original.index(end) + len(end):]
        if remove:
            if not before.strip() and not after.strip():
                path.unlink()
                return
            updated = before + after.removeprefix(newline)
        else:
            updated = before + block + after
    elif remove:
        return
    else:
        separator = "" if not original else newline if original.endswith(newline) else newline*2
        updated = original + separator + block + newline
    write_bytes(path=path, content=updated.encode("utf-8"))


def prune_outputs(**kwargs):
    """Retire only files owned by this generator after publishing the current catalogue."""
    from components.oobb_holder_electronic_breakout.layouts import LAYOUTS
    from components.oobb_holder_electronic_breakout.variants import FAMILIES

    project_root = Path(kwargs["project_root"])
    board_repository = Path(kwargs["board_repository"])
    parts = kwargs["parts"]
    active = {part["id"]: part for part in parts}
    reserved_stems = set()
    for _, base in FAMILIES.values():
        for layout in LAYOUTS:
            reserved_stems.add(base if layout == "full_wrap" else base + "_" + layout)

    for source in (project_root / "parts_source").glob(HOLDER_PREFIX + "*/working.yaml"):
        holder_id = source.parent.name
        part = active.get(holder_id)
        if part is None:
            old = read_yaml(path=source)
            if old.get("generator") != GENERATOR or old.get("id") != holder_id:
                continue
            if HOLDER_PREFIX + old["board_id"] != holder_id:
                continue
        folder = project_root / "parts" / holder_id
        current_preview = part.get("preview_file") if part else None
        for extension in (".webp", ".png", ".jpg", ".jpeg", ".svg"):
            name = "board-view" + extension
            if name != current_preview:
                (folder / name).unlink(missing_ok=True)
        keep = {style["stem"] for style in part["styles"]} if part else set()
        for stem in reserved_stems - keep:
            for extension in (".scad", ".svg", ".stl"):
                (folder / (stem + extension)).unlink(missing_ok=True)
            from working_presentation import image_name
            (folder / image_name(stem)).unlink(missing_ok=True)
        if part is None:
            board_page = board_repository / "parts" / old["board_id"] / "README.md"
            update_section(path=board_page, section="oobb-breakout-holder", remove=True)
            update_section(path=folder / "README.md", section="breakout-holder", remove=True)
            update_section(path=folder / "README_AI.md", section="holder-inputs", remove=True)
            materialized = folder / "working.yaml"
            if materialized.exists() and read_yaml(path=materialized).get("generator") == GENERATOR:
                materialized.unlink()
            source.unlink()
            for directory in (folder, source.parent):
                if directory.is_dir() and not any(directory.iterdir()):
                    directory.rmdir()
