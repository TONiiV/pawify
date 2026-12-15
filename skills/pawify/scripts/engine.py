"""Local still and video inference. All paths are outside the skill directory."""

import errno
import os
import subprocess
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

ROOT = (
    Path(os.environ.get("PAWIFY_HOME", Path.home() / ".local/share/pawify"))
    .expanduser()
    .resolve()
)
ENGINE = ROOT / "engine" / ("sd-cli.exe" if os.name == "nt" else "sd-cli")
MODELS = ROOT / "models"
STATES = ("idle", "work", "waiting", "happy")
FLUX = ("klein", "qwen", "ae")
VIDEO = ("high", "low", "tae", "t5", "rife")
FILES = {
    "klein": "flux-2-klein-4b-Q8_0.gguf",
    "qwen": "Qwen3-4B-Q5_K_M.gguf",
    "ae": "flux2-vae.safetensors",
    "t5": "umt5-xxl-encoder-Q5_K_M.gguf",
    "tae": "taew2_1.safetensors",
    "rife": "rife49.onnx",
    **{
        k: f"wan2.2_i2v_A14b_{k}_noise_lightx2v_4step-Q4_0.gguf"
        for k in ("high", "low")
    },
}
COMMON = (
    "Make a new professional studio photograph of the exact same pet in the reference photo. "
    "Preserve the animal's breed, distinct facial markings, eye color, coat and proportions. "
    "Completely solid pure black backdrop. Photorealistic detailed fur, soft studio portrait lighting. "
)
STILLS = {
    "idle": COMMON
    + "The animal is now sitting upright facing forward, looking straight at the camera. "
    "Symmetrical passport photo, centered head, both ears fully inside the picture with black space "
    "above them. Head and upper chest visible. Closed mouth, relaxed, alert eyes. No props.",
    "work": COMMON
    + "The same pet is now an office worker, sitting upright on the left, in three-quarter profile "
    "facing right, wearing dark over-ear headphones, typing with both front paws on the keyboard "
    "of an open slim grey laptop at the right edge, gazing at its screen. Both furry paws are visible "
    "in the middle of the picture. Side view, medium shot of entire head, ears, shoulders and paws. "
    "Light gray desk along the bottom, black background, no clothing.",
    "waiting": COMMON
    + "The same pet is seated at a light gray desk facing forward. It curiously looks down "
    "at a clear glass ball between its two front paws. A swirl of blue light inside the "
    "crystal ball shines softly on its chin and paws. Show both ears, head, upper chest and "
    "both furry paws. Center the blue orb below its chin in the lower third. No clothes.",
    "happy": COMMON
    + "The same pet is sitting upright, hugging a soft golden yellow five-pointed star "
    "cushion against its chest with both front paws. Happy contented eyes, cheek resting "
    "against the top of the star. Show both ears, head, chest, both paws and the whole star "
    "inside the middle of the square. No other objects, no clothes.",
}
MOTION = {
    "idle": "Fixed camera. The seated pet breathes gently, slowly blinks both eyes, turns its head slightly "
    "to look to the left, then looks back at the viewer, ears twitch subtly. Mouth stays closed. "
    "Natural, calm, lifelike motion against a solid black background. Static framing.",
    "work": "Static camera. The pet is busy typing on the laptop keyboard with both front paws. The two "
    "furry paws quickly lift and tap the keys alternately in short bursts, pause, then type again. "
    "The pet glances down at the keyboard, blinks and looks back up at the laptop screen, wearing "
    "headphones. The desk, laptop and black background stay perfectly still. Realistic video.",
    "waiting": "Locked-off close portrait of the pet watching the crystal ball. "
    "The pet slowly tilts its head to one side with curiosity, following the light with its eyes, "
    "blinks once and gently straightens its head. Within the clear glass orb, a soft blue spiral of "
    "light swirls slowly and gently pulses, faintly lighting the pet's chin. Both furry paws stay "
    "resting against the ball. The sphere and table are stationary. Natural motion, black studio background, "
    "fixed framing, seamless loop.",
    "happy": "The pet gently squeezes the yellow star plush against its chest with both "
    "front paws. Eyes slowly close in bliss as the happy pet tilts its head to the side and rubs its "
    "cheek against the top of the star, then lifts its head and opens its eyes again. "
    "Mouth stays closed. Both paws hold the same five-pointed yellow star the entire time. "
    "Photorealistic video. Static camera, fixed framing, pure black background. Seamless loop.",
}


WINDOWS_DLLS = (
    "ggml.dll",
    "ggml-base.dll",
    "ggml-cpu-x64.dll",
    "ggml-cuda.dll",
    "stable-diffusion.dll",
    "libsharpyuv.dll",
    "libwebp.dll",
    "libwebpdemux.dll",
    "libwebpmux.dll",
    "webm.dll",
    "cublas64_12.dll",
    "cublasLt64_12.dll",
    "cudart64_12.dll",
)


