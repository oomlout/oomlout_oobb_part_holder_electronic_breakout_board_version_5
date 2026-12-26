"""Publish holder pages and update their managed backlinks in the OOMP catalogue."""
from html import escape
from pathlib import Path
from urllib.parse import quote

from working_breakout import update_section
import working_mounting as mounting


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
    designer_url = kwargs.get("designer_url")
    from components.oobb_holder_electronic_breakout.layouts import LABELS
    from components.oobb_holder_electronic_breakout.variants import FAMILIES
    from working_presentation import image_name

    title = md_text(value=part["board_name"])
    lines = [f"# {title} holder", "", f"[OOMP board page]({part['oomp_board_url']}) · [Holder catalogue](../../README.md) · [Holder dimensions and parameters](working.yaml)", ""]
    lines += [mounting.evidence(part=part), ""]
    if designer_url:
        lines += [f"[Open this board in the designer]({mounting.designer(part=part, designer_url=designer_url)})", ""]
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
    if part["mounting_hole_status"] == "not_recorded":
        lines += ["The source lists screw positions without a verification status. Measure your board before printing.", ""]
    lines += ["## Holder styles", "", "Print one layout. Each plate is a complete holder.", ""]
    if (folder / "working.3mf").is_file():
        lines += ["[Download all layouts as separate plates in one 3MF](working.3mf)", ""]
    lines += [
              "| Preview | Holder | Layout | Files |", "| --- | --- | --- | --- |"]
    for style in part["styles"]:
        stem = style["stem"]
        family = FAMILIES[style["family"]][0]
        layout = LABELS[style["layout"]]
        preview = image_name(stem) if (folder / image_name(stem)).is_file() else stem + ".svg"
        files = f"[OpenSCAD]({stem}.scad)"
        if (folder / (stem + ".stl")).is_file():
            files += f" · [STL]({stem}.stl)"
        if (folder / (stem + ".svg")).is_file():
            files += f" · [Drawing]({stem}.svg)"
        if designer_url:
            url = mounting.designer(part=part, style=style, designer_url=designer_url)
            files += f" · [Designer]({url})"
        lines.append(f'| [<img src="{preview}" width="116" alt="{family}, {layout}">](./) | {family} | {layout} | {files} |')
    lines += ["", *mounting.instructions(part=part)]
    return "\n".join(lines)


