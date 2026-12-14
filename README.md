# Dino Max

[Deutsch](#deutsch) · [English](#english)

## Deutsch

**Dino Max 1.0.0** ist freie Linux-Software für das USB-Mikroskop Dino AM351. Marc Maetzener hat sie entwickelt, damit ältere Mikroskope weiter genutzt werden können. Die deutschsprachige Anwendung arbeitet lokal, ohne Cloud, Telemetrie oder Firmware-Download.

### Gerät und System

Prüfe mit `lsusb -d cdef:7640`, ob die USB-Kennung stimmt. Die Kombination aus ALi M5603C und OmniVision OV7648 liefert über USB 2.0 High Speed etwa 30 Bilder pro Sekunde bei 640 × 480 Pixeln. Andere Modelle sind ungeprüft. Ein zusätzliches Kernelmodul ist nicht erforderlich.

Zielsysteme sind Ubuntu 24.04 LTS und Debian 12 (amd64) mit grafischer Sitzung, systemd-logind, sudo und APT. Unter Debian wurde bisher nur die Paketverfügbarkeit geprüft. Der vollständige Gerätetest steht noch aus. Siehe [Prüfbericht](docs/VALIDATION.md).

### Installation und Start

Lege Archiv und Prüfsummendatei in denselben Ordner. Öffne dort ein Terminal als normaler Desktop-Benutzer. Fahre nur fort, wenn die Prüfung erfolgreich ist.

```sh
sha256sum -c dino-max-1.0.0.tar.gz.sha256 &&
tar -xzf dino-max-1.0.0.tar.gz &&
cd dino-max-1.0.0 &&
./install.sh
```

Der Installer benötigt Internetzugang und unter Ubuntu die Paketquelle Universe. Er verwendet sudo für Systempakete und die gerätespezifische udev-Regel. Diese gewährt der aktiven lokalen Sitzung USB-Zugriff. Der Installer kompiliert den Treiber und richtet das Programm unter `~/.local/lib/dino-max` samt Menüeintrag, Desktop-Verknüpfung und GNOME-Favorit ein. Bewahre den entpackten Ordner für die Deinstallation auf.

Starte **Dino Max** über das Menü, das Dock oder `~/.local/lib/dino-max/run.sh` ohne sudo. Die Initialisierung dauert etwa sechs Sekunden. Bei USB-Fehlern schliesse andere Betrachter, ziehe das Gerät ab und verbinde es nach zehn Sekunden direkt mit dem Rechner. Starte eine unterbrochene Aufnahme von Hand neu.

### Aufnehmen und messen

- **Foto** (Strg+S) speichert PNG oder JPEG. **Video** (Strg+R) startet und stoppt MJPEG in AVI ohne Ton. **Ordner** ändert das Ziel, standardmässig `~/Pictures/Dino Max`.
- F11 schaltet das Vollbild um. Esc kehrt zum Fenster zurück. Digitalzoom, Raster, Fadenkreuz und Messlinien erscheinen nur in der Vorschau.
- Unter **Farbe** wirken sich Helligkeit, Kontrast, Sättigung, RGB-Verstärkung und Gamma auch auf Aufnahmen aus. Für den Weissabgleich eine gleichmässig beleuchtete neutrale Fläche zentrieren und **Weissabgleich übernehmen** wählen.
- **Anti-Flicker (adaptiv)** ist beim Start aktiv. Die optionale **Bildmittelung** über 2, 4 oder 8 Bilder ist zunächst aus. Bei Bewegung kann sie Nachbilder erzeugen. Beide Funktionen wirken auf Vorschau und Aufnahmen.
- Wähle **Objektiv 1**, **2** oder **3**. Ziehe mit **Strecke messen** eine Linie zwischen zwei bekannten Marken eines Objektmikrometers. Gib unter **Kalibrieren** den Abstand in µm oder mm ein und prüfe eine zweite Strecke. Ohne Kalibrierung gilt die Einheit Pixel. Kalibriere nach jeder Änderung von Vergrösserung oder Arbeitsabstand neu.

### Aktualisieren und entfernen

Schliesse Dino Max. Für ein Update entpacke die neue Version separat und führe dort `./install.sh` aus. Zum Entfernen führe im entpackten Quellordner `./uninstall.sh` aus. Dabei entfällt auch die systemweite USB-Regel, die andere lokale Installationen benötigen können. Aufnahmen, Systempakete und Einstellungen samt Kalibrierung in `~/.config/dino-max/settings.ini` bleiben erhalten.

### Grenzen und Lizenzen

Bei starker Beleuchtung können Falschfarben auftreten. Der Filter kann wandernde Streifen und überbelichtete Bereiche nicht zuverlässig korrigieren. Prüfe Farben und Massstab an bekannten Referenzen. Die Software ist für experimentelle Aufnahmen gedacht.

Der eigenständige C-Treiber (GPL-2.0-only) überträgt RGB24-Bilder über eine Pipe an die PyQt6-Anwendung (GPL-3.0-only). Proprietäre Treiber und Firmware sind nicht enthalten. Siehe [Lizenzen](LICENSE), [Fremdsoftware](THIRD_PARTY_NOTICES.md), [Abbildungen](#screenshots) und [Build- und Testbefehle](#build-and-test).

## English

**1.0.0 · Free and Open Source Software (FOSS)**

Dino Max is a free and open-source Linux microscopy application developed by Marc Maetzener. Its purpose is to restore the usability of legacy digital microscopy hardware, counter technological obsolescence, and promote the sustainable use of existing electronic equipment.

<img src="microscope.svg" width="88" height="88" alt="Dino Max microscope icon">

Dino Max 1.0.0 is a local USB microscope application for Linux. It pairs a German-language PyQt6 interface with a standalone userspace driver for the Dino AM351. It has no cloud service, telemetry or firmware download.

## Screenshots

The German interface shows a synthetic resolution target with a 344-pixel measurement. The second screenshot shows the default image controls.

![Measurement across a synthetic resolution target](docs/measurement.png)

![Colour, exposure, adaptive anti-flicker and frame averaging](docs/controls.png)

## Hardware and requirements

| Component | Tested configuration |
| --- | --- |
| Microscope | Dino Digital Microscope AM351, USB ID `cdef:7640` |
| Controller | ALi M5603C, signature `03 56 AA 55` |
| Sensor | OmniVision OV7648, ID `76 48`, manufacturer `7F A2` |
| Stream | USB 2.0 high speed, 640 × 480, about 30 frames/s |
| Host | Ubuntu 24.04 LTS, x86-64, graphical local session with systemd-logind |

Other microscopes, including devices sold under similar names, have not been verified. Check the USB ID with `lsusb -d cdef:7640`. This is a vendor-specific USB device. No V4L2 device node or out-of-tree kernel module is required.

## Install

Target systems are Ubuntu 24.04 LTS and Debian 12 (amd64) with a graphical session, systemd-logind, sudo access and APT. Ubuntu dependency resolution and Debian package availability were checked. A clean Debian installation and a full hardware test of this release remain pending. See [validation](docs/VALIDATION.md).

With the archive and checksum in one folder, verify and extract the source before installation.

```sh
sha256sum -c dino-max-1.0.0.tar.gz.sha256
tar -xzf dino-max-1.0.0.tar.gz
cd dino-max-1.0.0
```

Run the installer from the extracted folder as your regular desktop user.

```sh
./install.sh
```

The script uses sudo for distribution packages and the device-specific rule in `/etc/udev/rules.d/70-dino-max.rules`. It needs network access to distribution repositories, including Universe on Ubuntu. It builds the driver locally and installs the programs in `~/.local/lib/dino-max`. The application menu entry, desktop shortcut and icons belong to the current user. The installer adds Dino Max once to the Ubuntu GNOME Dock without replacing other favourites. Run the installer from the graphical account that will use the microscope. If favourites are administratively locked, the menu remains available. The USB rule is machine-wide and uses `uaccess` to grant access to the active local seat for this USB ID only.

Click the microscope icon in the Dock or open **Dino Max** from the applications menu, or run `~/.local/lib/dino-max/run.sh`. If GNOME asks, right-click the desktop shortcut and choose **Allow Launching**. Keep the source folder for uninstallation. Do not run the application as root.

If access is denied, unplug the microscope, wait ten seconds and reconnect it. Check that the device appears in `lsusb` and that the current graphical session is active. Close other applications using the device. Initialisation normally takes about six seconds. After disconnection the program closes recordings and checks periodically for a new USB address. Restart recording manually after reconnection.

## Update

Close the application, extract the new version to a separate folder and run `./install.sh` there. You do not need to uninstall first. The installer refreshes the program files and preserves user settings, the three calibration profiles, the selected capture directory and previous recordings. The SVG and 512 × 512 PNG icons are installed under the hicolor theme. The Dock entry uses the same application ID as the menu entry.

## Use

- **Foto** or Ctrl+S saves a PNG or JPEG. **Video** or Ctrl+R toggles MJPEG recording in an AVI container without audio. The writer targets 30 fps and may repeat or drop frames.
- **Ordner** selects the capture directory. The default is `~/Pictures/Dino Max`. Preferences and calibration profiles live in `~/.config/dino-max/settings.ini`.
- F11 toggles full screen. Esc returns to the window. Double-click also toggles full screen when measuring is off.
- Brightness, contrast, saturation, RGB gains and gamma affect captures. Digital zoom, grid, crosshair and measurement lines affect only the preview.
- **Farbe** opens colour controls. For one-shot white balance, centre an evenly lit neutral target and choose **Weissabgleich übernehmen**. The program samples the central 80 × 80 sensor pixels. Auto exposure controls sensor register 0x13. Disabling it restores the startup exposure. The default profile limits gain and exposure. Avoid overexposed targets.
- In **Farbe …**, **Anti-Flicker (adaptiv)** smooths global brightness changes. **Bildmittelung** independently averages the latest 2, 4 or 8 frames and favours current pixels near motion. Start with averaging off for moving subjects. Both options affect preview, photos and recordings. Anti-flicker starts enabled and averaging starts disabled. **Zurücksetzen** restores these defaults. Disable both to bypass temporal processing. White balance still samples the original frame. Neither option changes the sensor or measurement scale.

### Calibrate each objective

Select **Objektiv 1**, **2** or **3** manually. Use a stage micrometer, enable **Strecke messen** and drag between two known marks. Select µm or mm and enter their actual separation under **Kalibrieren**. Check a different known distance before using the result. **Löschen** clears only the selected profile.

Measurements use original sensor coordinates. The grid spacing is 40 pixels. Without calibration, readings are in pixels. Recalibrate when optical magnification or working distance changes. No objective scale or accuracy guarantee is supplied.

## Remove

Close Dino Max and run the following from the source directory.

```sh
./uninstall.sh
```

This removes the managed application files, icons, shortcuts, Dock favourite and shared USB rule. Other local installations of Dino Max may also need that rule. Reconnect the device to clear temporary access. Settings, photos, videos and shared distribution packages are preserved.

## Driver architecture

`driver/dino.c` uses libusb to identify the bridge, drive SCCB through GPIO and initialise the OV7648 before selecting alternate setting 1. The register sequence in `driver/init.h` configures volatile capture registers. The program does not flash firmware. It reads isochronous endpoint 0x81, removes four header bytes per packet and the two-byte frame prefix, and uses empty packets as frame boundaries. Only complete 307,200-byte BGGR frames are decoded. The RGB writer runs separately from USB transfers and keeps the newest frame when the reader falls behind.

`dino_max/device.py` starts the executable with QProcess. Standard output carries headerless RGB24 frames of 921,600 bytes each. Diagnostics go to standard error. With `DINO_MAX_CONTROL=1`, standard input accepts A for automatic exposure and M for manual exposure. Qt handles rendering and measurement. OpenCV handles image adjustment and encoding. The programs do not share an address space.

## Build and test

From the project root, with the dependencies listed in `install.sh` available, run these commands separately.

```sh
(cd driver && ./build)
for test in profiles flicker reconnect media; do
    QT_QPA_PLATFORM=offscreen python3 -B -m "dino_max.test_$test" || exit 1
done
gcc -O2 -Wall -Wextra -Werror tests/exposure.c -o ./test-exposure
./test-exposure
./tests/packaging.sh
```

These are offline checks. The reconnect test mocks USB discovery and driver output. The media test writes synthetic files to a temporary directory. The build checks packet boundaries. The Python test uses synthetic arrays to verify colour arithmetic, branding and three isolated calibration profiles. The packaging test uses a temporary staging directory and uses the GLib keyfile backend for an isolated GNOME favourites list. It does not invoke sudo or change the active udev configuration. The Dock regression requires the GNOME Shell settings schema.

For the following tests connect the real microscope, close other viewers and use a graphical session.

```sh
./driver/dino
DINO_MAX_LOW=1 python3 -B -m dino_max.test_live
DINO_MAX_LOW=1 python3 -B -m dino_max.endurance
```

The live test saves captures under `diagnostics/` and checks photo and video decoding, zoom, units, overlays and full screen. The endurance test measures 1,800 seconds from the first frame. It logs frame counts, the longest inter-frame gap and repeated sample blocks. It fails on disconnect, a gap of at least three seconds or a majority of repeated samples. Leave the window open throughout the test.

## Limitations

Some USB host controllers or hubs may drop the device or time out during re-enumeration (Linux error -110). Try a direct high-speed port, disconnect other viewers and reconnect after ten seconds. Software retries require the kernel to detect the microscope again.

Adaptive anti-flicker corrects global brightness. It cannot remove every rolling band or restore clipped colours. Averaging may leave trails on moving details. No verified 50/60 Hz sensor selector is offered.

The microscope can produce abrupt false colours under strong illumination. In affected USB samples the low two bits are zero before demosaicing. The cause is still under investigation. White balance cannot recover lost sensor data. This release is intended for experimental imaging. Verify colour and scale against physical references before relying on them.

## Licensing

Read [licensing and provenance](LICENSE) before redistribution. The independent C driver is GPL-2.0-only. The GUI and packaging are GPL-3.0-only. This source tree excludes proprietary installers, firmware images and compiled dependencies.

Copyright © 2026 Marc Maetzener for original contributions. See [authors](AUTHORS.md), [contributors](CONTRIBUTORS.md), [third-party notices](THIRD_PARTY_NOTICES.md) and [release notes](CHANGELOG.md).
