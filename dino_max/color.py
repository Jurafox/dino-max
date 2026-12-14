# SPDX-License-Identifier: GPL-3.0-only
"""RGB controls applied before contrast and saturation."""

from collections import deque

import cv2
import numpy as np
from PyQt6.QtWidgets import (
    QCheckBox,
    QDialog,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QLabel,
    QPushButton,
)


class TemporalFilter:
    """Causal RGB processing on fixed-size camera frames."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.level = None
        self.frames = deque()
        self.total = None

    def apply(self, rgb, stabilize, count):
        if stabilize:
            # Area sampling avoids selecting a single Bayer phase.
            small = cv2.resize(rgb, (40, 30), interpolation=cv2.INTER_AREA)
            light = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)
            level = float(np.clip(light, 8, 245).mean())
            if self.level is None or not 0.55 < level / self.level < 1.8:
                self.reset()
                self.level = level
            else:
                self.level += 0.10 * (level - self.level)
                gain = min(1.4, max(0.7, self.level / level))
                rgb = cv2.convertScaleAbs(rgb, alpha=gain)

        if count == 1:
            return rgb
        if self.total is None:
            self.total = np.zeros_like(rgb, dtype=np.uint16)
        if len(self.frames) == count:
            self.total -= self.frames.popleft()
        self.frames.append(rgb)
        self.total += rgb
        if len(self.frames) == 1:
            return rgb
        average = cv2.convertScaleAbs(self.total, alpha=1 / len(self.frames))

        # Ignore global brightness shifts when identifying moving edges.
        delta = cv2.mean(rgb)[:3]
        offset = tuple(a - b for a, b in zip(delta, cv2.mean(average)))
        diff = cv2.absdiff(rgb, cv2.add(average, offset))
        moving = cv2.bitwise_not(cv2.inRange(diff, (0, 0, 0), (12, 12, 12)))
        cv2.copyTo(rgb, cv2.dilate(moving, None), average)
        return average


class ColorDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Farbe und Belichtung")
        self.setMinimumWidth(345)
        layout = QFormLayout(self)
        self.values = []
        for name in ("Rot", "Grün", "Blau", "Gamma"):
            box = QDoubleSpinBox()
            box.setRange(0.25, 4)
            box.setSingleStep(0.05)
            box.setValue(1)
            box.valueChanged.connect(self.rebuild)
            self.values.append(box)
            layout.addRow(name, box)
        self.auto = QCheckBox("Automatische Belichtung am Sensor")
        layout.addRow(self.auto)
        self.temporal = TemporalFilter()
        self.flicker = QCheckBox("Anti-Flicker (adaptiv)")
        self.flicker.setChecked(True)
        self.flicker.setToolTip("Stabilisiert die Helligkeit in Livebild, Foto und Video.")
        layout.addRow(self.flicker)
        self.average = QComboBox()
        self.average.addItems(["Aus", "2 Bilder", "4 Bilder", "8 Bilder"])
        self.average.setToolTip("Für ruhige Motive. Bewegte Bereiche bleiben möglichst aktuell.")
        layout.addRow("Bildmittelung", self.average)
        self.flicker.toggled.connect(self.temporal.reset)
        self.average.currentIndexChanged.connect(self.temporal.reset)
        self.auto.toggled.connect(self.temporal.reset)
        self.balance = QPushButton("Weissabgleich übernehmen")
        self.balance.clicked.connect(self.white)
        layout.addRow(self.balance)
        self.hint = QLabel("Eine neutrale graue Fläche in die Bildmitte legen.")
        self.hint.setWordWrap(True)
        layout.addRow(self.hint)
        reset = QPushButton("Zurücksetzen")
        reset.clicked.connect(self.reset)
        layout.addRow(reset)
        self.raw = self.lut = None

    def reset(self):
        for box in self.values:
            box.setValue(1)
        self.auto.setChecked(False)
        self.flicker.setChecked(True)
        self.temporal.reset()
        self.average.setCurrentIndex(0)

    def white(self):
        if self.raw is None:
            self.hint.setText("Kein Livebild verfügbar.")
            return
        patch = self.raw[200:280, 280:360]
        valid = patch[(patch.min(axis=2) > 8) & (patch.max(axis=2) < 248)]
        if len(valid) < 3200:
            self.hint.setText("Referenz zu hell oder zu dunkel.")
            return
        channels = np.median(valid, axis=0)
        gains = channels.mean() / channels
        if min(gains) < 0.25 or max(gains) > 4:
            self.hint.setText("Keine neutrale Referenz erkannt.")
            return
        for box, gain in zip(self.values, gains):
            box.setValue(float(gain))
        self.hint.setText("RGB-Werte aus den mittleren 80 × 80 Pixeln übernommen.")

    def rebuild(self):
        r, g, b, gamma = [box.value() for box in self.values]
        ramp = np.arange(256)[:, None] * np.array([r, g, b]) / 255
        self.lut = (
            np.rint(255 * np.minimum(1, ramp) ** (1 / gamma))
            .astype(np.uint8)
            .reshape(256, 1, 3)
        )

    def apply(self, frame):
        self.raw = frame
        frame = self.temporal.apply(
            frame, self.flicker.isChecked(), 1 << self.average.currentIndex()
        )
        return frame if self.lut is None else cv2.LUT(frame, self.lut)
