# SPDX-License-Identifier: GPL-3.0-only
import sys
from pathlib import Path

import cv2
from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtGui import QIcon, QImage, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMainWindow,
    QPushButton,
    QSlider,
    QVBoxLayout,
)

from .color import ColorDialog
from .device import ROOT, Camera
from .media import Recording, adjust, snapshot
from .view import View


def label(text, name=""):
    widget = QLabel(text)
    widget.setObjectName(name)
    return widget


def button(text, callback, check=False, name=""):
    b = QPushButton(text)
    b.setObjectName(name)
    b.setCheckable(check)
    b.clicked.connect(callback)
    return b


def row(layout, *widgets):
    line = QHBoxLayout()
    for w in widgets:
        if w is None:
            line.addStretch()
        else:
            line.addWidget(w)
    layout.addLayout(line)


class Scope(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dino Max")
        self.resize(1240, 810)
        self.config = QSettings(
            str(Path.home() / ".config" / "dino-max" / "settings.ini"),
            QSettings.Format.IniFormat,
        )
        self.folder = Path(
            self.config.value("folder", str(Path.home() / "Pictures" / "Dino Max"))
        )
        self.current = self.video = None
        self.view = View()
        self.color = ColorDialog(self)
        self.objective = QComboBox()
        self.objective.addItems(["Objektiv 1", "Objektiv 2", "Objektiv 3"])
        self.objective.setCurrentIndex(self.config.value("objective", 0, int))
        self.objective.currentIndexChanged.connect(self.switch_profile)
        self.view.factor = self.config.value(self.profile_key(), 0.0, float)
        self.setCentralWidget(QFrame())
        self.layout_main = main = QVBoxLayout(self.centralWidget())
        main.setSpacing(12)
        self.bar = QFrame(objectName="bar")
        top = QHBoxLayout(self.bar)
        self.snap = button("Foto", self.photo, name="capture")
        self.format = QComboBox()
        self.format.addItems(["PNG", "JPEG"])
        self.rec = button("●  Video", self.record, True, "record")
        self.full = button("Vollbild   F11", self.fullscreen)
        self.choose = button("Ordner …", self.location)
        self.choose.setToolTip(str(self.folder))
        row(
            top,
            label("Dino Max", "brand"),
            None,
            self.snap,
            self.format,
            self.rec,
            self.choose,
            self.full,
        )
        main.addWidget(self.bar)
        center = QHBoxLayout()
        main.addLayout(center, 1)
        center.addWidget(self.view, 1)
        self.panel = QFrame(objectName="panel")
        self.panel.setFixedWidth(270)
        center.addWidget(self.panel)
        panel = QVBoxLayout(self.panel)
        panel.setContentsMargins(16, 16, 16, 16)
        panel.setSpacing(8)
        reset = button("Standard", self.reset)
        row(
            panel,
            label("BILD", "title"),
            None,
            button("Farbe …", self.color.show),
            reset,
        )
        self.sliders = []
        for name, low, high, start in [
            ("Helligkeit", -128, 128, 0),
            ("Kontrast", 0, 300, 100),
            ("Sättigung", 0, 200, 100),
            ("Digitalzoom", 100, 800, 100),
        ]:
            readout = label("", "value")
            row(panel, label(name), None, readout)
            s = QSlider(Qt.Orientation.Horizontal)
            s.setRange(low, high)
            s.setAccessibleName(name)
            s.valueChanged.connect(
                lambda v, out=readout, n=name: out.setText(
                    f"{v / 100:.2f}×"
                    if n == "Digitalzoom"
                    else str(v) + ("" if n == "Helligkeit" else "%")
                )
            )
            s.setValue(start + 1)
            s.setValue(start)
            s.valueChanged.connect(self.change)
            self.sliders.append(s)
            panel.addWidget(s)
        panel.addSpacing(10)
        panel.addWidget(label("MESSWERKZEUGE", "title"))
        panel.addWidget(self.objective)
        self.cross = button("Fadenkreuz", self.change, True)
        self.grid = button("Raster", self.change, True)
        row(panel, self.cross, self.grid)
        self.spacing = label("", "muted")
        panel.addWidget(self.spacing)
        self.measure = button("Strecke messen", self.change, True)
        self.units = QComboBox()
        self.units.addItems(["µm", "mm"])
        self.units.currentTextChanged.connect(self.change)
        row(panel, self.measure, self.units)
        self.result = label("", "value")
        panel.addWidget(self.result)
        self.calibrate = button("Kalibrieren", self.calibration)
        self.clear = button("Löschen", self.clear_scale)
        row(panel, self.calibrate, self.clear)
        self.scale = label("", "muted")
        self.scale.setWordWrap(True)
        panel.addWidget(self.scale)
        panel.addStretch()
        self.path = label("", "muted")
        self.path.setWordWrap(True)
        self.path.setFixedWidth(236)
        panel.addWidget(self.path)
        self.show_path()
        self.state = label("Gerätesuche …")
        self.hardware = label("", "muted")
        self.rate = label("— fps", "value")
        self.note = label("", "muted")
        self.note.setMinimumWidth(0)
        self.note.setMaximumWidth(410)
        self.footer = QFrame()
        row(
            QHBoxLayout(self.footer),
            self.state,
            None,
            self.note,
            None,
            self.hardware,
            self.rate,
        )
        main.addWidget(self.footer)
        self.view.measured.connect(self.change)
        self.view.toggle.connect(self.fullscreen)
        for key, fn in [
            ("F11", self.fullscreen),
            ("Esc", self.escape),
            ("Ctrl+S", self.snap.click),
            ("Ctrl+R", self.rec.click),
        ]:
            QShortcut(key, self, activated=fn)
        self.change()
        self.status("Gerätesuche …")
        self.cam = Camera()
        self.color.auto.toggled.connect(self.cam.exposure)
        self.cam.status.connect(self.status)
        self.cam.frame.connect(self.display)
        self.cam.fps.connect(lambda f: self.rate.setText(f"{f:.1f} fps"))

    def show_path(self):
        self.path.setText(
            self.path.fontMetrics().elidedText(
                str(self.folder), Qt.TextElideMode.ElideMiddle, 230
            )
        )
        self.path.setToolTip(str(self.folder))
        self.choose.setToolTip(str(self.folder))

    def location(self):
        path = QFileDialog.getExistingDirectory(
            self,
            "Speicherordner",
            str(self.folder),
            QFileDialog.Option.ShowDirsOnly | QFileDialog.Option.DontUseNativeDialog,
        )
        if path:
            self.folder = Path(path)
            self.config.setValue("folder", path)
            self.show_path()

    def reset(self):
        for s, v in zip(self.sliders, [0, 100, 100, 100]):
            s.setValue(v)

    def change(self, *_):
        v = self.view
        v.zoom = self.sliders[3].value() / 100
        v.cross, v.grid, v.measure = [
            b.isChecked() for b in (self.cross, self.grid, self.measure)
        ]
        v.setCursor(
            Qt.CursorShape.CrossCursor if v.measure else Qt.CursorShape.ArrowCursor
        )
        v.unit = self.units.currentText()
        self.spacing.setText("Rasterabstand   " + v.label(40))
        self.result.setText(
            v.label(v.length())
            if v.length() and v.measure
            else "Linie im Bild ziehen"
            if v.measure
            else "Keine Messung"
        )
        self.calibrate.setEnabled(bool(v.length() and v.measure))
        self.clear.setEnabled(bool(v.factor))
        self.scale.setText(
            f"{v.factor:.6g} µm/px · Bei optischer Änderung neu kalibrieren."
            if v.factor
            else "Für die Kalibrierung eine bekannte Referenzstrecke messen."
        )
        v.update()

    def profile_key(self):
        return f"profiles/{self.objective.currentIndex() + 1}/um_per_pixel"

    def switch_profile(self, index):
        self.config.setValue("objective", index)
        self.view.factor = self.config.value(self.profile_key(), 0.0, float)
        self.view.line = None
        self.view.drag = False
        self.change()

    def calibration(self):
        value, ok = QInputDialog.getDouble(
            self,
            "Kalibrierung",
            f"Referenz für {self.view.length():.2f} px in {self.view.unit}",
            1,
            0.000001,
            1e8,
            6,
        )
        if ok:
            self.view.factor = (
                value * (1000 if self.view.unit == "mm" else 1) / self.view.length()
            )
            self.config.setValue(self.profile_key(), self.view.factor)
            self.config.sync()
            self.change()

    def clear_scale(self):
        self.view.factor = 0
        self.config.remove(self.profile_key())
        self.config.sync()
        self.change()

    def fullscreen(self):
        enter = not self.isFullScreen()
        for widget in (self.panel, self.bar, self.footer):
            widget.setVisible(not enter)
        self.showFullScreen() if enter else self.showNormal()

    def escape(self):
        if self.isFullScreen():
            self.fullscreen()

    def status(self, text):
        connected = text == "Verbunden"
        self.state.setText("●  " + text)
        self.state.setStyleSheet("color:" + ("#60dfbf" if connected else "#efc579"))
        self.snap.setEnabled(connected)
        self.rec.setEnabled(connected)
        if not connected:
            if self.video:
                self.record(False)
            self.current = None
            self.color.raw = None
            self.color.temporal.reset()
            self.view.image = QImage()
            self.view.line = None
            self.view.drag = False
            self.view.message = text
            self.hardware.setText("Development by Marc Maetzener | AM351 | — |")
            self.rate.setText("— fps")
            self.change()

    def display(self, frame):
        self.current = adjust(
            self.color.apply(frame), *(s.value() for s in self.sliders[:3])
        )
        height, width = self.current.shape[:2]
        self.hardware.setText(
            f"Development by Marc Maetzener | AM351 | {width} × {height} |"
        )
        self.view.show_frame(self.current)
        if self.video:
            try:
                self.video.add(self.current)
                self.rec.setText(f"■  Stopp  {self.video.frames // 30} s")
            except (OSError, cv2.error) as e:
                self.record(False)
                self.note.setText(str(e))

    def photo(self):
        try:
            ext = "png" if self.format.currentIndex() == 0 else "jpg"
            self.note.setText(snapshot(self.folder, ext, self.current).name)
        except (OSError, cv2.error) as e:
            self.note.setText(str(e))

    def record(self, on):
        try:
            if on:
                self.video = Recording(self.folder)
            elif self.video:
                self.video.close()
                self.note.setText(self.video.path.name)
        except (OSError, cv2.error) as e:
            self.note.setText(str(e))
            on = False
        if not on:
            self.video = None
            self.rec.setChecked(False)
            self.rec.setText("●  Video")
        self.choose.setEnabled(not on)

    def closeEvent(self, event):
        self.cam.close()
        self.record(False)
        self.config.sync()
        event.accept()


def application():
    app = QApplication(["Dino Max"])
    app.setApplicationName("Dino Max")
    app.setApplicationVersion((ROOT / "VERSION").read_text().strip())
    app.setDesktopFileName("dino-max")
    app.setWindowIcon(QIcon(str(ROOT / "microscope.svg")))
    app.setStyleSheet((ROOT / "dino_max/style.qss").read_text())
    return app


if __name__ == "__main__":
    app = application()
    scope = Scope()
    scope.show()
    sys.exit(app.exec())
