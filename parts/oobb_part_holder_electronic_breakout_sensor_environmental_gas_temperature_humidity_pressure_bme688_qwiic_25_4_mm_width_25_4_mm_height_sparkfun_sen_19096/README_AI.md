<!-- holder-inputs:start -->
# oobb_part_holder_electronic_breakout_sensor_environmental_gas_temperature_humidity_pressure_bme688_qwiic_25_4_mm_width_25_4_mm_height_sparkfun_sen_19096

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_electronic_breakout_sensor_environmental_gas_temperature_humidity_pressure_bme688_qwiic_25_4_mm_width_25_4_mm_height_sparkfun_sen_19096/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_electronic_breakout_sensor_environmental_gas_temperature_humidity_pressure_bme688_qwiic_25_4_mm_width_25_4_mm_height_sparkfun_sen_19096/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_electronic_breakout_sensor_environmental_gas_temperature_humidity_pressure_bme688_qwiic_25_4_mm_width_25_4_mm_height_sparkfun_sen_19096`

Input | Value
---|---
`board_id` | `electronic_breakout_sensor_environmental_gas_temperature_humidity_pressure_bme688_qwiic_25_4_mm_width_25_4_mm_height_sparkfun_sen_19096`
`layouts` | `['full_wrap', 'short_sides', 'long_side']`
`include_declared_wire_adapter` | `True`
`board_size_mm` | `[25.4, 25.4]`
`mounting_hole_status` | `verified`
`mounting_geometry_ready` | `True`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_electronic_breakout_sensor_environmental_gas_temperature_humidity_pressure_bme688_qwiic_25_4_mm_width_25_4_mm_height_sparkfun_sen_19096"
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

Edit layout choices under `config/part_details/` and measured board data in the OOMP breakout catalogue. See [the build entry point](../../action_make_all.py) for downstream stages. The project publisher also updates related records.

**Check the result** — Read mounting_geometry_ready before making a holder. Compare the board envelope, drill centres and connector clearance with the original board source.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml)
<!-- workshop:end -->

[Layout choices](../../config/part_details/oobb_part_holder_electronic_breakout_sensor_environmental_gas_temperature_humidity_pressure_bme688_qwiic_25_4_mm_width_25_4_mm_height_sparkfun_sen_19096/working.yaml) · [Generated parameters](working.yaml) · [Board source](https://github.com/oomlout/oomp_electronic_breakout_version_5/tree/main/parts/electronic_breakout_sensor_environmental_gas_temperature_humidity_pressure_bme688_qwiic_25_4_mm_width_25_4_mm_height_sparkfun_sen_19096)

Mounting evidence · [verified](https://github.com/oomlout/oomp_electronic_breakout_version_5/blob/main/parts/electronic_breakout_sensor_environmental_gas_temperature_humidity_pressure_bme688_qwiic_25_4_mm_width_25_4_mm_height_sparkfun_sen_19096/source/mounting.yaml)

Choose one of the 3 single-print layouts. Verify the 4 post positions against the [fit notes](README.md#mounting-pattern).

Follow the [rebuild instructions](../../README_AI.md).
<!-- holder-inputs:end -->
