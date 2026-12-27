<!-- holder-inputs:start -->
# oobb_part_holder_electronic_breakout_microcontroller_rp2350a_pico_wifi_bluetooth_with_headers_21_mm_width_51_mm_height_40_pin_raspberry_pi_pico_2_w_with_headers

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_electronic_breakout_microcontroller_rp2350a_pico_wifi_bluetooth_with_headers_21_mm_width_51_mm_height_40_pin_raspberry_pi_pico_2_w_with_headers/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_electronic_breakout_microcontroller_rp2350a_pico_wifi_bluetooth_with_headers_21_mm_width_51_mm_height_40_pin_raspberry_pi_pico_2_w_with_headers/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_electronic_breakout_microcontroller_rp2350a_pico_wifi_bluetooth_with_headers_21_mm_width_51_mm_height_40_pin_raspberry_pi_pico_2_w_with_headers`

Input | Value
---|---
`board_id` | `electronic_breakout_microcontroller_rp2350a_pico_wifi_bluetooth_with_headers_21_mm_width_51_mm_height_40_pin_raspberry_pi_pico_2_w_with_headers`
`layouts` | `['full_wrap', 'short_sides', 'long_side']`
`include_declared_wire_adapter` | `True`
`board_size_mm` | `[21, 51]`
`mounting_hole_status` | `not_recorded`
`mounting_geometry_ready` | `None`

This record has no verified printable layout. Inspect the board evidence before creating geometry. Run this from the root with Python and PyYAML.

```python
from pathlib import Path
import subprocess
import shutil
part = Path("parts") / "oobb_part_holder_electronic_breakout_microcontroller_rp2350a_pico_wifi_bluetooth_with_headers_21_mm_width_51_mm_height_40_pin_raspberry_pi_pico_2_w_with_headers"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
import yaml
board = yaml.safe_load((part / "working.yaml").read_bytes())
assert board["board_id"] == 'electronic_breakout_microcontroller_rp2350a_pico_wifi_bluetooth_with_headers_21_mm_width_51_mm_height_40_pin_raspberry_pi_pico_2_w_with_headers'
print(board.get("board_size_mm"), board.get("mounting_hole_status"), board.get("mounting_evidence"))
```

Edit layout choices under `config/part_details/` and measured board data in the OOMP breakout catalogue. See [the build entry point](../../action_make_all.py) for downstream stages. The project publisher also updates related records.

**Check the result** — Read mounting_geometry_ready before making a holder. Compare the board envelope, drill centres and connector clearance with the original board source.
<!-- workshop:end -->

[Layout choices](../../config/part_details/oobb_part_holder_electronic_breakout_microcontroller_rp2350a_pico_wifi_bluetooth_with_headers_21_mm_width_51_mm_height_40_pin_raspberry_pi_pico_2_w_with_headers/working.yaml) · [Generated parameters](working.yaml) · [Board source](https://github.com/oomlout/oomp_electronic_breakout_version_5/tree/main/parts/electronic_breakout_microcontroller_rp2350a_pico_wifi_bluetooth_with_headers_21_mm_width_51_mm_height_40_pin_raspberry_pi_pico_2_w_with_headers)

Mounting evidence · [not recorded](https://github.com/oomlout/oomp_electronic_breakout_version_5/tree/main/parts/electronic_breakout_microcontroller_rp2350a_pico_wifi_bluetooth_with_headers_21_mm_width_51_mm_height_40_pin_raspberry_pi_pico_2_w_with_headers)

The source has no usable mounting pattern. Keep this as a status page until the OOMP measurements support a holder.

Follow the [rebuild instructions](../../README_AI.md).
<!-- holder-inputs:end -->
