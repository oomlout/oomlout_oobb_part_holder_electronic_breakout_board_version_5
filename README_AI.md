<!-- holder-inputs:start -->
# Breakout holder inputs

<!-- workshop:start -->
## Recreate the featured design

[Design](parts/oobb_part_holder_electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083/README.md) · [Part notes](parts/oobb_part_holder_electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083/README_AI.md) · [Edit inputs](config/part_details/oobb_part_holder_electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083/working.yaml) · [Resolved record](parts/oobb_part_holder_electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083/working.yaml) · [Populated record](parts_source/oobb_part_holder_electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083/working.yaml)

Full ID `oobb_part_holder_electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083`

Input | Value
---|---
`board_id` | `electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083`
`layouts` | `['full_wrap', 'short_sides', 'long_side']`
`include_declared_wire_adapter` | `True`
`board_size_mm` | `[25.4, 30.48]`
`mounting_hole_status` | `verified`
`mounting_geometry_ready` | `True`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = ['3dpr.scad']
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

Edit layout choices under `config/part_details/` and measured board data in the OOMP breakout catalogue. See [the build entry point](action_make_all.py) for downstream stages. The project publisher also updates related records.

**Check the result** — Read mounting_geometry_ready before making a holder. Compare the board envelope, drill centres and connector clearance with the original board source. Match the revision and drill coordinates before printing. This board uses four holes at X ±10.16 mm and Y ±12.7 mm.

[Layout SCAD](parts/oobb_part_holder_electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083/3dpr.scad) · [Layout STL](parts/oobb_part_holder_electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083/3dpr.stl) · [Printer project](parts/oobb_part_holder_electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083/working.3mf) · [Plate assignments](parts/oobb_part_holder_electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083/plates.yaml)

## Rebuild the documentation

Edit layout choices under `config/part_details/` and measured board data in the OOMP breakout catalogue.

Edit [working_ai.yaml](working_ai.yaml) for descriptions, links and individual design notes. The [templates](showcase/templates/) control the layout. Install the documentation dependencies with `python -m pip install -r showcase/requirements.txt`.

Each design has its own `parts/<full-id>/README_AI.md`. Run `python working_showcase.py` to refresh the workshop sections and `python working_showcase.py --check` to detect drift. Run `python working_showcase.py --render` to rebuild the [Blender scene](showcase/workshop.blend).
<!-- workshop:end -->

Each [layout definition](config/part_details/) identifies its upstream board. Edit board dimensions and hole evidence in the OOMP catalogue. Edit layout choices here. Keep the full wrap as the first style. The browser and the CAD use the same measured points. Run `python action_make_all.py --slice` for the complete build. See [build instructions](BUILD_HOLDERS.md) and the [mounting index](mounting.csv).
<!-- holder-inputs:end -->
