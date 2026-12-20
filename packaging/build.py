"""Freeze only the application and help files, never the working database."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw


root = Path(__file__).resolve().parents[1]
out = root / "dist"
out.mkdir(exist_ok=True)
icon = Image.new("RGBA", (256, 256))
draw = ImageDraw.Draw(icon)
draw.rounded_rectangle((0, 0, 255, 255), radius=48, fill="#14293f")
draw.rounded_rectangle((42, 201, 177, 218), radius=6, fill="#c58a2c")
draw.line((110, 98, 211, 170), fill="white", width=20)
draw.polygon([(111, 37), (167, 77), (102, 168), (46, 128)], fill="#c58a2c")
for x, y in [(103, 31), (46, 111)]:
    draw.line((x, y, x+79, y+56), fill="white", width=13)
icon.save(out / "auction-clerk.png")
icon.save(out / "auction-clerk.ico")

with tempfile.TemporaryDirectory() as directory:
    stage = Path(directory)
    for package in ("clerk", "clerk_site"):
        for path in (root / package).rglob("*"):
            if path.suffix not in (".py", ".html"):
                continue
            target = stage / path.relative_to(root)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(path, target)
    for file in ("launcher.py", "server.py", "manage.py", "USER_GUIDE.md", "TECHNICAL_MANUAL.md"):
        shutil.copy(root / file, stage)
    args = [
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--name", "AuctionClerk",
        "--distpath", str(out), "--windowed", "--noupx", "--log-level", "WARN",
        "--collect-submodules", "clerk", "--collect-submodules", "clerk_site",
        "--collect-submodules", "markdown.extensions", "--collect-data", "reportlab",
        "--add-data", "clerk/templates:clerk/templates", "--add-data", "USER_GUIDE.md:.",
        "--add-data", "TECHNICAL_MANUAL.md:.", "--exclude-module", "clerk.tests",
    ]
    if sys.platform == "win32":
        args += ["--onefile", "--icon", str(out / "auction-clerk.ico")]
    subprocess.run(args + ["launcher.py"], cwd=stage, check=True,
                   env=dict(os.environ, DJANGO_SECRET_KEY="build-only"))