def windows_missing():
    missing = [name for name in WINDOWS_DLLS if not ENGINE.with_name(name).is_file()]
    if not missing and ENGINE.is_file():
        try:
            devices = subprocess.check_output(
                [ENGINE, "--list-devices"], stderr=subprocess.DEVNULL, timeout=30
            )
        except (OSError, subprocess.SubprocessError):
            return ["working sd-cli.exe (check NVIDIA driver and VC++ x64 runtime)"]
        if not any(row.split(b"\t")[0] == b"CUDA0" for row in devices.splitlines()):
            missing.append("CUDA0 (check NVIDIA GPU and driver)")
    return missing


def ffmpeg(*args):
    subprocess.run(
        ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *args], check=True
    )


def model(name):
    file = MODELS / FILES[name]
    if not file.is_file():
        raise FileNotFoundError(f"Missing {file.name}. Run pawify setup first.")
    return file


@contextmanager
def render_lock():
    with (ROOT / "render.lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            # Lock byte zero even for an empty file. LK_LOCK times out after 10s.
            lock.seek(0)
            while True:
                try:
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError as exc:
                    if exc.errno != errno.EACCES:
                        raise
                    time.sleep(0.25)
            try:
                yield {}
            finally:
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX)
            yield {"pass_fds": (lock.fileno(),)}


def infer(out, args, size, seed):
    cmd = [
        ENGINE,
        *args,
        *(["--backend", "cuda0"] if os.name == "nt" else []),
        "-W",
        str(size),
        "-H",
        str(size),
        "--seed",
        str(seed),
        "--sampling-method",
        "euler",
        "--cfg-scale",
        "1",
        "--mmap",
        "--attn-type",
        "flash",
        "--params-backend",
        "disk",
        "--max-vram",
        "6" if os.name == "nt" else "11",
        "--disable-image-metadata",
        "-o",
        out,
    ]
    log_path = ROOT / "inference.log"
    with render_lock() as options, log_path.open("w") as log:
        proc = subprocess.run(
            cmd,
            check=False,
            stdout=log,
            stderr=subprocess.STDOUT,
            **options,
        )
    if proc.returncode:
        raise RuntimeError(f"Inference exited {proc.returncode}. See {log_path}")


def portrait_prompts(identity):
    if not identity:
        return STILLS
    subject = (
        f"A professional studio photograph of {identity} from the reference photo. "
        "Preserve the same animal's facial features, markings and natural proportions. "
        "Black seamless studio background. Soft warm lighting and sharp catchlights in both eyes. "
    )
    poses = {
        "idle": "Front view, close head-and-shoulders portrait, calmly looking straight at the camera. "
        "Fill the frame from chest up with a little room above the head.",
        "work": "The animal sits on the left in three-quarter profile facing right wearing black headphones. "
        "Both front paws rest on the keyboard of an open slim silver laptop at right. "
        "Medium shot from chest up, grey desk along bottom. Show head and paws.",
        "waiting": "Front view, the animal looks down at a glowing blue crystal ball held between both front paws "
        "on a grey table. Swirling luminous blue light in the glass orb softly illuminates the face. "
        "Close-up from chest up, head and paws in frame.",
        "happy": "Front view of the same smiling animal hugging a bright yellow five-pointed star plush toy "
        "against its chest with both paws. Eyes softly closed, cheek resting on the soft yellow star. "
        "Close up portrait from chest up, entire head and star in frame.",
    }
    return {state: subject + pose for state, pose in poses.items()}


def motion_prompts(identity):
    if not identity:
        return MOTION
    return {
        state: f"Keep the same appearance throughout: {identity}. " + action
        for state, action in MOTION.items()
    }


def still(source, out, state, seed, *, prompt=None):
    infer(
        out,
        [
            "--diffusion-model",
            model("klein"),
            "--llm",
            model("qwen"),
            "--vae",
            model("ae"),
            "-r",
            source,
            "-p",
            prompt or STILLS[state],
            "--steps",
            "4",
        ],
        640,
        seed,
    )


def animate(folder, state, seed, size=288, frames=49, *, grade=None, motion=None):
    start = folder / (state + ".png")
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        raw = Path(temp) / "%03d.png"
        infer(
            raw,
            [
                "-M",
                "vid_gen",
                "--diffusion-model",
                model("low"),
                "--high-noise-diffusion-model",
                model("high"),
                "--taesd",
                model("tae"),
                "--t5xxl",
                model("t5"),
                "-i",
                start,
                "--end-img",
                start,
                "-p",
                motion or MOTION[state],
                "--steps",
                "2",
                "--high-noise-steps",
                "2",
                "--flow-shift",
                "5",
                "--video-frames",
                str(frames),
                "--fps",
                "16",
            ],
            size,
            seed,
        )
        if len(list(raw.parent.glob("*.png"))) != frames:
            raise RuntimeError("Incomplete video frame sequence")
        # First and last images condition the same pose. Drop the duplicated endpoint.
        ffmpeg(
            "-framerate",
            f"{frames - 1}/5",
            "-i",
            raw,
            "-frames:v",
            str(frames - 1),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-preset",
            "medium",
            "-crf",
            "14",
            "-movflags",
            "+faststart",
            raw.parent / "render.mp4",
        )
        from smooth import smooth

        mp4 = raw.parent / (state + ".mp4")
        smooth(raw.parent / "render.mp4", mp4, model("rife"), grade)
        mp4.replace(folder / mp4.name)
