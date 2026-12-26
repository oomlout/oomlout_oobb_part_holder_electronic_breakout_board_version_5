from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

import action_make_all
from working_breakout import HOLDER_PREFIX, read_yaml, settings, write_yaml
import action_generate_readmes


class BreakoutCatalogueTests(unittest.TestCase):
    @patch("working_3mf.main")
    def test_build_rebuild_and_retire_a_board(self, mock_print_projects):
        with TemporaryDirectory() as temporary:
            base = Path(temporary)
            project = base / "holders"
            boards = base / "boards"
            config = project / "config_breakout.yaml"
            write_yaml(path=config, record={
                "board_repository": "../boards",
                "board_parts_url": "https://example.org/boards/parts",
                "holder_parts_url": "https://example.org/holders/parts",
                "designer_url": "https://example.org/designer/",
            })
            with patch.dict("os.environ", {"OOMP_BREAKOUT_REPO": str(base / "elsewhere")}):
                self.assertEqual(settings(project_root=project)["board_repository"], base / "elsewhere")
                self.assertEqual(settings(project_root=project, board_repository=boards)["board_repository"], boards)
            options = {"project_root": project, "board_repository": boards}
            with self.assertRaisesRegex(ValueError, "No OOMP breakout records"):
                action_make_all.main(**options)

            holes = []
            holes.append({"x_mm": -5, "y_mm": -5, "diameter_mm": 2.2})
            holes.append({"x_mm": 5, "y_mm": 5, "diameter_mm": 3.2})
            families = []
            families.append({"oobb_name": "mounting_plate_default"})
            families.append({"oobb_name": "mounting_plate_oobb", "shift_wire_hole_x": 1.5})
            mounted = {"taxonomy_2": "breakout", "name_readable": "Mixed screws",
                       "board_size": [20, 18], "mounting_holes": holes, "oobb_details": families,
                       "kwargs": {"board_size": [20, 18]}}
            source = boards / "parts/mixed/working.yaml"
            write_yaml(path=source, record=mounted)
            write_yaml(path=boards / "parts/empty/working.yaml",
                       record={"taxonomy_2": "breakout", "mounting_holes": [], "mounting_hole_status": "no_holes"})
            write_yaml(path=boards / "parts/other/working.yaml", record={"taxonomy_2": "resistor"})
            picture = boards / "catalogue/mixed.svg"
            picture.parent.mkdir()
            picture.write_text('<svg xmlns="http://www.w3.org/2000/svg"><title>Fixture</title></svg>')
            (picture.parent / "board_previews.json").write_text(
                '{"mixed":{"file":"catalogue/mixed.svg","caption":"Board drawing from the manufacturer."}}'
            )
            board_page = source.with_name("README.md")
            board_page.write_bytes(b"# Bench notes\r\n\r\nMeasured on Friday.\r\n")
            result = action_make_all.main(**options)
            self.assertEqual(result, {"boards": 2, "boards_with_holders": 1, "styles": 6})
            designer = project / "standalone" / "index.html"
            index = (project / "README.md").read_text(encoding="utf-8")
            self.assertIn("(https://example.org/designer/)", index)
            self.assertIn("(standalone/index.html)", index)
            self.assertIn('"name":"Mixed screws"', designer.read_text(encoding="utf-8"))
            self.assertIn('"id":"empty"', designer.read_text(encoding="utf-8"))
            folder = project / "parts" / (HOLDER_PREFIX + "mixed")
            page = folder / "README.md"
            self.assertIn("https://example.org/boards/parts/mixed", page.read_text())
            self.assertIn("Board drawing from the manufacturer.", page.read_text())
            self.assertEqual((folder / "board-view.svg").read_bytes(), picture.read_bytes())
            self.assertIn("https://example.org/holders/parts/" + folder.name, board_page.read_text())
            self.assertFalse((project / "parts" / (HOLDER_PREFIX + "other")).exists())
            self.assertTrue(board_page.read_bytes().startswith(b"# Bench notes\r\n\r\nMeasured on Friday.\r\n"))
            self.assertEqual(len(list(folder.glob("*.scad"))), 6)
            for svg in folder.glob("*.svg"):
                ElementTree.parse(svg)
            self.assertEqual({f.suffix for f in folder.iterdir()}, {".md", ".yaml", ".svg", ".scad"})
            first = {f: f.read_bytes() for f in base.rglob("*") if f.is_file()}
            action_make_all.main(**options)
            self.assertEqual(first, {f: f.read_bytes() for f in base.rglob("*") if f.is_file()})

            definition = project / "config/part_details" / folder.name / "working.yaml"
            choices = read_yaml(path=definition)
            choices.update(layouts=["full_wrap"], include_declared_wire_adapter=False,
                           parameters={"mounting_lift": 4})
            write_yaml(path=definition, record=choices)
            with self.assertRaisesRegex(ValueError, "Inputs changed"):
                action_generate_readmes.main(**options)
            self.assertEqual(action_make_all.main(**options)["styles"], 1)
            action_generate_readmes.main(**options)
            notes = page.read_text(encoding="utf-8")
            self.assertIn("lift the PCB 4 mm", notes)
            self.assertIn("#board=mixed&style=3dpr", notes)
            self.assertIn("M2", notes)
            self.assertIn("M3", notes)
            self.assertNotIn("style=working_oobb", notes)
            self.assertIn("mixed", (project / "mounting.csv").read_text())
            definition.write_bytes(first[definition])

            mounted["oobb_details"] = []
            write_yaml(path=source, record=mounted)
            model = folder / "local_model.scad"
            model.write_text("// bench model")
            action_make_all.main(**options)
            self.assertTrue((folder / "3dpr_long_side.scad").is_file())
            self.assertFalse((folder / "working_oobb_long_side.scad").exists())
            self.assertFalse((folder / "working_oobb_long_side.svg").exists())
            mounted["mounting_geometry_ready"] = False
            write_yaml(path=source, record=mounted)
            action_make_all.main(**options)
            self.assertIn("unready", page.read_text())
            self.assertFalse((folder / "3dpr.scad").exists())

            with page.open("a", encoding="utf-8") as stream:
                stream.write("\nHolder bench notes.\n")
            mounted["taxonomy_2"] = "module"
            write_yaml(path=source, record=mounted)
            action_make_all.main(**options)
            self.assertNotIn('"name":"Mixed screws"', designer.read_text(encoding="utf-8"))
            self.assertEqual(page.read_text().strip(), "Holder bench notes.")
            self.assertFalse((folder / "README_AI.md").exists())
            self.assertTrue(definition.is_file())
            self.assertEqual(board_page.read_text().strip(), "# Bench notes\n\nMeasured on Friday.")
            self.assertTrue(model.exists())
            self.assertFalse((folder / "working.yaml").exists())
            self.assertFalse((project / "parts_source" / folder.name).exists())
