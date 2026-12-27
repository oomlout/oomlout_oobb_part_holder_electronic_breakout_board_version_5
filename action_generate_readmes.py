"""Refresh holder documentation and the designer without rendering or editing OOMP."""
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from standalone import working_standalone
from working_breakout import HOLDER_PREFIX, read_yaml, settings
import working_oomp
import working_populate
import working_readme


def checked_parts(**kwargs):
    root = Path(kwargs["project_root"])
    definitions = root / "config/part_details"
    build = root / "build"
    build.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=build) as temp:
        isolated = dict(kwargs, project_root=Path(temp))
        shutil.copytree(definitions, Path(temp) / "config/part_details")
        ids = working_populate.populate_breakouts(**isolated)
        parts = working_oomp.materialize_breakouts(holder_ids=ids, **isolated)
        for stage in ("parts_source", "parts"):
            paths = {p.parent.name for p in (root / stage).glob(HOLDER_PREFIX + "*/working.yaml")}
            if paths != set(ids):
                raise ValueError(f"Board list changed in {stage}. Run action_make_all.py")
            for ident in ids:
                relative = Path(stage) / ident / "working.yaml"
                if not (definitions / ident / "working.yaml").is_file() or (
                    read_yaml(path=root / relative) != read_yaml(path=Path(temp) / relative)
                ):
                    raise ValueError(f"Inputs changed for {ident}. Run action_make_all.py")
    return parts


def main(**kwargs):
    config = settings(**kwargs)
    parts = checked_parts(**config)
    working_standalone.main(parts=parts, **config)
    working_readme.main(parts=parts, update_backlinks=False, **config)
    print(f"Refreshed {len(parts)} holder pages and the offline designer.")


if __name__ == "__main__":
    main()
    import working_showcase
    working_showcase.main()
