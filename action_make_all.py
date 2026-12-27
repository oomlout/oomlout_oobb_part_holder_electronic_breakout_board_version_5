"""Regenerate the breakout holders and the links in both local checkouts."""
import argparse

import working


def main(**kwargs):
    return working.main(**kwargs)


def cli(**kwargs):
    arguments = kwargs.get("arguments", None)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board-repo", dest="board_repository", default=argparse.SUPPRESS,
                        help="Local checkout of the OOMP breakout-board catalogue")
    parser.add_argument("--config", dest="config_file", default=argparse.SUPPRESS,
                        help="Holder YAML configuration file")
    parser.add_argument("--slice", dest="slice_profiles", action="store_true",
                        help="Validate the editable 3MFs in Bambu Studio")
    result = main(**vars(parser.parse_args(arguments)))
    print(f"{result['boards']} board pages, {result['boards_with_holders']} boards with holders, "
          f"{result['styles']} printable holder styles, with CAD, previews and 3MF projects.")


if __name__ == "__main__":
    cli()
    import working_showcase
    working_showcase.main(render=True)
