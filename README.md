# Fränkische Lüftung für Home Assistant

Custom Integration für Lüftungsanlagen von Fränkische Rohrwerke, deren Steuerung
im lokalen Netzwerk eine `status.xml` bereitstellt. Keine offizielle Integration
des Herstellers.

## Installation

1. Den Ordner `custom_components/fraenkische_lueftung` nach
   `/config/custom_components/` kopieren.
2. Home Assistant neu starten.
3. Unter *Einstellungen → Geräte & Dienste → Integration hinzufügen* nach
   „Fränkische Lüftung“ suchen und die IP-Adresse eingeben.

Die IP-Adresse lässt sich später über *Neu konfigurieren* ändern.

## Entitäten

- Auswahl der Lüftungsstufe (1 bis 4)
- Aktive Stufe, Bypass, Steuerungsart, Ereignisse (z. B. Filterwechsel)
- Temperaturen: Abluft, Zuluft, Außenluft, Fortluft
- Drehzahlen der beiden Ventilatoren

Bypass, Steuerungsart und Ereignisse sind Texte in der Sprache, die am Gerät
eingestellt ist.

## Service

`fraenkische_lueftung.set_stufe` mit `stufe: 1` bis `4` schaltet alle
eingerichteten Lüftungen.

## Tests

```bash
uv venv .venv && uv pip install --python .venv/bin/python -r requirements_test.txt
.venv/bin/python -m pytest
```
