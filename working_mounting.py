"""Board-specific installation notes, evidence links and layout choices."""
from collections import Counter
import csv
from io import StringIO
from pathlib import Path
from urllib.parse import urlencode

from working_breakout import update_section, write_bytes


def designer(**kwargs):
    url = kwargs.get("designer_url")
    board = kwargs["part"]["board_id"]
    style = kwargs.get("style")
    if not url:
        return ""
    args = dict(board=board)
    if style:
        args["style"] = style["stem"]
    return url + "#" + urlencode(args)


def rows(**kwargs):
    part = kwargs["part"]
    if not part["styles"]:
        return []
    params = part["styles"][0]["parameters"]
    holes = params["mounting_holes"]
    sizes = params.get("mounting_hole_radius_names") or [params.get("mounting_hole_radius_name","m3")] * len(holes)
    drills = {(d["x_mm"], d["y_mm"]): d["diameter_mm"] for d in part.get("mounting_evidence", {}).get("drills", [])}
    if drills and set(drills) != set(map(tuple,holes)):
        raise ValueError(f"Source drill coordinates disagree for {part['board_id']}")
    points = []
    for (x,y), screw in zip(holes, sizes, strict=True):
        points.append(dict(x_mm=x, y_mm=y, drill_mm=drills.get((x,y),""), screw=screw.upper().replace("_",".")))
    return points


def evidence(**kwargs):
    part = kwargs["part"]
    status = part["mounting_hole_status"].replace("_"," ")
    source = part["oomp_board_url"]
    record = part.get("mounting_evidence", {})
    if record.get("source"):
        source = source.replace("/tree/main/", "/blob/main/") + "/" + record["source"]
    return f"Mounting evidence · [{status}]({source})"


def instructions(**kwargs):
    part = kwargs["part"]
    points = rows(part=part)
    if not points:
        return []
    settings = part["styles"][0]["parameters"]
    lift = settings.get("mounting_lift",3)
    depth = settings.get("depth",3)
    dimensions = f"The plate is {depth:g} mm thick. The standard posts lift the PCB {lift:g} mm."
    if any(s["parameters"]["wire_adapter"] for s in part["styles"]):
        dimensions += f" The wire adapter lifts the PCB {lift+3:g} mm."
    counts = Counter(p["screw"] for p in points)
    screws = " and ".join(f"{n} × {size}" for size,n in counts.items())
    lines = ["## Mounting pattern", "", dimensions, "",
             "Viewed from above the PCB, measure from its centre. Positive X points right and positive Y points up. The drill column gives the recorded PCB diameter.", "",
             "X (mm) | Y (mm) | PCB drill (mm) | Screw", "---:|---:|---:|---"]
    for row in points:
        lines.append(f'{row["x_mm"]} | {row["y_mm"]} | {row["drill_mm"] or "Unrecorded"} | {row["screw"]}')
    lines += ["", "## Fit the board", "",
              "1. Compare the screw positions with your board revision. Check the orientation of the ports and leave room to plug in cables.",
              "2. Print one layout. Set the unpowered board on the posts and check that the underside components clear the plate.",
              f"3. Use {screws} countersunk screws from below. Allow for the plate, posts, board thickness and retaining hardware when choosing the length.",
              "4. Check the fasteners clear the components. Tighten evenly, then attach the holder to the OOBB grid using its outer holes.", "",
              "Physical fit has not been tested.", ""]
    return lines


def publish(**kwargs):
    root = Path(kwargs["project_root"])
    parts = kwargs["parts"]
    stream = StringIO(newline="")
    table = csv.writer(stream, lineterminator="\n")
    table.writerow(["holder_id","board_id","status","styles","x_mm","y_mm","drill_mm","screw","board_url"])
    for part in parts:
        ident = part["id"]
        prefix = [ident,part["board_id"],part["mounting_hole_status"],len(part["styles"])]
        points = rows(part=part)
        if not points:
            table.writerow([*prefix,"","","","",part["oomp_board_url"]])
        for row in points:
            table.writerow([*prefix,row["x_mm"],row["y_mm"],row["drill_mm"],row["screw"],part["oomp_board_url"]])
        lines = [f"# {ident}", "", f'[Layout choices](../../config/part_details/{ident}/working.yaml) · [Generated parameters](working.yaml) · [Board source]({part["oomp_board_url"]})', "",
                 evidence(part=part), ""]
        if points:
            lines.append(f'Choose one of the {len(part["styles"])} single-print layouts. Verify the {len(points)} post positions against the [fit notes](README.md#mounting-pattern).')
        else:
            lines.append("The source has no usable mounting pattern. Keep this as a status page until the OOMP measurements support a holder.")
        lines += ["", "Follow the [rebuild instructions](../../README_AI.md)."]
        update_section(path=root/"parts"/ident/"README_AI.md", section="holder-inputs", body="\n".join(lines))
    write_bytes(path=root/"mounting.csv",content=stream.getvalue().encode("utf-8"))
    update_section(path=root/"README_AI.md", section="holder-inputs", body=(
        "# Breakout holder inputs\n\n"
        "Each [layout definition](config/part_details/) identifies its upstream board. Edit board dimensions and hole evidence in the OOMP catalogue. "
        "Edit layout choices here. Keep the full wrap as the first style. The browser and the CAD use the same measured points. "
        "Run `python action_make_all.py --slice` for the complete build. See [build instructions](BUILD_HOLDERS.md) and the [mounting index](mounting.csv)."))
