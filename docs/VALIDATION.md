# Release validation — 1.0.0

Checks on Ubuntu 24.04.5 LTS, amd64, 2026-12-14. Python tests used an isolated environment with PyQt6 6.7.1, NumPy 2.2.6 and OpenCV 4.11.0, Qt offscreen and the system libusb development package. The application uses distribution packages when installed.

| Check | Result and scope |
| --- | --- |
| Ubuntu 24.04 | APT simulated dependency resolution. No privileged package installation. |
| Debian 12 | All direct installer package names present in the Bookworm main amd64 index. No Debian runtime or upgrade test. |
| Installation | Isolated staged install twice, desktop validation, GNOME favourite, icons, udev rule syntax, window construction and removal twice. Settings and sample capture retained. |
| Driver | GCC build with warnings as errors, synthetic packet boundaries and exposure guard. |
| Imaging | RGB, gamma, white balance, default adaptive filtering, bypass, 2/4/8-frame means and moving areas. Synthetic PNG, JPEG and MJPEG round trip. |
| Measurement | Three saved profiles, deletion, zoom-independent pixel distance and µm/mm conversion. |
| Reconnection | Simulated disappearance and rediscovery, retry delay, clearing partial data, fresh first frame. |

The [earlier raw sequence analysis](../tests/flicker.md) covers 34 complete frames, with a reduction in peak-to-peak RGB means from 3.48 to 1.41 levels. The recording is excluded. This does not establish a particular AC frequency.

## Still to verify with hardware

A previous development run reached about 29.87 fps before a disconnect and Linux USB error -110. The release has not been tested through a physical reconnect, a 30-minute endurance run or a controller matrix. No active camera was interrupted. Live capture, LED flicker reduction, colour accuracy and physical calibration against a known standard still need verification on this build.

On each target OS, use a fresh graphical account, install from the archive and launch from the menu without root. Check live capture, start recording and unplug the microscope. Verify the file closes, reconnect, wait for live frames and start a new recording. Compare a fixed LED-lit scene with filtering on and off. Repeat a micrometer measurement before and after zooming. Run the live and endurance commands in the README separately. Remove the application and check that the user's settings and captures remain.
