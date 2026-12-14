"""Estimate upright cat face and return FFmpeg reference framing parameters."""

from math import hypot

import cv2 as cv


def framing(path):
    cv.setNumThreads(3)
    # This downsampled grayscale pyramid is for landmark search only.
    gray = cv.imread(str(path), cv.IMREAD_GRAYSCALE)
    h, w = gray.shape
    scale = 480 / max(w, h)
    width, height = round(w * scale), round(h * scale)
    small = cv.resize(gray, (width, height))
    size = round(hypot(width, height))
    detector = cv.CascadeClassifier(
        cv.data.haarcascades + "haarcascade_frontalcatface_extended.xml"
    )
    hits = []
    for angle in range(0, 360, 15):
        transform = cv.getRotationMatrix2D((width / 2, height / 2), angle, 1)
        transform[:, 2] += [(size - width) / 2, (size - height) / 2]
        search = cv.equalizeHist(cv.warpAffine(small, transform, (size, size)))
        boxes, _, weights = detector.detectMultiScale3(
            search, 1.08, 3, minSize=(60, 60), outputRejectLevels=True
        )
        for (x, y, a, b), score in zip(boxes, weights):
            if score >= 2:
                hits.append(
                    (float(score), angle, int(x + a / 2), int(y + b / 2), int(a))
                )
    if not hits:
        return None
    _, deg, x, y, a = max(hits)
    pad = round(size / scale)
    # In a seated portrait the eyes fall above center. Leave room for the ears.
    side = min(pad, round(1.95 * a / scale))
    left = max(0, min(pad - side, round(x / scale - side / 2)))
    top = max(0, min(pad - side, round((y + 0.14 * a) / scale - side / 2)))
    return {
        "angle": deg,
        "filter": f"rotate=-{deg}*PI/180:ow={pad}:oh={pad},crop={side}:{side}:{left}:{top}",
    }
