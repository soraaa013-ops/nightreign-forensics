"""Build portable release ZIPs from the tracked tool and pinned Windows binaries."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import tempfile
import urllib.request
from zipfile import ZipFile, ZIP_DEFLATED

from file_web import make_file_web
from recognition import REF_SIZE, image_features, read_pixels
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WIN_FILES = {
    "python-3.13.9-embed-amd64.zip": ("https://www.python.org/ftp/python/3.13.9/python-3.13.9-embed-amd64.zip",
                                      "91d828c2da3a029b41699e918674a0cb379c02cf20dab9c501306885f837402a"),
    "numpy-2.2.6-cp313-cp313-win_amd64.whl": ("numpy/2.2.6", "b0544343a702fa80c95ad5d3d608ea3599dd54d4632df855e4c8d24eb6ecfa1c"),
    "opencv_python_headless-4.12.0.88-cp37-abi3-win_amd64.whl": ("opencv-python-headless/4.12.0.88", "86b413bdd6c6bf497832e346cd5371995de148e579b9774f8eba686dee3f5528"),
}


def build_archive(folder, zip_path):
    with ZipFile(zip_path, "w", ZIP_DEFLATED, compresslevel=5) as bundle:
        for p in sorted(folder.rglob("*")):
            if p.is_file():
                bundle.write(p, p.relative_to(folder))


def runtime(cache, target):
    for name, (url, digest) in WIN_FILES.items():
        local = cache / name
        if not local.exists():
            if not url.startswith("https:"):
                with urllib.request.urlopen(f"https://pypi.org/pypi/{url}/json") as response:
                    url = next(item["url"] for item in json.load(response)["urls"] if item["filename"] == name)
            urllib.request.urlretrieve(url, local)
        if hashlib.sha256(local.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Dependency checksum mismatch: {name}")
        with ZipFile(local) as bundle:
            bundle.extractall(target)
    # The embeddable interpreter uses an isolated module search path.
    (target / "python313._pth").write_text("python313.zip\n.\n../engine\n", encoding="ascii")


def build(output, cache, stage):
    web = stage / "web"
    web.mkdir()
    for name in ("index.html", "map.html", "relic.html", "merchant.html", "styles.css", "merchant.css", "THIRD_PARTY.md"):
        shutil.copy2(ROOT / name, web)
    for name in ("src", "licenses", "assets"):
        shutil.copytree(ROOT / name, web / name)
    for name in ("index.html", "relic.html"):
        page = web / name
        html = re.sub(r'      <div class="release-downloads"[^>]*>.*?</div>\n', '',
                      page.read_text(encoding="utf-8"), flags=re.S)
        page.write_text(html, encoding="utf-8")
    (web / "data").mkdir()
    for name in ("map-geometry","map-dlc-geometry","map-runtime-v2","merchants","game-data","zh-CN"):
        shutil.copy2(ROOT / f"data/{name}.json", web / "data")
    make_file_web(web)
    shutil.copy2(ROOT / "desktop/open-local.py", stage)
    shutil.copy2(ROOT / "desktop/HANDOFF.md", stage)
    common = ["mcs", "-sdk:4.7.2", "-warnaserror:8001", "-target:winexe", "-optimize+", "-r:System.Drawing", "-r:System.Windows.Forms"]
    subprocess.run(common + [f"-out:{stage}/Offline.exe", "desktop/Offline.cs", "desktop/LocalWeb.cs"], cwd=ROOT, check=True)
    build_archive(stage, output / "nightreign-offline.zip")
    subprocess.run(common + ["-platform:anycpu", "-r:System.Web.Extensions", f"-out:{stage}/NightreignMap.exe",
                             "desktop/Client.cs", "desktop/Capture.cs", "desktop/LocalWeb.cs"], cwd=ROOT, check=True)
    runtime(cache, stage / "runtime")
    shutil.copy2(ROOT / "desktop/windows-smoke.py", stage)
    engine = stage / "engine"
    engine.mkdir()
    for name in ("recognition.py", "worker.py"):
        shutil.copy2(ROOT / "desktop" / name, engine)
    features = {}
    cv2.setNumThreads(2)
    for image in sorted((web / "assets/maps/hd").glob("*.webp")):
        xy, desc = image_features(cv2.resize(read_pixels(image, 0), (REF_SIZE,REF_SIZE)))
        features[image.stem+"_xy"] = xy
        features[image.stem+"_desc"] = desc.astype(np.uint8)
    np.savez_compressed(engine / "features.npz", **features)
    build_archive(stage, output / "nightreign-windows-x64.zip")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    for path in (args.output, args.cache):
        path.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        build(args.output.resolve(), args.cache.resolve(), Path(folder))