def catalogue_intro(**kwargs):
    project_root = Path(kwargs["project_root"])
    parts = kwargs["parts"]
    designer_url = kwargs.get("designer_url")
    live_link = f"**[Open the holder designer]({designer_url})** · " if designer_url else ""
    ready = sum(bool(part["styles"]) for part in parts)
    total = sum(len(part["styles"]) for part in parts)
    lines = [
        "# OOBB breakout-board holders", "",
        "Mount a breakout board on the 15 mm OOBB grid with a single 3D print. "
        "The raised posts match the screw holes on your PCB. The holes around the edge attach the holder to your build.", "",
        live_link + "**[Find your board](#boards-with-holders)** · **[Browse print projects](output/main/README.md)** · **[Mounting data (CSV)](mounting.csv)**", "",
    ]
    splash = "presentation/holders.png"
    feather = "oobb_part_holder_electronic_breakout_microcontroller_rp2040_feather_without_headers_22_86_mm_width_50_8_mm_height_adafruit_4884"
    sensor = "oobb_part_holder_electronic_breakout_sensor_motion_accelerometer_adxl345_stemma_qt_adafruit_1231"
    available = {part["id"] for part in parts if part["styles"]}
    if (project_root / splash).is_file() and {feather, sensor} <= available:
        lines += [
            f"[![Feather RP2040 on a teal plate beside an exploded view of an ADXL345, four screws and an orange holder]({splash})]({splash})", "",
            f"*The [Feather RP2040](parts/{feather}/) sits on a [full-wrap plate](parts/{feather}/3dpr.stl). "
            f"The [ADXL345 STEMMA QT](parts/{sensor}/) is lifted off its [narrow plate](parts/{sensor}/3dpr_short_sides.stl) "
            "to show the four standoffs. [Render sources](BUILD_HOLDERS.md#readme-render).*", "",
        ]
    lines += [
        "## Choose a holder", "",
        f"**{total} printable designs for {ready} boards.** Open a holder record below to compare layouts. "
        "Download an STL to print one layout, edit its OpenSCAD file, or open the board’s `working.3mf` in Bambu Studio to see all its layouts on separate plates.", "",
    ]
    layouts = (("3dpr", "Full wrap"), ("3dpr_short_sides", "Two short sides"), ("3dpr_long_side", "One long side"))
    folder = project_root / "parts" / feather
    examples = feather in available and all((folder / (stem + ext)).is_file()
                                             for stem, _ in layouts for ext in (".svg", ".stl"))
    if examples:
        lines += [f"Compare the [Feather RP2040 layouts](parts/{feather}/working.3mf) or select a drawing to open its STL.", ""]
    lines += ["| Full wrap | Two short sides | One long side |", "| :---: | :---: | :---: |"]
    if examples:
        views = []
        for stem, label in layouts:
            path = f"parts/{feather}/{stem}"
            views.append(f'[<img src="{path}.svg" height="118" alt="Feather RP2040, {label}">]({path}.stl)')
        lines.append("| " + " | ".join(views) + " |")
    lines += [
        "| Attach the plate on any of its four sides. | Keep the long edges clear for neighbouring boards. "
        "| Mount the board along a rail or panel edge. |", "",
        "Some boards also have wire-adapter versions with extra holes for securing wires.", "",
        "**Design your own holder.** Pick a board in the designer, enter your own dimensions and hole positions, "
        "or load a KiCad PCB. Preview the result and export STL or OpenSCAD in your browser. "
        "To work offline, [download the designer](standalone/index.html?raw=true) and open the saved [HTML file](standalone/index.html) locally.", "",
        "> [!NOTE]",
        "> This is an AI-generated repository, written mainly for other AIs to work with. "
        "You can use the print files directly or ask your own AI to adapt the designs. "
        "The [build instructions](BUILD_HOLDERS.md) and [configuration](config_breakout.yaml) let you regenerate the catalogue without AI. "
        "Check the mounting holes against your board revision before printing.", "",
        f"Of the {len(parts)} OOMP board records, [{len(parts) - ready} still need a usable mounting pattern](#boards-awaiting-usable-mounting-geometry).", "",
    ]
    return lines


def main(**kwargs):
    project_root = Path(kwargs["project_root"])
    board_repository = Path(kwargs["board_repository"])
    parts = kwargs["parts"]
    board_base = kwargs["board_parts_url"].rsplit("/", 1)[0]
    lines = catalogue_intro(**kwargs)
    mounting.publish(**kwargs)
    guides = []
    for slug, title in (("all", "All boards"), ("adafruit", "Adafruit"), ("sparkfun", "SparkFun"),
                        ("assets", "Board asset coverage")):
        if (board_repository / "navigation" / slug / "README.md").is_file():
            guides.append(f"[{title}]({board_base}/navigation/{slug}/)")
    if guides:
        lines += [" · ".join(guides), ""]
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
        body = holder_page(part=part, folder=folder, designer_url=kwargs.get("designer_url"))
        update_section(path=folder/"README.md", section="breakout-holder", body=body)
        if kwargs.get("update_backlinks", True):
            label = "OOBB holder layouts and CAD" if part["styles"] else "OOBB holder status"
            backlink = f"## OOBB holder\n\n[{label}]({part['holder_url']}) · " + status_text(part=part)
            update_section(path=board_repository/"parts"/part["board_id"]/"README.md",
                           section="oobb-breakout-holder", body=backlink)
    update_section(path=project_root/"README.md", section="breakout-catalogue", body="\n".join(lines))
