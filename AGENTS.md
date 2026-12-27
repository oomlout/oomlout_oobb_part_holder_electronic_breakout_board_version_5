# Holder catalogue conventions

- Assemble lists of dictionaries with an explicit empty list, then one `.append(...)` statement per entry.
- Use `**kwargs` for editable routines. Read named parameters and their defaults at the top of each routine.
- Keep the build in the populate → working_oomp → working output stages. The normal `action_make_all.py` command must recreate the catalogue, geometry, previews and reciprocal README links without AI.
- The upstream board checkout is configurable. Generate production STLs and editable print projects from the parametric CAD. Keep each board's named holder variants together under its part folder and in its 3MF.

<!-- workshop:start -->
## OOBB documentation and scenes

Start at [README_AI.md](README_AI.md) and open the matching full ID under `parts/`. Read its inputs before editing. Edit layout choices under `config/part_details/` and measured board data in the OOMP breakout catalogue. Keep physical piece numbers stable. Use named lists, explicit append calls and editable kwargs defaults. Run populate, working_oomp and the affected working stages through the project build.

Read mounting_geometry_ready before making a holder. Compare the board envelope, drill centres and connector clearance with the original board source.

Use teal as the primary OOBB plate colour, black second and sunflower yellow third. Never use white for OOBB plates. Show OOBB mounting plates and adapters at real hole centres. Use wood screws with matching cosmetic adapters and caps on wall-mounted tool holders. Check bolt heads, nuts and the full path of moving parts for interference.

Keep real workshop photos first. Show the actual assembly in use in Blender and identify illustrative props. Use sourced OOMP hex bolts for M6, countersunk M3 screws in countersinks and M3 socket caps on flat seats. Keep general plates mechanical. Record model origins and check scale, seating and clearance.

Edit [working_ai.yaml](working_ai.yaml) for prose, links and optional full-ID overrides. Keep geometry in the design records. For shared layout changes edit the [OOBB base templates](https://github.com/oomlout/oomlout_oobb_version_5/tree/main/presentation/workshop/templates) and sync the local copies. Keep project-specific notes outside generated sections.

Install `showcase/requirements.txt`. Refresh with `python working_showcase.py` or add `--render` after a scene edit. Run `python working_showcase.py --check` and test the changed ID's Python example. Publish individual files.
<!-- workshop:end -->
