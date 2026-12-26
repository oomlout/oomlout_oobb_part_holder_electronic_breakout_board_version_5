"""Editable layout choices over measured OOMP breakout records."""
import hashlib
import math
from pathlib import Path

from working_breakout import HOLDER_PREFIX, read_yaml, write_yaml
from components.oobb_holder_electronic_breakout.layouts import LAYOUTS, plan


def definition(**kwargs):
    root = Path(kwargs["project_root"])
    board_id = kwargs["board_id"]
    ident = HOLDER_PREFIX + board_id
    path = root / "config/part_details" / ident / "working.yaml"
    if not path.exists():
        record = dict(id=ident, board_id=board_id, layouts=list(LAYOUTS),
                      include_declared_wire_adapter=True, parameters={})
        write_yaml(path=path, record=record)
    record = read_yaml(path=path)
    if record["id"] != ident or record["board_id"] != board_id:
        raise ValueError(f"Mismatched board definition in {path}")
    layouts = record["layouts"]
    if not layouts or layouts[0] != "full_wrap" or not set(layouts) <= set(LAYOUTS) or len(set(layouts)) != len(layouts):
        raise ValueError(f"Choose distinct layouts starting with full_wrap in {path}")
    if not isinstance(record["include_declared_wire_adapter"],bool):
        raise ValueError(f"Expected a boolean for the adapter choice in {path}")
    for key, value in record["parameters"].items():
        if key not in ("breakout_pcb_width_extra", "breakout_pcb_height_extra", "mounting_lift", "depth"):
            raise ValueError(f"Board measurements must come from OOMP. Check {key} in {path}")
        minimum = {"mounting_lift":1, "depth":2}.get(key,0)
        if type(value) not in (float,int) or not math.isfinite(value) or value < minimum:
            raise ValueError(f"Invalid {key} in {path}")
        if key=="depth" and value>30 or key=="mounting_lift" and value>47:
            raise ValueError(f"Outside the designer range for {key} in {path}")
    return record


def evidence(**kwargs):
    board = kwargs["board"]
    root = Path(kwargs["board_repository"])
    board_id = kwargs["board_id"]
    result = {}
    research = board.get("mounting_research") or {}
    if research:
        path = (root / research["research_file"]).resolve()
        if not path.is_relative_to((root/"parts"/board_id).resolve()):
            raise ValueError(f"Unexpected evidence path for {board_id}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != research["record_sha256"]:
            raise ValueError(f"Outdated mounting evidence for {board_id}")
        result["source"] = path.relative_to(root/"parts"/board_id).as_posix()
        result["sha256"] = research["record_sha256"]
    holes = []
    for point in board.get("mounting_hole_details") or []:
        if not isinstance(point, dict) or not {"diameter_mm","x_mm","y_mm"} <= point.keys():
            continue
        holes.append(dict(x_mm=point["x_mm"],y_mm=point["y_mm"],diameter_mm=point["diameter_mm"]))
    if holes:
        result["drills"] = holes
    return result


def populate_breakouts(**kwargs):
    from components.oobb_holder_electronic_breakout.variants import FAMILIES, details_for
    from working_breakout import GENERATOR, HOLDER_PREFIX, read_yaml, write_yaml

    project_root = Path(kwargs["project_root"])
    board_repository = Path(kwargs["board_repository"])
    import json
    source_directory = board_repository / "parts"
    preview_file = board_repository / "catalogue" / "board_previews.json"
    previews = json.loads(preview_file.read_text(encoding="utf-8")) if preview_file.is_file() else {}
    records = []
    for board_file in sorted(source_directory.glob("*/working.yaml")):
        board = read_yaml(path=board_file)
        if board.get("taxonomy_2") != "breakout":
            continue
        board_id = board_file.parent.name
        holder_id = HOLDER_PREFIX + board_id
        choices = definition(project_root=project_root, board_id=board_id)
        styles = []
        for detail in details_for(board):
            family = detail.get("oobb_name")
            if family not in FAMILIES:
                continue
            if detail["mounting_layout"] not in choices["layouts"]:
                continue
            if family == "mounting_plate_oobb" and not choices["include_declared_wire_adapter"]:
                continue
            # Carry geometry overrides from legacy records as well as the typed drill pattern.
            parameters = dict(board.get("kwargs") or {})
            parameters.update(detail)
            # The primitive has already converted board_size and typed drills to centred points.
            parameters.pop("board_size", None)
            for key in list(parameters):
                if key.startswith(("taxonomy_", "type_", "webpage_", "part_number_")) or key in (
                    "oobb_name", "oobb_details", "scad_output", "manufacturer", "breakout_description",
                    "mounting_hole_details",
                ):
                    parameters.pop(key)
            parameters["wire_adapter"] = family == "mounting_plate_oobb"
            parameters.update(choices["parameters"])
            plan(**parameters)
            style = {}
            style["family"] = family
            style["layout"] = detail["mounting_layout"]
            style["stem"] = detail.get("scad_output") or FAMILIES[family][1]
            style["parameters"] = parameters
            styles.append(style)

        record = {}
        record["generator"] = GENERATOR
        record["id"] = holder_id
        record["board_id"] = board_id
        record["board_name"] = board.get("name_readable") or board.get("name_proper") or board_id
        record["board_size_mm"] = board.get("board_size") or [
            board.get("breakout_pcb_width"), board.get("breakout_pcb_height"),
        ]
        record["mounting_hole_status"] = board.get("mounting_hole_status") or "not_recorded"
        record["mounting_geometry_ready"] = board.get("mounting_geometry_ready")
        preview = previews.get(board_id)
        if preview:
            picture = (board_repository / preview["file"]).resolve()
            if not picture.is_relative_to(board_repository) or picture.suffix.lower() not in (".webp", ".png", ".jpg", ".jpeg", ".svg"):
                raise ValueError(f"Invalid board preview for {board_id}")
            if picture.is_file():
                record["board_preview"] = preview
        if "board_preview" not in record:
            for relative in ("board/board.webp", "working_svg.svg"):
                picture = board_file.parent / relative
                if picture.is_file():
                    record["board_preview"] = {"file": picture.relative_to(board_repository).as_posix(),
                                               "caption": "Board view from the OOMP catalogue."}
                    break
        record["mounting_evidence"] = evidence(board=board, board_repository=board_repository, board_id=board_id)
        record["styles"] = styles
        records.append(record)

    if not records:
        raise ValueError(f"No OOMP breakout records found in {source_directory}")
    for record in records:
        path = project_root / "parts_source" / record["id"] / "working.yaml"
        write_yaml(path=path, record=record)
    return [record["id"] for record in records]


def main(**kwargs):
    from working_breakout import settings
    return populate_breakouts(**settings(**kwargs))


if __name__ == "__main__":
    main()
