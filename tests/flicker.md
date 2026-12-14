# Dino Max – Flackern

Der archivierte Mitschnitt diagnostics/stream.bin enthält 34 vollständige BGGR-Bilder und einen unvollständigen Rest. Nach Abzug der Paketköpfe und des Zweibytepräfixes liegen die Helligkeitsmittel der drei Gruppen nach Bildnummer modulo drei bei 82,97 / 82,41 / 84,22. Das wiederkehrende Muster ist bereits vor der RGB-Interpolation sichtbar. Bei rund 30 Bildern/s passt das zu einer Schwebung mit 100 Hz Lichtmodulation. Ohne zeitgleiche Messung von Licht, Bildtakt und Belichtung bleiben LED-Frequenz und Einfluss der Belichtungsregelung offen. Die Reihe zeigt nur schwaches Flackern.

[Tabelle 5 des OV7648-Datenblatts](https://dtsheet.com/doc/951730/etc-ov7648) beschreibt GAIN (0x00), AECH (0x10), die Automatiksteuerung (0x13) und den AEC-Bandfilter (0x2D, Bit 2). Die vorhandene Initialisierung setzt 0x2D auf 0x05, das Bit ist damit bereits gesetzt. Der Treiber nutzt feste Werte für Gain und Belichtung sowie optional AEC und einen Überbelichtungsschutz. Eine dokumentierte 50/60-Hz-Auswahl oder eine verifizierte Umrechnung in Millisekunden für diesen Aufbau fehlt. Keine neuen Registerzugriffe.

Der Softwarefilter führt den Helligkeitsreferenzwert pro Bild um 10 % nach und begrenzt die gemeinsame RGB-Verstärkung auf 0,7 bis 1,4. Die Mittelung verwendet nur bereits verfügbare Bilder. Bei schwacher Bewegung können Restspuren bleiben. Lokale Streifen, verlorene Sensordaten und Farbfehler werden nicht gezielt korrigiert.

Für das optionale Replay eine eigene stream.bin im Unterordner diagnostics des Release-Projekts ablegen. Messdaten sind nicht im Archiv enthalten.

Offline im Verzeichnis dino-max ausführen

    QT_QPA_PLATFORM=offscreen ../.venv/bin/python -B -m dino_max.test_flicker
    QT_QPA_PLATFORM=offscreen ../.venv/bin/python -B -m dino_max.test_profiles

Beim Replay mit OpenCV-BGGR-Dekodierung sank die Spannweite der RGB-Bildmittel ohne Bildmittelung von 3,48 auf 1,41 Graustufen. Das ist ein Vergleich derselben Folge, keine Messung am aktuellen LED-Aufbau.
