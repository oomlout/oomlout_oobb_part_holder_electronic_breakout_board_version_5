from pathlib import Path


def manual_part(option, index):
    from webserver.config_app import TAXONOMY_FIELD_COUNT, taxonomy_key
    from webserver.services.taxonomy_builder import slugify

    part = dict(option)
    keys = [taxonomy_key(level) for level in range(1, TAXONOMY_FIELD_COUNT + 1)]
    # Taxonomy segments become folder names in write_extras.
    for key in keys:
        if part.get(key):
            part[key] = slugify(part[key])

    if not any(part.get(key) for key in keys):
        if part.get("type_name") == "hole_cover":
            segments = ["oobb", "part", "hole_cover"]
            for field in ("diameter", "depth", "hole_top_diameter"):
                if part.get(field) is not None:
                    segments.append(f"{slugify(part[field])}_mm_{field}")
        else:
            segments = ["manual", f"entry_{index}"]
        part.update(zip(keys, segments))

    if part.get("type_name") == "hole_cover":
        part.setdefault("oobb_type", "hole_cover")
    return part


def main(**kwargs):
    from webserver.services.source_writer import load_manual_options
    from oomp_populate_helper import write_extras

    parts = []
    parts.append({
        "width": 3,
        "height": 5,
        "depth": 27,
        "oobb_type": "shortener_inline",
        "taxonomy_1": "oobb",
        "taxonomy_2": "part",
        "taxonomy_3": "holder",
        "taxonomy_4": "electronic",
        "taxonomy_5": "wire",
        "taxonomy_6": "shortener_inline_oobb_type",
    })
    options = load_manual_options(Path("working_manual.yaml"))
    parts.extend(manual_part(option, index) for index, option in enumerate(options, start=1))

    for part in parts:
        if part.get("oobb_type"):
            details = {"run_scad": True, "run_solidcraft": False}
            details.update({key: value for key, value in part.items() if key != "oobb_details"})
            details.update(part.get("oobb_details", {}))
            part["oobb_details"] = details

    import working_oomp_populate_extra_detail
    working_oomp_populate_extra_detail.main(extras=parts)
    write_extras(parts)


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
        styles = []
        for detail in details_for(board):
            family = detail.get("oobb_name")
            if family not in FAMILIES:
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
        record["styles"] = styles
        records.append(record)

    if not records:
        raise ValueError(f"No OOMP breakout records found in {source_directory}")
    for record in records:
        path = project_root / "parts_source" / record["id"] / "working.yaml"
        write_yaml(path=path, record=record)
    return [record["id"] for record in records]

if __name__ == "__main__":
    main()
