"""Exercise the shipped HTML alone in an offline browser."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from working_breakout import PROJECT, read_yaml
from standalone.working_standalone import HERE, main

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


class PackageTest(unittest.TestCase):
    def test_embed_records_without_executable_markup(self):
        parts = []
        parts.append({"board_id": "missing", "board_name": "</script> & Co.",
                      "board_size_mm": [None, None], "styles": [], "mounting_hole_status": "unknown"})
        with tempfile.TemporaryDirectory() as temp:
            file = main(project_root=temp, parts=parts)
            html = file.read_text(encoding="utf-8")
            self.assertIn(r"\u003c/script> & Co.", html)
            self.assertNotIn("{{wasm}}", html)
            self.assertNotIn("{{boards}}", html)


@unittest.skipUnless(sync_playwright, "Install Playwright and Chromium for offline UI tests")
class OfflineDesignerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.directory = Path(cls.temp.name)
        file = cls.directory / "holder.html"
        shutil.copyfile(HERE / "index.html", file)
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        if not Path(pw.chromium.executable_path).exists():
            raise unittest.SkipTest("Playwright Chromium is missing")
        browser = pw.chromium.launch()
        cls.addClassCleanup(browser.close)
        cls.page = browser.new_page(offline=True)
        cls.page.set_default_timeout(6000)
        cls.page.goto(file.as_uri())

    def setUp(self):
        self.page.reload()
        self.page.wait_for_selector("#stl:enabled")

    def download(self, extension):
        with self.page.expect_download() as result:
            self.page.click("#" + extension)
        path = self.directory / ("holder." + extension)
        result.value.save_as(path)
        return path

    def test_export(self):
        import trimesh
        page = self.page
        page.fill("#search", "ads1115")
        page.press("#search", "Enter")
        page.wait_for_selector("#stl:enabled")
        scad = self.download("scad")
        stl = trimesh.load_mesh(self.download("stl"))
        self.assertTrue(stl.is_volume)
        self.assertEqual(stl.body_count, 1)
        self.assertIn("59 × 59 × 6", page.inner_text("#size"))
        reference = next(PROJECT.glob("parts/*ads1115*/3dpr.stl"), None)
        if reference:
            self.assertAlmostEqual(stl.volume, trimesh.load_mesh(reference).volume, delta=.05)
        if shutil.which("openscad"):
            rendered = self.directory / "rendered.stl"
            subprocess.run(["openscad", "-o", str(rendered), str(scad)], check=True,
                           capture_output=True, timeout=90)
            other = trimesh.load_mesh(rendered)
            self.assertTrue(other.is_volume)
            self.assertAlmostEqual(stl.volume, other.volume, delta=.05)

    def test_board_picker(self):
        page = self.page
        page.click("#search")
        self.assertEqual(page.locator("#list button").count(), sum(
            read_yaml(path=f).get("generator") == "oobb_holder_electronic_breakout"
            for f in PROJECT.glob("parts/oobb_part_holder_*/working.yaml")))
        page.fill("#search", "adxl335")
        page.click("#list button")
        self.assertTrue(page.is_disabled("#scad"))
        self.assertTrue(page.is_disabled("#stl"))

    def test_catalogue_filter(self):
        page = self.page
        original = page.inner_text("#selectedBoard")
        total = page.inner_text("#count")
        results = page.locator("#list button")
        page.fill("#search", "AdAfRuIt")
        self.assertGreater(results.count(), 1)
        self.assertEqual(page.inner_text("#count"), f"{results.count()} of {total}")
        page.fill("#search", "stemma qt 1085")
        self.assertEqual(results.count(), 1)
        board_id = "electronic_breakout_interface_adc_general_purpose_ads1115_stemma_qt_adafruit_1085"
        self.assertEqual(page.inner_text("#list .oomp-id"), board_id)
        page.fill("#search", board_id.upper())
        self.assertEqual(results.count(), 1)
        page.fill("#search", "missing-board-xyz")
        self.assertEqual(results.count(), 0)
        self.assertIn("No matching boards", page.inner_text("#list"))
        self.assertEqual(page.inner_text("#selectedBoard"), original)
        self.assertTrue(page.is_enabled("#stl"))
        page.fill("#search", "adxl335")
        page.press("#search", "Enter")
        self.assertIn("ADXL335", page.inner_text("#selectedBoard"))
        self.assertEqual(page.input_value("#search"), "adxl335")
        page.click("#search")
        self.assertEqual(results.count(), 1)
        page.click("#clearFilter")
        self.assertEqual(page.input_value("#search"), "")
        self.assertEqual(page.inner_text("#count"), total)
        self.assertEqual(f"{results.count()} boards", total)
        self.assertIn("ADXL335", page.inner_text("#selectedBoard"))

    def test_custom(self):
        page = self.page
        page.click('[data-val="custom"]')
        page.fill("#width", "42.5")
        page.fill("#dx", "36.5")
        page.select_option("#screw", "2.5")
        page.click('[data-val="positions"]')
        self.assertEqual(page.input_value('[aria-label="X hole 1"]'), "-18.25")
        page.fill('[aria-label="X hole 1"]', "-90")
        self.assertTrue(page.is_disabled("#stl"))
        page.fill('[aria-label="X hole 1"]', "-17")
        page.click('[aria-label="Remove hole 4"]')
        page.click('[data-val="long_side"]')
        page.check("#wire")
        page.wait_for_selector("#stl:enabled")
        self.assertEqual(page.inner_text("#posts"), "3")
        self.assertIn("[-17,11,3.25,1.55,3.45,1]", self.download("scad").read_text())
        import trimesh
        self.assertTrue(trimesh.load_mesh(self.download("stl")).is_volume)

    def test_kicad(self):
        page = self.page
        page.click('[data-val="kicad"]')
        pcb = b'''(kicad_pcb (version 20240108)
          (gr_rect (start 10 20) (end 50 48) (layer "Edge.Cuts"))
          (footprint "MountingHole" (at 20 26 90)
            (pad "" np_thru_hole circle (at 3 2) (drill 2.7))
            (pad "" np_thru_hole circle (at -12 2) (drill 3.2)))
          (footprint "Header" (at 35 35) (pad 1 thru_hole circle (at 0 0) (drill 2.5))))'''
        page.set_input_files("#file", {"name": "board.kicad_pcb", "mimeType": "text/plain", "buffer": pcb})
        page.wait_for_selector("#stl:enabled")
        self.assertEqual(page.input_value("#width"), "40")
        self.assertEqual(page.input_value("#height"), "28")
        self.assertEqual(page.inner_text("#posts"), "2")
        self.assertEqual(page.input_value('[aria-label="X hole 1"]'), "-8")
        self.assertEqual(page.input_value('[aria-label="Y hole 1"]'), "11")
        self.assertEqual(page.input_value('[aria-label="Screw hole 1"]'), "2.5")
        page.set_input_files("#file", {"name": "bad.kicad_pcb", "mimeType": "text/plain", "buffer": b"(broken)"})
        page.wait_for_selector("#scad:disabled")
        self.assertTrue(page.is_disabled("#stl"))


if __name__ == "__main__":
    unittest.main()
