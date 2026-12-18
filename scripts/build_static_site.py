"""Builds the online (static) version of the website into site/.

The page is the same as the Flask one, but predictions run in the browser (app/static/api-local.js)
on the exported models, so it can be hosted anywhere without a Python server.
Run from the project root:   .venv\\Scripts\\python.exe scripts\\build_static_site.py
"""
import base64
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "scripts"))

import export_web_model  # noqa: E402
from app import app  # noqa: E402

SEARCH = ("Bank marketing machine-learning website. Score one customer and see the probability they open a "
          "term deposit, or upload a CSV to get a ranked call list. Includes data-analysis charts and the "
          "model comparison, with the code and speaker notes next to every chart, in English and Armenian. "
          "A navy and white dashboard-style ML demo.")


def main():
    # files are overwritten in place (nothing is deleted)
    (SITE / "static").mkdir(parents=True, exist_ok=True)
    (SITE / "figures").mkdir(exist_ok=True)

    html = app.test_client().get("/?static=1").get_data(as_text=True)
    html = html.replace('src="/figures/', 'src="figures/').replace('data-src="/figures/', 'data-src="figures/')
    html = html.replace('"/static/', '"static/')
    html = html.replace("</title>", f'</title>\n  <meta name="claude:search" content="{SEARCH}">', 1)
    assert "api-server.js" not in html and 'src="/' not in html and 'href="/' not in html
    (SITE / "index.html").write_text(html, encoding="utf-8")

    for name in ["style.css", "app.js", "api-local.js"]:
        shutil.copy(ROOT / "app" / "static" / name, SITE / "static" / name)
    for name in sorted(set(re.findall(r'figures/([\w.-]+\.png)', html))):
        shutil.copy(ROOT / "reports" / "figures" / name, SITE / "figures" / name)
    shutil.copy(ROOT / "data" / "sample_customers.csv", SITE / "sample.csv")
    export_web_model.main(SITE / "model")
    # the artifact host serves text types only, so the forest also ships as base64 text
    rf = (SITE / "model" / "rf.bin").read_bytes()
    (SITE / "model" / "rf.b64.txt").write_text(base64.b64encode(rf).decode("ascii"))

    files = [p for p in SITE.rglob("*") if p.is_file()]
    print(f"site/: {len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
