# SPDX-License-Identifier: GPL-3.0-only
"""Hardware-only endurance check. Starts counting with first displayed frame."""

from datetime import datetime
from time import monotonic

from PyQt6.QtCore import QTimer

from .__main__ import ROOT, Scope, application

app = application()
w = Scope()
w.show()
(ROOT / "diagnostics").mkdir(exist_ok=True)
log = (ROOT / "diagnostics" / datetime.now().strftime("live-%Y%m%d-%H%M%S.log")).open(
    "x", buffering=1
)
start = last = previous = None
frames = same = 0
gap = 0
minute = 1
passed = False


def report(*args):
    print(datetime.now().isoformat(timespec="seconds"), *args, file=log)


def state(text):
    report(text)
    if start is not None and text != "Verbunden":
        report("FAIL disconnect")
        w.close()


def frame(rgb):
    global start, last, previous, frames, gap, minute, passed, same
    now = monotonic()
    if start is None:
        start = last = now
        report("START", w.cam.proc.processId())
    gap = max(gap, now - last)
    last = now
    sample = rgb[::16, ::16].tobytes()
    same += int(sample == previous)
    previous = sample
    frames += 1
    elapsed = now - start
    if elapsed >= minute * 60:
        report(
            f"{elapsed:.3f}s frames={frames} fps={(frames - 1) / elapsed:.3f} max_gap={gap:.4f}s identical={same}"
        )
        minute += 1
    if elapsed >= 1800 and not passed:
        passed = gap < 3 and same < frames // 2
        report("PASS" if passed else "FAIL")
        QTimer.singleShot(0, w.close)


w.cam.status.connect(state)
w.cam.frame.connect(frame)
QTimer.singleShot(25000, lambda: w.close() if start is None else None)
app.exec()
log.close()
raise SystemExit(0 if passed else 1)
