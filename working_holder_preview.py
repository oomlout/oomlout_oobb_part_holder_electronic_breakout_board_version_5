"""Lightweight top views of the PCB envelope and its OOBB mounting plate."""
from html import escape
from pathlib import Path

from components.oobb_holder_electronic_breakout.geometry import normalize_kwargs
from components.oobb_holder_electronic_breakout.layouts import PITCH, plan, supports

from working_breakout import write_bytes


def circle(**kwargs):
    x = kwargs.get("x", 0)
    y = kwargs.get("y", 0)
    radius = kwargs.get("radius", 1)
    fill = kwargs.get("fill", "#fff")
    return f'<circle cx="{x:g}" cy="{y:g}" r="{radius:g}" fill="{fill}"/>'


def draw_style(**kwargs):
    style = kwargs["style"]
    board_name = kwargs["board_name"]
    margin = kwargs.get("margin", 3)
    params = normalize_kwargs(style["parameters"])
    layout = plan(**params)
    left, right, bottom, top = layout["bounds_mm"]
    width, height = right-left, top-bottom
    pcb_width, pcb_height = layout["pcb_mm"]
    title = escape(board_name + " / " + layout["label"])
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{left-margin:g} {-top-margin:g} {width+2*margin:g} {height+2*margin:g}" role="img">',
        f'<title>{title}</title>',
        '<g transform="scale(1,-1)">',
        f'<rect x="{left:g}" y="{bottom:g}" width="{width:g}" height="{height:g}" rx="7" fill="#168486"/>',
        f'<rect x="{-pcb_width/2:g}" y="{-pcb_height/2:g}" width="{pcb_width:g}" height="{pcb_height:g}" fill="#105952" stroke="#a7ded3" stroke-width=".45" stroke-dasharray="1.4 .8"/>',
    ]
    for x, y in layout["m6_centres_mm"]:
        lines.append(circle(x=x, y=y, radius=3.25))
    for x, y in layout["m3_centres_mm"]:
        lines.append(circle(x=x, y=y, radius=1.6))
    for x, y, radius in supports(params):
        lines.append(circle(x=x, y=y, radius=radius, fill="#efc566"))
        lines.append(circle(x=x, y=y, radius=(radius-.75)/2, fill="#315453"))
    for x, y, rotated in layout["adapter_positions"]:
        lines.append(circle(x=x+params.get("shift_wire_hole_x", 0),
                            y=y+params.get("shift_wire_hole_y", 0), radius=6))
        for dx in (-PITCH/2, PITCH/2):
            for dy in (-PITCH, PITCH):
                u, v = (-dy, dx) if rotated else (dx, dy)
                lines.append(circle(x=x+u, y=y+v, radius=1.6))
    lines.append("</g></svg>")
    return "\n".join(lines) + "\n"


def main(**kwargs):
    project_root = Path(kwargs["project_root"])
    parts = kwargs["parts"]
    board_repository = Path(kwargs["board_repository"])
    for part in parts:
        if part.get("board_preview"):
            photo = board_repository / part["board_preview"]["file"]
            path = project_root / "parts" / part["id"] / part["preview_file"]
            write_bytes(path=path, content=photo.read_bytes())
        for style in part["styles"]:
            path = project_root / "parts" / part["id"] / (style["stem"] + ".svg")
            view = draw_style(style=style, board_name=part["board_name"])
            write_bytes(path=path, content=view.encode("utf-8"))
