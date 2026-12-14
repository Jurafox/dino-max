# SPDX-License-Identifier: GPL-3.0-only
"""Synthetic measurement and media round trip without a camera."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import cv2
import numpy as np
from PyQt6.QtCore import QPointF

from .__main__ import Scope, application
from .media import Recording, snapshot


def main():
    app = application()
    window = Scope()
    window.cam.timer.stop()
    view = window.view
    view.line = [QPointF(10, 10), QPointF(70, 90)]
    view.factor = 5
    for view.zoom in (1, 2, 4):
        assert view.length() == 100
        view.unit = "µm"
        assert view.label(view.length()) == "500 µm"
        view.unit = "mm"
        assert view.label(view.length()) == "0.5 mm"
    rgb = np.full((480, 640, 3), [60, 100, 150], np.uint8)
    with TemporaryDirectory() as folder:
        for ext in ("png", "jpg"):
            path = snapshot(Path(folder), ext, rgb)
            assert np.allclose(cv2.imread(str(path))[:, :, ::-1], rgb, atol=2)
        with patch("dino_max.media.monotonic", side_effect=[0, 0.2]):
            video = Recording(Path(folder))
            video.add(rgb)
            video.close()
        reader = cv2.VideoCapture(str(video.path))
        assert reader.get(cv2.CAP_PROP_FRAME_COUNT) >= 6
        assert np.allclose(reader.read()[1][:, :, ::-1], rgb, atol=5)
        reader.release()
    window.close()
    print("PASS distance, zoom, units, PNG, JPEG and MJPEG")


if __name__ == "__main__":
    main()
