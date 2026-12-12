import copy

def main(**kwargs):
    resolution = kwargs.get("resolution", 50)

    from working_breakout import prune_outputs, settings
    import working_oomp_populate
    import working_oomp
    import working_scad
    import working_holder_preview
    import working_readme
    import working_3mf
    from standalone import working_standalone

    config = settings(**kwargs)
    holder_ids = working_oomp_populate.populate_breakouts(**config)
    parts = working_oomp.materialize_breakouts(holder_ids=holder_ids, **config)
    working_standalone.main(parts=parts, **config)
    working_scad.build_breakouts(parts=parts, resolution=resolution, **config)
    working_holder_preview.main(parts=parts, **config)
    prune_outputs(parts=parts, **config)
    working_3mf.main(project_root=config["project_root"], slice_profiles=kwargs.get("slice_profiles", False))
    working_readme.main(parts=parts, **config)
    return {
        "boards": len(parts),
        "boards_with_holders": sum(bool(part["styles"]) for part in parts),
        "styles": sum(len(part["styles"]) for part in parts),
    }


def run(**kwargs):

    import working_cad
    selected_solidcraft = working_cad.solidcraft_mode(kwargs.get("run_solidcraft", False))
    native_context = dict(kwargs.pop("solidcraft_context", None) or {})
    if selected_solidcraft == "working_scad":
        native_context["recipe_source"] = "working_scad"
    native_context["export_extras"] = kwargs.pop("export_extras", native_context.get("export_extras", False))
    native_context["export_stl"] = kwargs.pop("export_stl", native_context.get("export_stl", False))
    native_context["verify_solidcraft"] = kwargs.pop("verify_solidcraft", native_context.get("verify_solidcraft", False))


    kwargs_2 = copy.deepcopy(kwargs)
    #pop run and generate variables from kwargs
    pop_values = ["run_oomp_populate", "run_oomp", "run_scad", "run_action", "generate_stl", "run_svg", "run_solidcraft", "solidcraft_context"]
    for key in pop_values:
        kwargs_2.pop(key, None)


    if kwargs.get("run_oomp_populate", False):
        import working_oomp_populate
        working_oomp_populate.main(**kwargs_2)

    if kwargs.get("run_oomp", False):
        import working_oomp
        oomp_kwargs = copy.deepcopy(kwargs_2)
        if kwargs.get("run_solidcraft", False):
            oomp_kwargs["wait_for_completion"] = True
        working_oomp.main(**oomp_kwargs)

    if kwargs.get("run_scad", False):        
        kwargs2 = copy.deepcopy(kwargs_2)
        if kwargs.get("generate_stl", False):
            kwargs2["typ"] = "all"
        import working_scad
        working_scad.main(**kwargs2)

    #add run_svg
    if kwargs.get("run_svg", False):        
        import working_svg
        working_svg.main(**kwargs_2)


    if kwargs.get("run_action", False):
        import working_action
        working_action.main(**kwargs)    

    # Opt-in native route runs after legacy actions/OOMP regeneration.
    if kwargs.get("run_solidcraft", False):
        import working_solidcraft
        working_solidcraft.main(solidcraft_context=native_context)




if __name__ == '__main__':
    kwargs = {}
    main(**kwargs)
