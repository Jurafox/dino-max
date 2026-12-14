# SPDX-License-Identifier: GPL-3.0-only
from datetime import datetime
from time import monotonic

import cv2
import numpy as np


def adjust(rgb, brightness, contrast, saturation):
    if saturation != 100:
        gray = cv2.cvtColor(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
        rgb = cv2.addWeighted(rgb, saturation / 100, gray, 1 - saturation / 100, 0)
    if contrast != 100 or brightness:
        lut = np.clip(
            (np.arange(256) - 128) * contrast / 100 + 128 + brightness, 0, 255
        )
        rgb = cv2.LUT(rgb, lut.astype(np.uint8))
    return rgb


def filename(folder, ext):
    folder.mkdir(exist_ok=True, parents=True)
    return folder / (datetime.now().strftime("Dino_Max_%Y%m%d_%H%M%S_%f.") + ext)


def snapshot(folder, ext, rgb):
    path = filename(folder, ext)
    if not cv2.imwrite(str(path), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)):
        raise OSError("Bild konnte nicht gespeichert werden")
    return path


class Recording:
    def __init__(self, folder):
        self.path = filename(folder, "avi")
        self.writer = cv2.VideoWriter(
            str(self.path), cv2.VideoWriter_fourcc(*"MJPG"), 30, (640, 480)
        )
        if not self.writer.isOpened():
            raise OSError("Video konnte nicht geöffnet werden")
        self.start = monotonic()
        self.frames = 0

    def add(self, rgb):
        target = int((monotonic() - self.start) * 30) + 1
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        while self.frames < target:
            self.writer.write(bgr)
            self.frames += 1

    def close(self):
        self.writer.release()
        if not self.path.stat().st_size:
            raise OSError("Leere Videodatei")
