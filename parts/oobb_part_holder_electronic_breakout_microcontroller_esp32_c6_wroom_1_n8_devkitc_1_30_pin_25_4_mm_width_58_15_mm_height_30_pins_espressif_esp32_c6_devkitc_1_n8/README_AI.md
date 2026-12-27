<!-- holder-inputs:start -->
# oobb_part_holder_electronic_breakout_microcontroller_esp32_c6_wroom_1_n8_devkitc_1_30_pin_25_4_mm_width_58_15_mm_height_30_pins_espressif_esp32_c6_devkitc_1_n8

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_electronic_breakout_microcontroller_esp32_c6_wroom_1_n8_devkitc_1_30_pin_25_4_mm_width_58_15_mm_height_30_pins_espressif_esp32_c6_devkitc_1_n8/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_electronic_breakout_microcontroller_esp32_c6_wroom_1_n8_devkitc_1_30_pin_25_4_mm_width_58_15_mm_height_30_pins_espressif_esp32_c6_devkitc_1_n8/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_electronic_breakout_microcontroller_esp32_c6_wroom_1_n8_devkitc_1_30_pin_25_4_mm_width_58_15_mm_height_30_pins_espressif_esp32_c6_devkitc_1_n8`

Input | Value
---|---
`board_id` | `electronic_breakout_microcontroller_esp32_c6_wroom_1_n8_devkitc_1_30_pin_25_4_mm_width_58_15_mm_height_30_pins_espressif_esp32_c6_devkitc_1_n8`
`layouts` | `['full_wrap', 'short_sides', 'long_side']`
`include_declared_wire_adapter` | `True`
`board_size_mm` | `[25.4, 51.8]`
`mounting_hole_status` | `no_holes`
`mounting_geometry_ready` | `False`

This record has no verified printable layout. Inspect the board evidence before creating geometry. Run this from the root with Python and PyYAML.

```python
from pathlib import Path
import subprocess
import shutil
part = Path("parts") / "oobb_part_holder_electronic_breakout_microcontroller_esp32_c6_wroom_1_n8_devkitc_1_30_pin_25_4_mm_width_58_15_mm_height_30_pins_espressif_esp32_c6_devkitc_1_n8"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
import yaml
board = yaml.safe_load((part / "working.yaml").read_bytes())
assert board["board_id"] == 'electronic_breakout_microcontroller_esp32_c6_wroom_1_n8_devkitc_1_30_pin_25_4_mm_width_58_15_mm_height_30_pins_espressif_esp32_c6_devkitc_1_n8'
print(board.get("board_size_mm"), board.get("mounting_hole_status"), board.get("mounting_evidence"))
```

Edit layout choices under `config/part_details/` and measured board data in the OOMP breakout catalogue. See [the build entry point](../../action_make_all.py) for downstream stages. The project publisher also updates related records.

**Check the result** — Read mounting_geometry_ready before making a holder. Compare the board envelope, drill centres and connector clearance with the original board source.
<!-- workshop:end -->

[Layout choices](../../config/part_details/oobb_part_holder_electronic_breakout_microcontroller_esp32_c6_wroom_1_n8_devkitc_1_30_pin_25_4_mm_width_58_15_mm_height_30_pins_espressif_esp32_c6_devkitc_1_n8/working.yaml) · [Generated parameters](working.yaml) · [Board source](https://github.com/oomlout/oomp_electronic_breakout_version_5/tree/main/parts/electronic_breakout_microcontroller_esp32_c6_wroom_1_n8_devkitc_1_30_pin_25_4_mm_width_58_15_mm_height_30_pins_espressif_esp32_c6_devkitc_1_n8)

Mounting evidence · [no holes](https://github.com/oomlout/oomp_electronic_breakout_version_5/blob/main/parts/electronic_breakout_microcontroller_esp32_c6_wroom_1_n8_devkitc_1_30_pin_25_4_mm_width_58_15_mm_height_30_pins_espressif_esp32_c6_devkitc_1_n8/source/mounting.yaml)

The source has no usable mounting pattern. Keep this as a status page until the OOMP measurements support a holder.

Follow the [rebuild instructions](../../README_AI.md).
<!-- holder-inputs:end -->
