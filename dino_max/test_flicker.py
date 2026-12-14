# SPDX-License-Identifier: GPL-3.0-only
"""Offline replay and UI regression checks. Run with -m dino_max.test_flicker."""
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np
from PyQt6.QtWidgets import QApplication

from .color import ColorDialog


def flat(value):
    return np.full((480, 640, 3), value, np.uint8)


def archived_frames(path):
    data = path.read_bytes()
    pos = 0
    payload = bytearray()
    while pos + 2 <= len(data):
        size = int.from_bytes(data[pos:pos + 2], "little")
        pos += 2
        if size <= 4:
            if len(payload) == 307202:
                yield np.frombuffer(payload, np.uint8, offset=2).reshape(480, 640)
            payload = bytearray()
        else:
            payload.extend(data[pos + 4:pos + size])
        pos += size


def main():
    app = QApplication([])
    dialog = ColorDialog(None)
    original = flat(100)
    assert dialog.flicker.isChecked() and dialog.average.currentIndex() == 0
    dialog.flicker.setChecked(False)
    assert dialog.apply(original) is original
    for index, size in enumerate((2, 4, 8), 1):
        dialog.average.setCurrentIndex(index)
        for i in range(size + 2):
            result = dialog.apply(flat(200 + 2 * i))
            expected = 200 + 2 * i - min(i, size - 1)
            assert np.all(result == expected)
        moving = flat(210)
        moving[100:180, 80:120] = (20, 90, 155)
        assert np.array_equal(dialog.apply(moving)[100:180, 80:120], moving[100:180, 80:120])
        assert np.all(dialog.apply(flat(210))[100:180, 80:120] == 210)
    dialog.reset()
    assert dialog.flicker.isChecked()
    levels = [dialog.apply(flat(v))[0, 0, 0] for v in [100, 120, 80, 120, 80]]
    assert np.ptp(levels) <= 5
    assert np.all(dialog.apply(flat(220)) == 220)
    dialog.reset()
    assert np.array_equal(dialog.apply(original), flat(100))

    root = Path(__file__).resolve().parents[1] / "diagnostics"
    if (root / "stream.bin").exists():
        raw = list(archived_frames(root / "stream.bin"))
        means = np.mean(raw, axis=(1, 2))
        print(len(raw), "raw frames, means by phase", [means[i::3].mean() for i in range(3)])
        frames = [cv2.cvtColor(a, cv2.COLOR_BayerBGGR2RGB) for a in raw]
        assert dialog.flicker.isChecked()
        before = [a.mean() for a in frames]
        after = [dialog.apply(a).mean() for a in frames]
        assert np.ptp(after) < np.ptp(before)
        print("RGB peak-to-peak", np.ptp(before), np.ptp(after))
        for index in (0, 3):
            dialog.average.setCurrentIndex(index)
            start = perf_counter()
            for i in range(100):
                dialog.apply(frames[i % len(frames)])
            print("frames", 1 << index, "ms/frame", (perf_counter() - start) * 10)
    dialog.close()
    print("PASS temporal controls")


if __name__ == "__main__":
    main()
