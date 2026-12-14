# SPDX-License-Identifier: GPL-3.0-only
"""Exercise device discovery and stream restart without accessing USB."""
from unittest.mock import Mock, patch

from PyQt6.QtCore import QByteArray, QProcess

from .__main__ import Scope, application
from .device import SIZE


def main():
    app = application()
    window = Scope()
    cam = window.cam
    cam.timer.stop()
    cam.proc = Mock()
    cam.proc.state.return_value = QProcess.ProcessState.NotRunning
    dev = Mock()
    dev.read_text.return_value = "PRODUCT=cdef/7640/100"
    with patch("dino_max.device.Path.glob", return_value=[dev]) as devices:
        cam.poll()
        cam.proc.readAllStandardOutput.return_value = QByteArray(bytes([80]) * (SIZE + 10))
        cam.read()
        assert window.current.mean() == 80
        cam.finished()
        assert window.current is None and window.color.temporal.level is None
        cam.poll()
        assert cam.proc.start.call_count == 1
        cam.retry = 0
        devices.return_value = []
        cam.poll()
        assert cam.proc.start.call_count == 1
        devices.return_value = [dev]
        cam.poll()
        assert cam.proc.start.call_count == 2
        cam.proc.readAllStandardOutput.return_value = QByteArray(bytes([110]) * SIZE)
        cam.read()
        assert not cam.buf and window.current.mean() == 110
    window.close()
    print("PASS simulated disconnect and reconnect")


if __name__ == "__main__":
    main()
