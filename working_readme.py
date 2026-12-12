"""Publish holder pages and update their managed backlinks in the OOMP catalogue."""
from html import escape
from pathlib import Path
from urllib.parse import quote

from components.oobb_holder_electronic_breakout.layouts import LABELS
from components.oobb_holder_electronic_breakout.variants import FAMILIES
from working_breakout import update_section
from working_presentation import image_name


def md_text(**kwargs):
    value = kwargs.get("value", "")
    return escape(str(value)).replace("\n", " ").replace("|", "&#124;").replace("[", "&#91;").replace("]", "&#93;")


def status_text(**kwargs):
    part = kwargs["part"]
    status = part["mounting_hole_status"].replace("_", " ")
    if part["styles"]:
        return f"{len(part['styles'])} holder styles"
    if part["mounting_hole_status"] == "no_holes":
        return "No mounting holes are recorded for a screw-mounted holder."
    if part["mounting_geometry_ready"] is False:
        return f"The source marks the mounting geometry as unready. Recorded status is {status}."
    if part["mounting_hole_status"] == "not_recorded":
        return "The source has no usable mounting-hole pattern."
    return f"A usable screw pattern is pending. Recorded status is {status}."


def holder_page(**kwargs):
    part = kwargs["part"]
    folder = Path(kwargs.get("folder", "."))
    title = md_text(value=part["board_name"])
    lines = [f"# {title} holder", "", f"[OOMP board page]({part['oomp_board_url']}) · [Holder catalogue](../../README.md) · [Holder dimensions and parameters](working.yaml)", ""]
    if part.get("preview_file"):
        picture = part["preview_file"]
        caption = md_text(value=part["board_preview"]["caption"])
        lines += [f'<img src="{picture}" width="510" alt="{title} board">', "", caption, ""]
    width, height = part["board_size_mm"]
    if width is not None and height is not None:
        lines += [f"PCB envelope · {width} × {height} mm", ""]
    if not part["styles"]:
        lines.append(status_text(part=part))
        return "\n".join(lines)
    lines += ["## Holder styles", "", "Choose a holder layout for the board.", "",
              "| Preview | Holder | Layout | Files |", "| --- | --- | --- | --- |"]
    for style in part["styles"]:
        stem = style["stem"]
        family = FAMILIES[style["family"]][0]
        layout = LABELS[style["layout"]]
        preview = image_name(stem) if (folder / image_name(stem)).is_file() else stem + ".svg"
        files = f"[OpenSCAD]({stem}.scad)"
        if (folder / (stem + ".stl")).is_file():
            files += f" · [STL]({stem}.stl)"
        lines.append(f'| [<img src="{preview}" width="116" alt="{family}, {layout}">](./) | {family} | {layout} | {files} |')
    return "\n".join(lines)


def main(**kwargs):
    project_root = Path(kwargs["project_root"])
    board_repository = Path(kwargs["board_repository"])
    parts = kwargs["parts"]
    designer_url = kwargs.get("designer_url")
    live_link = f"**[Open the holder designer]({designer_url})** · " if designer_url else ""
    ready = sum(bool(part["styles"]) for part in parts)
    total = sum(len(part["styles"]) for part in parts)
    lines = ["# OOBB breakout-board holders", "",
             live_link + "[Download for offline use](standalone/index.html?raw=true) · [HTML file](standalone/index.html)", "",
             "Pick an OOMP board, enter your own dimensions and hole pattern, or load a KiCad PCB. Preview the holder and export editable SCAD or printable STL directly in your browser. For offline use, save the HTML file and open it locally.", "",
             f"{total} editable holder models for {ready} of {len(parts)} OOMP board records. The catalogue also tracks boards awaiting a usable screw pattern.", "",
             "This is an entirely AI-generated coding project. The source code is largely unreadable by humans, but usable generated files are included. It is published so others can use their own AI tools to understand, modify and regenerate the design.", "",
             "AI-generated CAD images and instructions. Errors possible.", "",
             "[Build configuration](config_breakout.yaml) · [Regeneration instructions](BUILD_HOLDERS.md)", ""]
    board_base = kwargs["board_parts_url"].rsplit("/", 1)[0]
    guides = []
    for slug, title in (("all", "All boards"), ("adafruit", "Adafruit"), ("sparkfun", "SparkFun"),
                        ("assets", "Board asset coverage")):
        if (board_repository / "navigation" / slug / "README.md").is_file():
            guides.append(f"[{title}]({board_base}/navigation/{slug}/)")
    if guides:
        lines += [" · ".join(guides), ""]
    example = next((part for part in parts if part["styles"] and part.get("preview_file")), None)
    if example:
        directory = "parts/" + quote(example["id"], safe="") + "/"
        name = md_text(value=example["board_name"])
        lines += [f'[<img src="{directory}{example["preview_file"]}" width="400" alt="{name} board">]({directory})',
                  "", f"[{name} holder layouts]({directory})", ""]
    for available, heading in ((True, "Boards with holders"), (False, "Boards awaiting usable mounting geometry")):
        lines += [f"## {heading}", "", "| Board | Holder record |", "| --- | --- |"]
        for part in parts:
            if bool(part["styles"]) != available:
                continue
            title = md_text(value=part["board_name"])
            directory = "parts/" + quote(part["id"], safe="") + "/"
            label = status_text(part=part) if available else "Mounting status"
            lines.append(f"| [{title}]({part['oomp_board_url']}) | [{label}]({directory}) |")
        lines.append("")
    for part in parts:
        folder = project_root / "parts" / part["id"]
        update_section(path=folder/"README.md", section="breakout-holder", body=holder_page(part=part, folder=folder))
        if kwargs.get("update_backlinks", True):
            label = "OOBB holder layouts and CAD" if part["styles"] else "OOBB holder status"
            backlink = f"## OOBB holder\n\n[{label}]({part['holder_url']}) · " + status_text(part=part)
            update_section(path=board_repository/"parts"/part["board_id"]/"README.md",
                           section="oobb-breakout-holder", body=backlink)
    update_section(path=project_root/"README.md", section="breakout-catalogue", body="\n".join(lines))
