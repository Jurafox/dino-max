# Source and licence inventory

## Material in the source archive

The [licence map](LICENSE) and the complete [GPL v2](licenses/GPL-2) and
[GPL v3](licenses/GPL-3) texts accompany the source. The following attributions
are based on the archived SVN r525 reference sources and their file headers.

| Upstream source | Attribution and grant | Use in Dino Max |
| --- | --- | --- |
| [ALi m560x, m5603c-ov7640 branch](https://svn.code.sf.net/p/m560x-driver/code/m560x/branches/m5603c-ov7640/) — ov7640.c, m5603c_regs.h, m5603c_v4l2.c | Copyright (C) 2005 m5603x Linux Driver Project. Portions of USB interface and ALI driver software copyright (c) 2006 Willem Duinker. Copyright (C) 2008 Ilyes Gouta. GPL-2.0-only. | Bridge and sensor write sequence in driver/init.h, USB control and register handling in driver/dino.c and driver/probe.h. |
| [ALi m560x, m5603c-gspca branch](https://svn.code.sf.net/p/m560x-driver/code/m560x/branches/m5603c-gspca/) — m5603c_core, m5603c_bridge and m5603c_ov7648 sources and headers | Copyright (C) 2007 Franck Bourdonnec. GPL-2.0-or-later, version 2 selected here. | Bridge, sensor and packet protocol reference for the userspace port, including driver/video.h. |

The original V4L2 implementation and its SN9C10x interface model are absent.
The port replaces kernel transport with libusb, assembles complete frames,
converts Bayer samples and streams RGB through a separate writer. See LICENSE
for modification dates and the process boundary. Preserve the above notices,
licences and warranty exclusions when redistributing. Mark modified files and
dates. Distributing binaries also requires meeting corresponding-source obligations.

The microscope SVG and its PNG rendering are project artwork. The documentation
screenshots show the application with a synthetic resolution target.
The GPL texts are copyright Free Software Foundation, Inc. and retain their own copying terms.

## Separately installed software

These packages are resolved by the distribution. No runtime libraries or codecs
are vendored. The following names identify upstream projects and principal rights
holders. For each exact build use its complete file-level notices in
`/usr/share/doc/<package>/copyright`, including bundled modules and exceptions.
The package versions vary by distribution.

| Dependency and source | Authors / copyright holders | Terms used |
| --- | --- | --- |
| [libusb 1.0](https://github.com/libusb/libusb) | Johannes Erdfelt, Daniel Drake, Peter Stuge, Nathan Hjelm, Pete Batard, Ludovic Rousseau, Michael Plante, Hans de Goede, Martin Pieuchot and contributors | LGPL-2.1-or-later, dynamic linking |
| [glibc and pthreads](https://sourceware.org/glibc/) | Free Software Foundation and contributors | Mainly LGPL-2.1-or-later |
| [CPython](https://docs.python.org/3/license.html) | Guido van Rossum, CWI, CNRI, BeOpen.com, Python Software Foundation and contributors | PSF licence and historical notices |
| [PyQt6](https://www.riverbankcomputing.com/software/pyqt/intro) and [SIP](https://www.riverbankcomputing.com/software/sip/) | Riverbank Computing Limited | PyQt6 GPLv3, SIP runtime BSD-2-Clause (check the packaged version) |
| [Qt 6](https://www.qt.io/licensing/open-source-lgpl-obligations) including SVG, platform and Wayland plugins | The Qt Company Ltd and contributors | Open-source Qt modules under LGPLv3 or GPLv3 as applicable |
| [NumPy](https://github.com/numpy/numpy/blob/main/LICENSE.txt) | Travis E. Oliphant and NumPy Developers | BSD-3-Clause |
| [OpenCV](https://opencv.org/license/) | Intel, Willow Garage, Itseez, OpenCV Foundation and contributors | Apache-2.0 from 4.5.0, older code under BSD terms. Image and MJPEG backends depend on the OS build. |
| [PyGObject](https://pygobject.gnome.org/) | James Henstridge, Johan Dahlin and contributors | LGPL-2.1-or-later |
| [GLib, Gio and GSettings](https://gitlab.gnome.org/GNOME/glib) | GTK and GNOME contributors | LGPL-2.1-or-later |

Build and desktop tools are external programs. These include [GCC](https://gcc.gnu.org/)
(FSF, GPLv3+ with runtime exceptions for covered files), [pkgconf](https://github.com/pkgconf/pkgconf)
(pkgconf developers, ISC-style licences), [systemd/udev](https://github.com/systemd/systemd)
(systemd contributors, chiefly LGPL-2.1-or-later), [desktop-file-utils](https://gitlab.freedesktop.org/xdg/desktop-file-utils)
and [xdg-user-dirs](https://gitlab.freedesktop.org/xdg/xdg-user-dirs)
(freedesktop.org contributors, GPL family). No tool sources are incorporated.

## Excluded materials

The [OV7648 data sheet](https://dtsheet.com/doc/951730/etc-ov7648) is an
OmniVision technical reference. Legacy Windows driver downloads (dnldrv2,
dnldrv34 and dnldrv4) are excluded, including extracted files, firmware and
certificates. Consult [Dino-Lite support](https://www.dino-lite.com/) for
vendor software. The exact historical download URLs and redistribution rights
were not verified. None of these files is required to build or run Dino Max.
