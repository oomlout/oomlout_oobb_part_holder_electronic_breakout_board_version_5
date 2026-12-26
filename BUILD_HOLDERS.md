# Regenerate the breakout holders

Run this command from the holder repository. It reads the board measurements from the OOMP checkout, builds the holder catalogue, and updates the matching board pages in that checkout. Both checkouts must be writable.

```powershell
python .\action_make_all.py
```

## Choose the board checkout

On this computer the default is `C:\gh\oomp_electronic_breakout_version_5`. Set `board_repository` in [config_breakout.yaml](config_breakout.yaml) to change it. A relative path in the YAML is relative to that file. For one run, pass a path explicitly.

```powershell
python .\action_make_all.py --board-repo D:\electronics\oomp_electronic_breakout_version_5
```

The command-line path takes precedence over the `OOMP_BREAKOUT_REPO` environment variable, followed by the YAML setting. A relative command-line or environment path is relative to the current directory. The `--config` switch selects a different configuration file. Set `board_parts_url` and `holder_parts_url` to the published parts folders when building a fork or using another branch.

## Set up Python

On Windows, some full taxonomy paths can exceed 260 characters. Use a short checkout path or enable long filenames for this checkout with `git config --local core.longpaths true`. For a fresh clone, use `git clone -c core.longpaths=true` with the repository URL.

