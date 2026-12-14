"""Convert published MP4 loops to GitHub-compatible animated thumbnails."""

import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILTER = (
    "fps=10,scale=144:144:flags=lanczos,split[a][b];"
    "[a]palettegen=max_colors=128:stats_mode=full[p];"
    "[b][p]paletteuse=dither=bayer:bayer_scale=4"
)


def build(missing_only: bool):
    for video in sorted((ROOT / "examples").glob("*/*.mp4")):
        dest = video.with_suffix(".gif")
        if missing_only and dest.is_file():
            continue
        print(dest.relative_to(ROOT), flush=True)
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-y",
                "-i",
                video,
                "-map_metadata",
                "-1",
                "-filter_complex",
                FILTER,
                "-loop",
                "0",
                dest,
            ],
            check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--missing-only", action="store_true")
    build(parser.parse_args().missing_only)
