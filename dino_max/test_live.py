# SPDX-License-Identifier: GPL-3.0-only
import tempfile
from pathlib import Path
from unittest.mock import patch

import cv2
from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QInputDialog

from .__main__ import ROOT, Scope, application

app = application()
w = Scope()
w.show()
folder = ROOT / "diagnostics"
folder.mkdir(exist_ok=True)
w.folder = Path(tempfile.mkdtemp(dir=folder))
for _ in range(220):
    QTest.qWait(100)
    if w.current is not None:
        break
assert w.current is not None, w.state.text()
w.snap.click()
w.format.setCurrentIndex(1)
w.snap.click()
w.rec.click()
for i in range(40):
    QTest.qWait(100)
    assert w.video is not None, w.state.text()
w.rec.click()
print(w.rate.text(), w.folder, flush=True)
for ext in ("png", "jpg"):
    assert cv2.imread(str(next(w.folder.glob("*." + ext)))).shape == (480, 640, 3)
cap = cv2.VideoCapture(str(next(w.folder.glob("*.avi"))))
print(cap.get(cv2.CAP_PROP_FRAME_COUNT), flush=True)
assert cap.read()[0] and cap.get(cv2.CAP_PROP_FRAME_COUNT) > 40
cap.release()
w.measure.click()
w.cross.click()
w.grid.click()
v = w.view
p = v.area().center().toPoint()
QTest.mousePress(v, Qt.MouseButton.LeftButton, pos=p - QPoint(100, 50))
QTest.mouseRelease(v, Qt.MouseButton.LeftButton, pos=p + QPoint(100, 50))
assert w.calibrate.isEnabled()
with (
    patch.object(w.config, "setValue"),
    patch.object(QInputDialog, "getDouble", return_value=(500.0, True)),
):
    w.calibrate.click()
assert v.label(v.length()) == "500 µm"
w.units.setCurrentIndex(1)
w.sliders[3].setValue(150)
assert v.label(v.length()) == "0.5 mm"
QTest.qWait(200)
v.factor = 0
w.change()
w.grab().save(str(folder / "dino-max.png"))
w.fullscreen()
QTest.qWait(200)
assert w.isFullScreen()
w.escape()
w.close()
print("PASS")