Use Python 3.11 or newer and the version-five OOBB checkout containing `components/oobb_holder_electronic_breakout`. The following PowerShell commands use sibling checkouts. [OOBB library](https://github.com/oomlout/oomlout_oobb_version_5)

```powershell
$oobbLibrary = (Resolve-Path ..\oomlout_oobb_version_5).Path
python -m pip install -r (Join-Path $oobbLibrary 'requirements.txt')
python -m pip install trimesh Pillow PyYAML
$env:PYTHONPATH = "$oobbLibrary;$env:PYTHONPATH"
python .\action_make_all.py
```

Install OpenSCAD and Blender and make their executables available on `PATH`. The optional Bambu Studio command-line slicer is needed to validate print profiles. To rebuild and slice every plate, run:

```powershell
python .\action_make_all.py --slice
```

## How the build works

| Stage | Reads | Writes |
| --- | --- | --- |
| `working_populate.populate_breakouts` | OOMP records at `parts/<board-id>/working.yaml` and local layout choices | A source record per board in `parts_source/oobb_part_holder_<board-id>/` |
| `working_oomp.materialize_breakouts` | Populated holder records | Holder metadata and both catalogue URLs in `parts/<holder-id>/working.yaml` |
| `working_scad.build_breakouts` | Shared OOBB primitive and the per-style geometry parameters | One editable OpenSCAD file per style |
| `working_holder_preview.main` | The same layout, PCB envelope and screw pattern | One lightweight SVG top view per style and a copy of the catalogue board image when available |
| `working_print_stl.main` | Each editable style | A validated, connected production STL beside its SCAD |
| `working_presentation.main` | Production STLs | Studio images for the holder catalogue |
| `working_3mf.main` | Production STLs and the editable print template | Named, paginated 3MF print projects and compact plate descriptions in each part folder and `output/main/`; a canonical STL in each navigation leaf |
| `standalone.working_standalone.main` | Materialized dimensions, styles and measured points | Single-file offline designer |
| `working_readme.main` and `working_mounting.publish` | Materialized records and style filenames | Holder pages, fitting instructions, rebuild notes, [mounting data](mounting.csv) and a backlink on each OOMP board page |

## Choose layouts and check the release

Populate creates a [definition](config/part_details/) for each new OOMP board. Leave the two identifiers intact. Keep `full_wrap` first in `layouts` and optionally omit `short_sides` or `long_side`. Set `include_declared_wire_adapter` to false to omit the adapter. The board record must declare this family to enable it. A retired board keeps its definition for reuse.

The optional `parameters` mapping accepts `depth` (2–30 mm), `mounting_lift` (1–47 mm), `breakout_pcb_width_extra` and `breakout_pcb_height_extra` (nonnegative mm). The wire adapter adds 3 mm of lift. Run the full build after changing inputs. A mounting research file must match its SHA-256 in OOMP. Drill diameters and nominal screw sizes are separate values. A blank drill means the measurement is unavailable.

For documentation edits, run the following from this repository. The first command compares fresh records in a temporary directory with the published inputs before updating the designer and pages. It leaves board backlinks and CAD alone. The second checks the SHA-256 of each STL and 3MF against the saved plate and slice records from a build with `--slice`.

```powershell
python action_generate_readmes.py
python action_check_catalogue.py
python -m pip install pytest playwright
python -m playwright install chromium
python -m pytest -q tests standalone/test_designer.py
python action_check_designer.py
```

The designer reads `#board=<board-id>&style=<style-stem>` from each holder link. After deploying the Pages site, run `python action_check_designer.py --live` to compare the deployed file and test every layout and pending board in a phone-sized browser.

The board documentation build publishes its image selection and captions in `catalogue/board_previews.json`. The holder uses these to show the same board revision on both pages. An older checkout can supply a per-board `board/board.webp` or `working_svg.svg`.

The source of a dimensional correction is the OOMP board record or its upstream populate definition. New records with a usable screw pattern get a standard plate. Boards that declare the wire-adapter family get its layouts as well. Each family supports full wrap, two short sides, and one long side. An empty or unready screw pattern gets a status page so its source and holder record can still be found in either direction.

Rebuild after changing a board record. Generated sections in READMEs have HTML comment markers. Keep handwritten notes outside the markers. The build runs locally without AI or network access. The filename `3dpr.scad` is the existing OOBB name for the standard full-wrap geometry. Every printable holder is a single part, so it does not need an assembly manual. Wire-adapter layouts place the wire mounting holes clear of the board standoffs to keep the printed holder connected.

## README render

The [splash image](presentation/holders.png) uses the production holder STLs and two populated board scenes from OOMP Electronic Projects. Both assemblies share the same scale. The ADXL345 and its screws are raised to expose the standoffs. Colours are illustrative and component coverage depends on the available OOMP models.

| Assembly | Holder mesh | OOMP board scene |
| --- | --- | --- |
| Teal | [Full wrap](parts/oobb_part_holder_electronic_breakout_microcontroller_rp2040_feather_without_headers_22_86_mm_width_50_8_mm_height_adafruit_4884/3dpr.stl) | [Adafruit Feather RP2040](https://github.com/oomlout/oomp_electronic_project_version_5/tree/main/parts/oomp_project_github_adafruit_adafruit_feather_rp2040_pcb_adafruit_feather_rp2040_current) |
| Orange | [Two short sides](parts/oobb_part_holder_electronic_breakout_sensor_motion_accelerometer_adxl345_stemma_qt_adafruit_1231/3dpr_short_sides.stl) | [Adafruit ADXL345 STEMMA QT](https://github.com/oomlout/oomp_electronic_project_version_5/tree/main/parts/oomp_project_github_adafruit_adafruit_adxl345_pcb_adxl345_stemma_qt_current) |

The [M2 × 6 mm button head screw](presentation/assets/m2-button-head-6mm.glb) is the unmodified `model_display.glb` from [OOMP Hardware Screw v5](https://github.com/oomlout/oomp_hardware_screw_version_5/tree/main/parts/hardware_screw_button_head_hex_head_black_m2_diameter_6_mm_length/three_d_model). The scene uses four copies per board.

The catalogue build reuses the checked-in PNG. To change the scene, first render the two boards in [OOMP Electronic Projects](https://github.com/oomlout/oomp_electronic_project_version_5) with its `action_render.bat` workflow. Each project needs its local `data_not_in_git/studio.blend` cache. The [Blender script](presentation/render_splash.py) looks for a sibling checkout by default. Set `OOMP_PROJECT_REPO` to use another path.

Run from this repository with Blender 5.3. Append `-- --preview` to write a quick draft in `build/splash-preview.png`.

```powershell
blender -b --python-exit-code 1 -P presentation/render_splash.py
```
