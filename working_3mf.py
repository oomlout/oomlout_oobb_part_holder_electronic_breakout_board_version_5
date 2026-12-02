"""Generate editable P1S projects for each printable board-holder style."""
import argparse
from pathlib import Path
import sys

import trimesh

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "components/print_profiles"))

from print_project_readmes import update_print_links
from print_projects import publish_print_projects, slice_print_projects
from project_summary import SummaryPlate
from working_print_stl import main as export_stls, records
from working_breakout import write_bytes
from components.oobb_holder_electronic_breakout.layouts import LABELS
from components.oobb_holder_electronic_breakout.variants import FAMILIES


def main(**kwargs):
    kwargs.setdefault("filter", "")
    kwargs.setdefault("slice_profiles", False)
    kwargs.setdefault("workers", 4)
    kwargs.setdefault("render", True)
    kwargs.setdefault("project_root", ROOT)
    root = Path(kwargs["project_root"]).resolve()
    export_stls(filter=kwargs["filter"], workers=kwargs["workers"], project_root=root)
    if kwargs["render"]:
        from working_presentation import main as render_holders

        render_holders(filter=kwargs["filter"], project_root=root)
    plates = []
    active_ids = set()
    for folder, part in records(filter=kwargs["filter"], project_root=root):
        active_ids.add(folder.name)
        for style in part["styles"]:
            source = folder / (style["stem"] + ".stl")
            mesh = trimesh.load_mesh(source)
            family = FAMILIES[style["family"]][0]
            name = f"{part['board_name']} · {family} · {LABELS[style['layout']]}"
            plates.append(SummaryPlate(
                part_id=folder.name,
                name=name,
                pieces=[(name, mesh)],
                source_stls=[source.relative_to(root).as_posix()],
                notes="Print one holder in the supplied orientation.",
            ))
        leaf = root / "navigation_oobb" / folder.name
        source = folder / "3dpr.stl"
        if source.is_file():
            write_bytes(path=leaf / "3dpr.stl", content=source.read_bytes())
            if (leaf / "3dpr.stl").read_bytes() != source.read_bytes():
                raise ValueError(f"Navigation mesh differs for {folder.name}")
            write_bytes(path=leaf / "oomp_id.txt", content=(folder.name + "\n").encode())
            link = f"../../parts/{folder.name}/"
            page = f"<!-- breakout-print-navigation -->\n# {part['board_name']} holder\n\n[Holder designs]({link}) · [Print layout](3dpr.stl)\n"
            write_bytes(path=leaf / "README.md", content=page.encode())
    indexes = publish_print_projects(
        plates=plates, repo_root=root, title="OOBB breakout-board holders",
        template=ROOT / "source_file/print_profiles/default.3mf",
        full_catalogue=not kwargs["filter"],
    )
    if kwargs["slice_profiles"]:
        slice_print_projects(indexes)
    update_print_links(root, indexes)
    if not kwargs["filter"]:
        navigation = root / "navigation_oobb"
        for marker in navigation.glob("*/oomp_id.txt"):
            leaf = marker.parent
            page = leaf / "README.md"
            if marker.read_text(encoding="utf-8").strip() in active_ids or not page.is_file():
                continue
            if "<!-- breakout-print-navigation -->" not in page.read_text(encoding="utf-8"):
                continue
            for file in (marker, page, leaf / "3dpr.stl"):
                file.unlink(missing_ok=True)
            if not any(leaf.iterdir()):
                leaf.rmdir()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filter", default="")
    parser.add_argument("--slice", action="store_true", dest="slice_profiles")
    parser.add_argument("--workers", type=int, default=4)
    main(**vars(parser.parse_args()))
