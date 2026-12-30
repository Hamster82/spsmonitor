# PV-Überschuss-Heizstab – LOGO!-Programm v2

LOGO! 8.3, 3 Stufen à 1 kW, Bedienung über den SPS Monitor.

- **[LOGO-Bauplan_PV-Heizstab_v2.pdf](LOGO-Bauplan_PV-Heizstab_v2.pdf)** – kompletter Bauplan (40 Blöcke) für LOGO!Soft Comfort
- **[projekt.json](projekt.json)** – Bedienbild für die App (IP 192.168.178.60, Rack 0, Slot 2)
- `Meyer_PV_original.lsc` – unverändertes Original, Grundlage für die Netzwerkeinstellungen
- `simulation/` – Netzliste und Simulation der Logik (`python3 sim.py`)
- `alt/` – überholte Fassungen, nicht mehr verwenden

Das alte Programm rechnete PV minus Wechselrichter-Abgabe (Kostal-Adresse 575) statt minus Hausverbrauch.
v2 nutzt die Zählerleistungen L1–L3 (VW16/20/24), die bereits gelesen werden. Die Kostal-/Modbus-Einstellungen bleiben unverändert.
Vor dem Umbau Abschnitt 2 im Bauplan prüfen (Vorzeichen und Einbauort des Zählers).
