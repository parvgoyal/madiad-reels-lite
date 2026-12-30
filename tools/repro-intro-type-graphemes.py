"""Build matched evidence for the introType grapheme repair using the actual kit."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import reels

BASE = "ed89f12b1ca57e9454854f9383c619ecaeed9cb4"
SAMPLES = {
    "original": {
        "hi": ["स्वादिष्ट चावल", "250 ग्राम | Demo"],
        "en": ["Delicious rice", "250 g | Demo"],
    },
    "coverage": {
        "hi": ["आनंद रसोई", "पारंपरिक चावल ५०० g"],
        "en": ["Anand Kitchen", "Traditional rice 500 g"],
    },
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=["original", "coverage", "all"], default="all")
    parser.add_argument("--render", action="store_true", help="Also export each composition as a silent MP4.")
    args = parser.parse_args()
    out = ROOT / "lam-viec" / "grapheme-evidence"
    out.mkdir(parents=True, exist_ok=True)
    plate = out / "plate.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i",
                    str(ROOT / "mau/noi-com.mp4"), "-t", "3", "-an", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", str(plate)], check=True)
    original = subprocess.check_output(["git", "show", f"{BASE}:hieu-ung/thu-vien/mg.js"], cwd=ROOT)
    names = []
    for case, languages in SAMPLES.items():
        if args.case not in (case, "all"):
            continue
        for language, lines in languages.items():
            for revision in ("before", "after"):
                name = f"{case}-{language}-{revision}"
                names.append(name)
                directory = out / name
                directory.mkdir(exist_ok=True)
                assets = reels.chep_thu_vien(directory, "BeVietnamPro-Black.ttf")
                shutil.copyfile(plate, assets / "video" / "plate.mp4")
                if revision == "before":
                    (assets / "mg.js").write_bytes(original)
                call = "M.introType(" + json.dumps(
                    {"lines": lines, "at": 0, "dur": 2.8, "y": 640}, ensure_ascii=False) + ");"
                (directory / "index.html").write_text(reels.trang(3, [call], [], "", ""), encoding="utf-8")
                if args.render:
                    reels.ve(directory, directory / "render.mp4", name)
    subprocess.run(["node", str(ROOT / "tools/repro-intro-type-graphemes.cjs"), *names], cwd=ROOT, check=True)
    print("Evidence saved in:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
