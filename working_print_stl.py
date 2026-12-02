"""Export printable board-holder styles from their generated OpenSCAD files."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

import trimesh
import yaml

ROOT = Path(__file__).resolve().parent


def records(**kwargs):
    kwargs.setdefault("filter", "")
    kwargs.setdefault("project_root", ROOT)
    root = Path(kwargs["project_root"])
    parts = []
    for path in sorted((root / "parts").glob("oobb_part_holder_*/working.yaml")):
        if kwargs["filter"] not in path.parent.name:
            continue
        part = yaml.safe_load(path.read_bytes())
        if part.get("generator") == "oobb_holder_electronic_breakout" and part.get("styles"):
            parts.append((path.parent, part))
    return parts


def main(**kwargs):
    kwargs.setdefault("filter", "")
    kwargs.setdefault("workers", 4)
    kwargs.setdefault("project_root", ROOT)
    root = Path(kwargs["project_root"])
    executable = shutil.which("openscad.com") or shutil.which("openscad")
    if not executable:
        raise FileNotFoundError("OpenSCAD is required to export the holder STLs")
    scratch = root / "build" / "print_stl"
    scratch.mkdir(parents=True, exist_ok=True)
    jobs = []
    for folder, part in records(filter=kwargs["filter"], project_root=root):
        for style in part["styles"]:
            jobs.append((folder / (style["stem"] + ".scad"), folder / (style["stem"] + ".stl")))

    def export(job):
        source, destination = job
        if not source.is_file():
            raise FileNotFoundError(source)
        # Use a short temporary path because some board IDs nearly fill the
        # Windows path limit before the style filename is added.
        with TemporaryDirectory(dir=scratch) as tmp:
            staged = Path(tmp) / "holder.stl"
            command = [executable, "--backend=Manifold", "--export-format", "binstl", "-o", str(staged), str(source)]
            result = subprocess.run(command, capture_output=True, text=True, errors="replace")
            if result.returncode or "ERROR:" in result.stderr or not staged.is_file():
                raise RuntimeError(f"OpenSCAD failed for {source}: {result.stderr}")
            mesh = trimesh.load_mesh(staged)
            if not mesh.is_volume or mesh.body_count != 1:
                raise ValueError(f"Inspect the printable mesh for {source}")
            if not destination.is_file() or destination.read_bytes() != staged.read_bytes():
                staged.replace(destination)

    with ThreadPoolExecutor(max_workers=max(1, min(kwargs["workers"], 4))) as pool:
        list(pool.map(export, jobs))
    print(f"Exported {len(jobs)} holder STLs.", flush=True)
