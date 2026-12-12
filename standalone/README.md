# Offline breakout holder designer

[Download index.html](index.html?raw=true) and open the saved file in a modern browser. You only need that one file. It includes the board catalogue, 3D viewer, KiCad reader and CAD engine. You can rename the file or copy it to another computer. No server, installation or network connection is required.

- **Catalogue** filters by board name and OOMP ID as you type. Combine words or paste a full ID. Choosing a board keeps your filter until you clear it with ×. Boards with known patterns come first. If the measurements are missing, check the board revision and supply them before exporting.
- **Custom** starts with a 40 × 30 mm example. Enter the board dimensions and centre-to-centre spacing. For offset or mixed-size holes, use **Coordinates**. The origin is the centre of the PCB, with positive X to the right and positive Y up in the top view. Select the nominal screw size for each post.
- **KiCad** reads a local `.kicad_pcb` file. Check the detected dimensions and tick only the mounting holes you want. The reader uses the bounding box of Edge.Cuts lines, rectangles, circles, arcs and straight-sided polygons, including footprint graphics. It considers round pad drills of at least 2.2 mm. Non-plated holes and named mounting-hole footprints are preselected. Check plated holes manually. Slots, offset drills and vias are excluded. For panelised boards, incomplete outlines or unusual cutouts, use manual dimensions.

Choose a plate layout and set the thickness and standoff height. The wire adapter adds 3 mm to the displayed standoff height when enabled. The OOBB grid uses a 15 mm pitch. **Show PCB** overlays the rectangular board envelope for reference. Check connector, component and fastener clearance before printing.

**Download SCAD** saves an editable OpenSCAD model with precomputed plate stations. **Download STL** saves the preview mesh directly in millimetres. Regenerate the holder in the designer after changing the board envelope. The STL exporter does not read edits made to a downloaded SCAD file.

## Rebuilding

From the repository root, run `python action_make_all.py` to refresh the catalogue from the [configured OOMP checkout](../BUILD_HOLDERS.md). To repack just the HTML from the existing materialised parts, run `python -m standalone.working_standalone`. The other files in this folder are build sources and tests.

Run `python -m unittest standalone.test_designer` for packaging and offline browser tests. Browser tests use Playwright with Chromium and trimesh. When OpenSCAD is installed, they also compare the rendered SCAD volume with the downloaded STL.

The embedded [Manifold](https://github.com/elalish/manifold) engine comes from the `manifold-3d` 3.3.2 npm package. Its JavaScript module, WebAssembly binary and [Apache 2.0 licence](vendor/LICENSE) are vendored for offline builds.
