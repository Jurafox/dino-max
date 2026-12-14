# SPDX-License-Identifier: GPL-3.0-only
from math import hypot

from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QImage, QPainter, QPen
from PyQt6.QtWidgets import QWidget


class View(QWidget):
    measured = pyqtSignal(float)
    toggle = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setMinimumSize(320, 240)
        self.image = QImage()
        self.zoom = 1
        self.cross = self.grid = self.measure = self.drag = False
        self.line = None
        self.factor = 0
        self.unit = "µm"
        self.message = "Gerätesuche …"

    def show_frame(self, frame):
        self.image = QImage(
            frame.data, 640, 480, 1920, QImage.Format.Format_RGB888
        ).copy()
        self.update()

    def area(self):
        scale = min(self.width() / 640, self.height() / 480)
        return QRectF(
            self.width() / 2 - 320 * scale,
            self.height() / 2 - 240 * scale,
            640 * scale,
            480 * scale,
        )

    def pixel(self, pos):
        a = self.area()
        return (pos - a.center()) / (a.width() / 640 * self.zoom) + QPointF(320, 240)

    def length(self):
        if not self.line:
            return 0
        d = self.line[0] - self.line[1]
        return hypot(d.x(), d.y())

    def label(self, px):
        if not self.factor:
            return f"{px:.1f} px"
        value = px * self.factor / (1000 if self.unit == "mm" else 1)
        return f"{value:.5g} {self.unit}"

    def mouseDoubleClickEvent(self, event):
        if not self.measure:
            self.toggle.emit()

    def mousePressEvent(self, event):
        if (
            self.measure
            and not self.image.isNull()
            and self.area().contains(event.position())
        ):
            self.drag = True
            self.line = [self.pixel(event.position())] * 2
            self.update()

    def mouseMoveEvent(self, event):
        if self.drag and self.area().contains(event.position()):
            self.line[1] = self.pixel(event.position())
            self.update()

    def mouseReleaseEvent(self, event):
        if self.drag:
            self.mouseMoveEvent(event)
            self.drag = False
            self.measured.emit(self.length())

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#101316"))
        a = self.area()
        if self.image.isNull():
            p.setPen(QColor("#a6b2bc"))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.message)
            return
        z = self.zoom
        p.setClipRect(a)
        p.drawImage(
            a, self.image, QRectF(320 - 320 / z, 240 - 240 / z, 640 / z, 480 / z)
        )
        c = a.center()
        scale = a.width() / 640 * z
        if self.grid:
            p.setPen(QPen(QColor(230, 250, 255, 105), 1))
            for i in range(-8, 9):
                t = i * 40 * scale
                p.drawLine(c + QPointF(t, -a.height()), c + QPointF(t, a.height()))
                p.drawLine(c + QPointF(-a.width(), t), c + QPointF(a.width(), t))
        if self.cross:
            p.setPen(QPen(QColor("#5df4de"), 1.5))
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                p.drawLine(c + QPointF(dx, dy) * 5, c + QPointF(dx, dy) * 44)
        if self.line and self.measure:
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            start, end = [c + (pt - QPointF(320, 240)) * scale for pt in self.line]
            p.setPen(QPen(QColor("#ffcf69"), 2))
            p.drawLine(start, end)
            for pt in (start, end):
                p.drawEllipse(pt, 4, 4)
            mid = (start + end) / 2
            box = QRectF(
                max(a.left(), min(a.right() - 132, mid.x() - 66)),
                max(a.top(), min(a.bottom() - 28, mid.y() - 38)),
                132,
                28,
            )
            p.fillRect(box, QColor("#191d22"))
            p.drawText(box, Qt.AlignmentFlag.AlignCenter, self.label(self.length()))
