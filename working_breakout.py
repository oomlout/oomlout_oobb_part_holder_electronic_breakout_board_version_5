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
    body = kwargs["body"].strip()
    start = f"<!-- {section}:start -->"
    end = f"<!-- {section}:end -->"
    original = path.read_bytes().decode("utf-8") if path.exists() else ""
    newline = "\r\n" if "\r\n" in original else "\n"
    block = (start + "\n" + body + "\n" + end).replace("\n", newline)
    if start in original or end in original:
        if original.count(start) != 1 or original.count(end) != 1 or original.index(start) > original.index(end):
            raise ValueError(f"Unpaired README markers in {path}")
        updated = original[:original.index(start)] + block + original[original.index(end)+len(end):]
    else:
        separator = "" if not original else newline if original.endswith(newline) else newline*2
        updated = original + separator + block + newline
    write_bytes(path=path, content=updated.encode("utf-8"))
