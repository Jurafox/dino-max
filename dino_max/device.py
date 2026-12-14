# SPDX-License-Identifier: GPL-3.0-only
"""Only this module knows the external driver and its wire format."""

import os
from pathlib import Path
from time import monotonic

import numpy as np
from PyQt6.QtCore import QObject, QProcess, QProcessEnvironment, QTimer, pyqtSignal

ROOT = Path(__file__).resolve().parents[1]
SIZE = 640 * 480 * 3


class Camera(QObject):
    frame = pyqtSignal(object)
    status = pyqtSignal(str)
    fps = pyqtSignal(float)

    def __init__(self):
        super().__init__()
        self.proc = QProcess(self)
        env = QProcessEnvironment.systemEnvironment()
        env.insert("DINO_MAX_CONTROL", "1")
        self.proc.setProcessEnvironment(env)
        self.auto = False
        self.proc.errorOccurred.connect(self.failure)
        self.proc.readyReadStandardOutput.connect(self.read)
        self.proc.readyReadStandardError.connect(self.log)
        self.proc.finished.connect(self.finished)
        self.retry = 0
        self.closing = False
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.timer.start(500)

    def poll(self):
        now = monotonic()
        if self.proc.state() != QProcess.ProcessState.NotRunning:
            if now - self.last > (3 if self.streaming else 18):
                self.error = "Kein Bildsignal"
                self.proc.terminate()
            return
        if now < self.retry:
            return
        # Match the kernel USB product entry, including arbitrary revisions.
        for p in Path("/sys/bus/usb/devices").glob("*/uevent"):
            try:
                if "PRODUCT=cdef/7640/" in p.read_text():
                    break
            except OSError:
                continue
        else:
            self.status.emit("Mikroskop anschliessen")
            return
        self.buf = bytearray()
        self.streaming = False
        self.error = "Verbindung getrennt"
        self.last = now
        self.status.emit("Kamera startet …")
        self.proc.start(str(ROOT / "driver" / "dino"), ["live"])

    def exposure(self, enabled):
        self.auto = enabled
        if self.proc.state() == QProcess.ProcessState.Running and self.streaming:
            self.proc.write(b"A" if enabled else b"M")

    def failure(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self.retry = monotonic() + 5
            self.status.emit("Treiber fehlt oder ist nicht ausführbar")

    def log(self):
        text = bytes(self.proc.readAllStandardError()).decode(errors="replace")
        if os.environ.get("DINO_MAX_DEBUG"):
            print(text, end="", flush=True)
        if "ERROR_ACCESS" in text:
            self.error = "USB-Zugriff verweigert"
        elif "ERROR_BUSY" in text:
            self.error = "Mikroskop belegt"

    def read(self):
        self.buf.extend(self.proc.readAllStandardOutput().data())
        while len(self.buf) >= SIZE:
            frame = np.frombuffer(self.buf[:SIZE], np.uint8).reshape(480, 640, 3)
            del self.buf[:SIZE]
            self.last = monotonic()
            if not self.streaming:
                self.streaming = True
                self.start = self.last
                self.frames = 0
                self.status.emit("Verbunden")
                if self.auto:
                    self.exposure(True)
            self.frames += 1
            dt = self.last - self.start
            if dt >= 1:
                self.fps.emit(self.frames / dt)
                self.frames = 0
                self.start = self.last
            self.frame.emit(frame)

    def finished(self):
        self.retry = monotonic() + 3
        if not self.closing:
            self.status.emit(self.error)

    def close(self):
        self.closing = True
        self.timer.stop()
        if self.proc.state() != QProcess.ProcessState.NotRunning:
            self.proc.terminate()
            if not self.proc.waitForFinished(1500):
                self.proc.kill()
                self.proc.waitForFinished()
