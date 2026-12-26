"""Exercise every published layout and each unavailable board in Chromium."""
from argparse import ArgumentParser
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from working_breakout import read_yaml, settings
from working_mounting import designer
from standalone.working_standalone import catalogue_entry


def main(**kwargs):
    live = kwargs.get("live", False)
    config = settings(**kwargs)
    root = Path(config["project_root"])
    file = root / "standalone/index.html"
    url = config["designer_url"]
    cases = []
    for path in sorted(root.glob("parts/oobb_part_holder_*/working.yaml")):
        part = read_yaml(path=path)
        page_text = path.with_name("README.md").read_text(encoding="utf-8")
        entry = catalogue_entry(part=part)
        for style in part["styles"] or [None]:
            link = designer(part=part, style=style, designer_url=url)
            if link not in page_text:
                raise ValueError(f"Missing link {link}")
            params = style["parameters"] if style else {}
            wire = params.get("wire_adapter", False)
            cases.append(dict(hash="#" + urlsplit(link).fragment, board=entry["id"],
                              posts=len(entry["holes"]), layout=params.get("mounting_layout", "full_wrap"),
                              wire=wire, lift=params.get("mounting_lift", 3) + (3 if wire else 0),
                              evidence=entry["evidence"], holder=entry["holder"]))
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(offline=not live, viewport={"width": 390, "height": 844})
        page.on("pageerror", lambda error: errors.append(str(error)))
        response = page.goto((url if live else file.as_uri()) + cases[0]["hash"])
        if live and (not response.ok or response.body().replace(b"\r\n", b"\n") != file.read_bytes().replace(b"\r\n", b"\n")):
            raise ValueError("Live HTML differs from the local designer")
        page.wait_for_selector("#selectedBoard[title]")
        errors.extend(page.evaluate("""async cases => {
          const get=id=>document.getElementById(id);
          const issues=[];
          for (const c of cases) {
            if (location.hash!==c.hash) {
              await new Promise(done=>{
                window.addEventListener("hashchange",done,{once:true});
                location.hash=c.hash;
              });
            }
            if (get("selectedBoard").title!==c.board ||
                document.querySelector('#layout [aria-pressed="true"]').dataset.val!==c.layout ||
                get("wire").checked!==c.wire || Number(get("lift").value)!==c.lift ||
                get("evidence").href!==c.evidence || get("holderRecord").href!==c.holder ||
                (c.posts ? get("scad").disabled || Number(get("posts").textContent)!==c.posts
                         : !get("scad").disabled || !get("stl").disabled) ||
                document.documentElement.scrollWidth>innerWidth+1)
              issues.push(c.hash+" "+get("boardInfo").textContent);
          }
          return issues;
        }""", cases))
        browser.close()
    if errors:
        raise ValueError(f"{len(errors)} designer errors. First failures {errors[:3]}")
    ready = sum(bool(c["posts"]) for c in cases)
    print(f"Verified {ready} style links and {len(cases)-ready} pending board pages.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    main(**vars(parser.parse_args()))
