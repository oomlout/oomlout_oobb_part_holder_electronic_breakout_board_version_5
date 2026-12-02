"""Populate the parts and generate verified SolidCraft outputs only."""


def main(**kwargs):
    kwargs["run_oomp_populate"] = True
    kwargs["run_oomp"] = True
    kwargs["run_action"] = False
    kwargs["run_scad"] = False
    kwargs.setdefault("run_solidcraft", "working_scad")
    kwargs["run_svg"] = False
    kwargs["generate_stl"] = False

    # Rebuild native CAD and all selected exports from the recipe every run.
    kwargs["export_extras"] = kwargs.get("export_extras", True)  # STEP and PNG previews.
    kwargs["export_stl"] = False
    kwargs["verify_solidcraft"] = kwargs.get("verify_solidcraft", False)

    import working
    working.run(**kwargs)


if __name__ == "__main__":
    main()
