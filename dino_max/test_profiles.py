# SPDX-License-Identifier: GPL-3.0-only
"""Offline colour math and calibration tests using synthetic data only."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from PyQt6.QtCore import QPointF, QSettings
from PyQt6.QtWidgets import QInputDialog, QLabel

from .__main__ import Scope, application

app = application()
with TemporaryDirectory() as tmp:

    def settings(*args):
        return QSettings(str(Path(tmp) / "test.ini"), QSettings.Format.IniFormat)

    settings.Format = QSettings.Format
    with patch("dino_max.__main__.QSettings", settings):
        w = Scope()
        w.cam.timer.stop()
        assert w.windowTitle() == "Dino Max"
        assert app.applicationVersion() == "1.0.0"
        assert w.bar.findChild(QLabel, "brand").text() == "Dino Max"
        assert not w.windowIcon().pixmap(64, 64).isNull()
        for index in range(3):
            w.objective.setCurrentIndex(index)
            assert not w.view.factor
            w.view.line = [QPointF(0, 0), QPointF(60, 80)]
            with patch.object(
                QInputDialog, "getDouble", return_value=(100.0 * (index + 1), True)
            ):
                w.calibration()
        w.close()
        w = Scope()
        w.cam.timer.stop()
        assert w.objective.currentIndex() == 2
        for index in range(3):
            w.objective.setCurrentIndex(index)
            assert w.view.factor == index + 1
        w.clear_scale()
        w.objective.setCurrentIndex(0)
        assert w.view.factor == 1
        w.objective.setCurrentIndex(2)
        assert w.view.factor == 0
        rgb = np.full((480, 640, 3), [60, 90, 120], dtype=np.uint8)
        w.display(rgb)
        assert (
            w.hardware.text() == "Development by Marc Maetzener | AM351 | 640 × 480 |"
        )
        assert w.hardware.objectName() == "muted"
        w.cam.fps.emit(29.9)
        assert w.rate.text() == "29.9 fps"
        assert all(
            item.pixmap() is None or item.pixmap().isNull()
            for item in w.bar.findChildren(QLabel)
        )
        assert np.array_equal(rgb, w.current)
        w.color.white()
        print(w.color.hint.text())
        assert not np.array_equal(rgb, w.color.apply(rgb))
        w.color.reset()
        w.color.values[0].setValue(0.5)
        adjusted = w.color.apply(rgb)
        assert np.array_equal(adjusted[:, :, 1:], rgb[:, :, 1:])
        assert adjusted[:, :, 0].mean() < rgb[:, :, 0].mean()
        w.color.values[3].setValue(2)
        assert w.color.apply(rgb).mean() > adjusted.mean()
        w.color.reset()
        assert np.array_equal(w.color.apply(rgb), rgb)
        w.close()
print("PASS profiles, RGB, gamma, white balance, icon")
