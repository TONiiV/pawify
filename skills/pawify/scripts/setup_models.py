"""Install pinned model snapshots, the tiny video codec and the local inference engine."""

import argparse
import os
import shutil
import subprocess
import tempfile
import zipfile
from hashlib import file_digest
from pathlib import Path

from engine import ENGINE, FILES, FLUX, MODELS, ROOT, WINDOWS_DLLS, windows_missing

RELEASE = "master-1244-40ed8c4"
ARCHIVE = "sd-master-40ed8c4-bin-Darwin-macOS-26.7.3-arm64.zip"
DIGEST = "c7e6ce22b5cb696d70d026ffb03db93f91561ba1ade3be52d4a3b7949810cb18"
WINDOWS_PACKAGES = {
    "sd-master-40ed8c4-bin-win-cuda12-x64.zip": "ecccf95bae8e05caf0814896e16e695dac38dd68923a673729b644ed6803cdfa",
    "cudart-sd-bin-win-cu12-x64.zip": "fe20366827d357c00797eebb58244dddab7fd9a348d70090c3871004c320f38d",
}
WAN = "jayn7/WAN2.2-I2V_A14B-DISTILL-LIGHTX2V-4STEP-GGUF"
REPOS = {
    "rife": ("edgetools/rife", "321b593c5f36c26f5b08fa2838dcf5eece382fa0", ""),
    "klein": (
        "leejet/FLUX.2-klein-4B-GGUF",
        "3b1f5a9dc3abb32238b053aeb3d823c30afdacbd",
        "",
    ),
    "qwen": ("unsloth/Qwen3-4B-GGUF", "22c9fc8a8c7700b76a1789366280a6a5a1ad1120", ""),
    "ae": (
        "Comfy-Org/flux2-klein-4B",
        "5b3abca5c0dc1ecd4eaf3340868d09063fc1c965",
        "split_files/vae/",
    ),
    "t5": (
        "city96/umt5-xxl-encoder-gguf",
        "b535255bee98c2b0a59ea7c0ae2dcd0c6657b3b7",
        "",
    ),
    **{
        k: (WAN, "338fb8eedd8f485c9188cf1b1de541721fc81d66", k + "_noise/")
        for k in ("high", "low")
    },
}


TINY_REV = "9055eee0391548d1787938d040a161cbe396bf98"
TINY_HASH = "04766eac0221b5390b985ae3fdcca652cbb4b1e8b82b28ea7ff89dfad1b1a93f"


def fetch(url, path, digest):
    subprocess.run(
        [
            "curl",
            "--fail",
            "--location",
            "--proto",
            "=https",
            "--retry",
            "2",
            "--output",
            path,
            url,
        ],
        check=True,
    )
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != digest:
            raise RuntimeError(f"SHA256 mismatch for {path.name}")


def install_windows(temp):
    if not all(ENGINE.with_name(f).is_file() for f in (ENGINE.name, *WINDOWS_DLLS)):
        stage = temp / "bin"
        stage.mkdir()
        for name, digest in WINDOWS_PACKAGES.items():
            archive = temp / name
            fetch(
                "https://github.com/leejet/stable-diffusion.cpp/releases/download/"
                f"{RELEASE}/{name}",
                archive,
                digest,
            )
            with zipfile.ZipFile(archive) as package:
                for member in package.namelist():
                    if Path(member).name == member and (
                        member == ENGINE.name or member.endswith((".dll", ".txt"))
                    ):
                        package.extract(member, stage)
        for file in stage.iterdir():
            file.replace(ENGINE.parent / file.name)
    missing = windows_missing()
    if missing or not ENGINE.is_file():
        raise RuntimeError("Missing: " + ", ".join(missing or [ENGINE.name]))


def link_windows(source, dest):
    # NTFS hard links need no Developer Mode. Stage cross-volume copies so
    # interrupted copies never appear as complete models.
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        stage = Path(temp) / dest.name
        try:
            os.link(Path(source).resolve(), stage)
        except OSError:
            shutil.copyfile(source, stage)
        stage.replace(dest)


def setup(flux):
    from huggingface_hub import hf_hub_download

    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    MODELS.mkdir(exist_ok=True)
    ENGINE.parent.mkdir(exist_ok=True)
    dylib = ENGINE.with_name("libstable-diffusion.dylib")
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        if os.name == "nt":
            install_windows(Path(temp))
        elif not (ENGINE.is_file() and dylib.is_file()):
            archive = Path(temp) / ARCHIVE
            fetch(
                "https://github.com/leejet/stable-diffusion.cpp/releases/download/"
                f"{RELEASE}/{ARCHIVE}",
                archive,
                DIGEST,
            )
            subprocess.run(
                [
                    "unzip",
                    "-oq",
                    archive,
                    ENGINE.name,
                    dylib.name,
                    "*.txt",
                    "-d",
                    ENGINE.parent,
                ],
                check=True,
            )
        tiny = MODELS / FILES["tae"]
        if not tiny.exists():
            blob = Path(temp) / tiny.name
            fetch(
                f"https://raw.githubusercontent.com/madebyollin/taehv/{TINY_REV}"
                f"/safetensors/{tiny.name}",
                blob,
                TINY_HASH,
            )
            blob.replace(tiny)
    for k, (repo, rev, prefix) in REPOS.items():
        dest = MODELS / FILES[k]
        if (k in FLUX and not flux) or dest.is_file():
            continue
        path = hf_hub_download(repo, prefix + FILES[k], revision=rev, token=False)
        if dest.is_symlink():
            dest.unlink()
        if os.name == "nt":
            link_windows(path, dest)
        else:
            dest.symlink_to(path)
    print("Ready:", ROOT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--flux",
        action="store_true",
        help="Also install optional local portrait models",
    )
    setup(parser.parse_args().flux)
