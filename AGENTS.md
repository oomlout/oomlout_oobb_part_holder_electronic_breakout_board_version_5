# Holder catalogue conventions

- Assemble lists of dictionaries with an explicit empty list, then one `.append(...)` statement per entry.
- Use `**kwargs` for editable routines. Read named parameters and their defaults at the top of each routine.
- Keep the build in the populate → working_oomp → working output stages. The normal `action_make_all.py` command must recreate the catalogue, geometry, previews and reciprocal README links without AI.
- The upstream board checkout is configurable. Generate production STLs and editable print projects from the parametric CAD. Keep each board's named holder variants together under its part folder and in its 3MF.
