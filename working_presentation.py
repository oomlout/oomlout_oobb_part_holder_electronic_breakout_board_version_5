"""Render holder STLs as reusable studio previews."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFont

from working_print_stl import ROOT, records
from working_breakout import write_bytes
from components.oobb_holder_electronic_breakout.layouts import LABELS
from components.oobb_holder_electronic_breakout.variants import FAMILIES

WORKER = ROOT / "presentation/render_catalogue.py"


def image_name(stem):
    suffix = hashlib.sha256(stem.encode()).hexdigest()[:10]
    return f"render_{suffix}.png"


def main(**kwargs):
    kwargs.setdefault("filter", "")
    kwargs.setdefault("workers", 2)
    kwargs.setdefault("project_root", ROOT)
    root = Path(kwargs["project_root"]).resolve()
    executable = shutil.which("blender")
    if not executable:
        raise FileNotFoundError("Blender is required to render holder previews")
    cache = root / "build" / "holder_renders"
    cache.mkdir(parents=True, exist_ok=True)
    worker_hash = hashlib.sha256(WORKER.read_bytes()).hexdigest()
    jobs = {}
    outputs = []
    for folder, part in records(filter=kwargs["filter"], project_root=root):
        for style in part["styles"]:
            source = folder / (style["stem"] + ".stl")
            source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
            key = hashlib.sha256((source_hash + worker_hash).encode()).hexdigest()[:24]
            directory = cache / key
            directory.mkdir(exist_ok=True)
            if not all((directory / (view + ".png")).is_file() for view in ("angle", "top")):
                jobs[key] = dict(key=key, source=str(source.resolve()), directory=str(directory.resolve()))
            outputs.append((folder, part, style, directory, source_hash))
    pending = list(jobs.values())
    if pending:
        count = min(max(1, kwargs["workers"]), 2, len(pending))

        def run_batch(number):
            jobfile = cache / f"jobs_{number}.json"
            jobfile.write_text(json.dumps(pending[number::count]), encoding="utf-8")
            logfile = cache / f"blender_{number}.log"
            with logfile.open("w", encoding="utf-8") as log:
                command = [executable, "--background", "--python-exit-code", "1", "--python", str(WORKER), "--", str(jobfile)]
                result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
            if result.returncode:
                raise RuntimeError(f"Blender failed. See {logfile}")

        with ThreadPoolExecutor(max_workers=count) as pool:
            list(pool.map(run_batch, range(count)))

    manifest = []
    for folder, part, style, directory, source_hash in outputs:
        sheet = Image.new("RGB", (1600, 900), "#f6f5f0")
        for index, view in enumerate(("angle", "top")):
            with Image.open(directory / (view + ".png")) as source:
                image = source.convert("RGBA")
                image.thumbnail((760, 760), Image.Resampling.LANCZOS)
                sheet.paste(image, (20 + index * 800 + (760 - image.width) // 2, 85 + (760 - image.height) // 2), image)
        draw = ImageDraw.Draw(sheet)
        title = part["board_name"] + " · " + FAMILIES[style["family"]][0] + " · " + LABELS[style["layout"]]
        font = ImageFont.load_default(size=24)
        while draw.textlength(title, font=font) > 1530 and font.size > 12:
            font = ImageFont.load_default(size=font.size - 1)
        draw.text((35, 25), title, fill="#172f2f", font=font)
        from io import BytesIO
        buffer = BytesIO()
        sheet.save(buffer, format="PNG", compress_level=3)
        target = folder / image_name(style["stem"])
        write_bytes(path=target, content=buffer.getvalue())
        manifest.append(dict(source=(folder / (style["stem"] + ".stl")).relative_to(root).as_posix(),
                             source_sha256=source_hash, image=target.relative_to(root).as_posix(),
                             image_sha256=hashlib.sha256(buffer.getvalue()).hexdigest()))
    manifest_path = root / "presentation" / "holder_renders.json"
    if kwargs["filter"] and manifest_path.is_file():
        previous = json.loads(manifest_path.read_bytes())
        replaced = {item["source"] for item in manifest}
        manifest.extend(item for item in previous if item["source"] not in replaced)
    write_bytes(path=manifest_path, content=(json.dumps(sorted(manifest, key=lambda item: item["source"]), indent=2) + "\n").encode())
    print(f"Rendered {len(outputs)} holder previews.", flush=True)
