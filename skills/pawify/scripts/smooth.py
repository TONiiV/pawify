"""Interpolate a generated silent loop with RIFE, including the wrap to frame 0."""

import subprocess
from pathlib import Path

import cv2 as cv
import numpy as np
import onnxruntime as rt


def smooth(video: Path, dest: Path, model: Path, grade: str | None = None):
    rt.disable_telemetry_events()
    opts = rt.SessionOptions()
    opts.intra_op_num_threads = 3
    opts.inter_op_num_threads = 1
    opts.graph_optimization_level = rt.GraphOptimizationLevel.ORT_ENABLE_EXTENDED
    net = rt.InferenceSession(str(model), opts, providers=["CPUExecutionProvider"])
    cap = cv.VideoCapture(str(video))
    count = int(cap.get(cv.CAP_PROP_FRAME_COUNT))
    width, height = (
        int(cap.get(v)) for v in (cv.CAP_PROP_FRAME_WIDTH, cv.CAP_PROP_FRAME_HEIGHT)
    )
    if count <= 0 or width % 32 or height % 32:
        raise ValueError("Empty clip or dimensions not divisible by 32")
    # Keep every real frame. For the default 48 frames, insert two intermediate
    # samples per pair, giving exactly 144 frames across 5 seconds.
    k = 3 if count < 60 else 2
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{height}",
        "-framerate",
        f"{count * k}/5",
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-threads",
        "3",
        "-preset",
        "medium",
        "-crf",
        "14",
        "-movflags",
        "+faststart",
        dest,
    ]
    if grade:
        cmd[-1:-1] = ["-vf", grade]

    def read():
        ok, frame = cap.read()
        if not ok:
            raise RuntimeError("Truncated input video")
        return (
            np.ascontiguousarray(
                frame[:, :, ::-1].transpose(2, 0, 1)[None], dtype=np.float32
            )
            / 255
        )

    first = previous = read()
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:

        def emit(arr):
            rgb = (arr[0].transpose(1, 2, 0) * 255 + 0.5).clip(0, 255).astype(np.uint8)
            encoder.stdin.write(rgb.tobytes())

        for i in range(count):
            nxt = first if i + 1 == count else read()
            emit(previous)
            for j in range(1, k):
                sample = net.run(
                    None,
                    {
                        "img0": previous,
                        "img1": nxt,
                        "timestep": np.array([j / k], np.float32),
                    },
                )[0]
                emit(sample)
            previous = nxt
        cap.release()
    if encoder.returncode:
        raise RuntimeError("Could not encode interpolated frames")
