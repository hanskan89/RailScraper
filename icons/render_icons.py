"""Render icons/icon.svg to the PNG sizes the site links to.

Usage: python3 icons/render_icons.py
Needs Google Chrome (for SVG rendering) and Pillow. Not used by CI.
"""
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SVG = HERE / "icon.svg"
MASTER = 2048  # render large, then downsample for clean edges

with tempfile.TemporaryDirectory() as tmp:
    page = Path(tmp) / "page.html"
    page.write_text(
        "<!doctype html><style>html,body{margin:0;overflow:hidden}"
        f"img{{display:block;width:{MASTER}px;height:{MASTER}px}}</style>"
        f'<img src="{SVG.as_uri()}">'
    )
    shot = Path(tmp) / "shot.png"
    subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
         f"--window-size={MASTER},{MASTER}", "--force-device-scale-factor=1",
         f"--screenshot={shot}", page.as_uri()],
        check=True, capture_output=True,
    )
    master = Image.open(shot).convert("RGB").crop((0, 0, MASTER, MASTER))

for name, size in (("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)):
    master.resize((size, size), Image.LANCZOS).save(HERE / name, optimize=True)
print("ok")
