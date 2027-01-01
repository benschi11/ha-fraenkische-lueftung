from datetime import date, datetime, timedelta
# Domain der Integration
DOMAIN = "fraenkische_lueftung"

# Intervall für das Aktualisieren der Daten (in Sekunden)
SCAN_INTERVAL = timedelta(seconds=30)

# Optionale Konstanten (falls benötigt)
DEFAULT_HOST = "192.168.1.75"  # Standard-IP des Lüftungsgeräts
