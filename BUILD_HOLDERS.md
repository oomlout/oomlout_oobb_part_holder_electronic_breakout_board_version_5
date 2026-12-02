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
| `working_oomp_populate.populate_breakouts` | Board records at `parts/<board-id>/working.yaml` in the configured OOMP checkout | A source record per board in `parts_source/oobb_part_holder_<board-id>/` |
| `working_oomp.materialize_breakouts` | Populated holder records | Holder metadata and both catalogue URLs in `parts/<holder-id>/working.yaml` |
| `working_scad.build_breakouts` | Shared OOBB primitive and the per-style geometry parameters | One editable OpenSCAD file per style |
| `working_holder_preview.main` | The same layout, PCB envelope and screw pattern | One lightweight SVG top view per style and a copy of the catalogue board image when available |
| `working_print_stl.main` | Each editable style | A validated, connected production STL beside its SCAD |
| `working_presentation.main` | Production STLs | Studio images for the holder catalogue |
| `working_3mf.main` | Production STLs and the editable print template | Named, paginated 3MF print projects and compact plate descriptions in each part folder and `output/main/`; a canonical STL in each navigation leaf |
| `working_readme.main` | Materialized records and style filenames | The holder index, individual holder pages and a backlink on each OOMP board page |

The board documentation build publishes its image selection and captions in `catalogue/board_previews.json`. The holder uses these to show the same board revision on both pages. An older checkout can supply a per-board `board/board.webp` or `working_svg.svg`.

The source of a dimensional correction is the OOMP board record or its upstream populate definition. New records with a usable screw pattern get a standard plate. Boards that declare the wire-adapter family get its layouts as well. Each family supports full wrap, two short sides, and one long side. An empty or unready screw pattern gets a status page so its source and holder record can still be found in either direction.

Rebuild after changing a board record. Generated sections in READMEs have HTML comment markers. Keep handwritten notes outside the markers. The build runs locally without AI or network access. The filename `3dpr.scad` is the existing OOBB name for the standard full-wrap geometry. Every printable holder is a single part, so it does not need an assembly manual. Wire-adapter layouts place the wire mounting holes clear of the board standoffs to keep the printed holder connected.
