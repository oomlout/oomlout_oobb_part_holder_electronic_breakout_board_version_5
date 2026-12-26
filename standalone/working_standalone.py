"""Package the holder designer as a single offline HTML document."""
import base64
import json
from pathlib import Path

from working_breakout import GENERATOR, PROJECT, read_yaml, write_bytes

HERE = Path(__file__).resolve().parent


def catalogue_entry(**kwargs):
    part = kwargs["part"]
    params = part["styles"][0]["parameters"] if part["styles"] else {}
    points = params.get("mounting_holes", [])
    sizes = params.get("mounting_hole_radius_names") or [params.get("mounting_hole_radius_name", "m3")] * len(points)
    holes = []
    for (x, y), name in zip(points, sizes, strict=True):
        holes.append([x, y, float(name[1:].replace("_", "."))])
    width, height = part["board_size_mm"]
    evidence = part.get("mounting_evidence") or {}
    styles = []
    for style in part["styles"]:
        styles.append(dict(stem=style["stem"],layout=style["layout"],wire=style["parameters"]["wire_adapter"]))
    board_url = part.get("oomp_board_url", "")
    evidence_url = board_url
    if board_url and evidence.get("source"):
        evidence_url = board_url.replace("/tree/main/", "/blob/main/") + "/" + evidence["source"]
    return {
        "id": part["board_id"],
        "name": part["board_name"].removeprefix("Electronic Breakout "),
        "size": [params.get("breakout_pcb_width", width), params.get("breakout_pcb_height", height)],
        "status": part["mounting_hole_status"],
        "holes": holes,
        "styles": styles,
        "evidence": evidence_url,
        "holder": part.get("holder_url",""),
        "options": {key: params[key] for key in (
            "breakout_pcb_width_extra", "breakout_pcb_height_extra", "shift_wire_hole_x",
            "shift_wire_hole_y", "mounting_lift", "depth") if key in params},
    }


def main(**kwargs):
    project_root = Path(kwargs.get("project_root", PROJECT))
    parts = kwargs.get("parts")
    if parts is None:
        parts = []
        for path in sorted(project_root.glob("parts/oobb_part_holder_*/working.yaml")):
            part = read_yaml(path=path)
            if part.get("generator") == GENERATOR:
                parts.append(part)
    if not parts:
        raise ValueError("Run action_make_all.py to populate the holder catalogue first.")
    boards = []
    for part in sorted(parts, key=lambda p: p["board_id"]):
        boards.append(catalogue_entry(part=part))
    template = (HERE / "designer.html.in").read_text(encoding="utf-8")
    for asset in ("style.css", "geometry.js", "kicad.js", "preview.js", "app.js",
                  "vendor/manifold.js", "vendor/LICENSE"):
        template = template.replace("{{" + asset + "}}", (HERE / asset).read_text(encoding="utf-8"))
    binary = base64.b64encode((HERE / "vendor/manifold.wasm").read_bytes()).decode("ascii")
    data = json.dumps(boards, separators=(",", ":"), allow_nan=False).replace("<", r"\u003c")
    html = template.replace("{{wasm}}", binary).replace("{{boards}}", data)
    output = project_root / "standalone" / "index.html"
    write_bytes(path=output, content=html.encode("utf-8"))
    return output


if __name__ == "__main__":
    print(main())
